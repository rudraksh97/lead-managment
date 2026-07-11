from typing import List, Optional
from fastapi import APIRouter, Depends, UploadFile, Form, BackgroundTasks, Request, HTTPException, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from pydantic import EmailStr
import uuid

from app.api.deps import get_db, limiter
from app.schemas.lead import LeadResponse
from app.models.lead import Lead
from app.models.attorney import Attorney
from app.models.lead import LeadState
from app.api.auth_deps import get_current_user
from app.models.email_notification import EmailNotification, EmailType, EmailStatus
from app.services.storage import StorageService
from app.services.email import EmailService
from app.core.logger import logger

router = APIRouter()

async def process_email(email_notification_id: uuid.UUID, to_email: str, subject: str, body: str, db: Session):
    """
    Background task to process an email notification.
    """
    notification = db.query(EmailNotification).filter(EmailNotification.id == email_notification_id).first()
    if not notification:
        return

    success = await EmailService.send_email(to_email=to_email, subject=subject, body=body)
    
    if success:
        notification.status = EmailStatus.SENT
    else:
        notification.status = EmailStatus.FAILED
    
    db.commit()

@router.post("", response_model=LeadResponse, status_code=201)
@limiter.limit("5/minute")
def create_lead(
    request: Request,
    background_tasks: BackgroundTasks,
    first_name: str = Form(...),
    last_name: str = Form(...),
    email: EmailStr = Form(...),
    resume: UploadFile = Form(...),
    idempotency_key: uuid.UUID = Form(...),
    db: Session = Depends(get_db)
):
    """
    Public endpoint to create a new lead.
    Rate limited to prevent spam.
    Idempotent based on the provided idempotency_key.
    """
    
    # 1. Check idempotency first before doing heavy work (like saving a file)
    existing_lead = db.query(Lead).filter(Lead.idempotency_key == idempotency_key).first()
    if existing_lead:
        # If the lead was already created with this key, return it safely.
        return existing_lead

    # 2. Save Resume
    try:
        resume_path = StorageService.save_resume(resume)
        logger.info(f"Successfully saved resume for {email} at {resume_path}")
    except Exception as e:
        logger.error(f"Failed to save resume for {email}: {e}")
        raise HTTPException(status_code=500, detail="Failed to save resume.")

    # 3. Assign Attorney (O(1) Cached Least-Loaded)
    # Get attorney with minimum current_pending_leads
    attorney = db.query(Attorney).order_by(Attorney.current_pending_leads.asc()).first()
    if not attorney:
        raise HTTPException(status_code=500, detail="No attorneys available in the system.")

    # Increment their load
    attorney.current_pending_leads += 1

    # 4. Create Lead
    new_lead = Lead(
        first_name=first_name,
        last_name=last_name,
        email=email,
        resume_path=resume_path,
        attorney_id=attorney.id,
        idempotency_key=idempotency_key
    )
    db.add(new_lead)

    # 5. Create PENDING Email Notifications
    prospect_email = EmailNotification(
        lead=new_lead,
        type=EmailType.PROSPECT,
        status=EmailStatus.PENDING
    )
    attorney_email = EmailNotification(
        lead=new_lead,
        type=EmailType.ATTORNEY,
        status=EmailStatus.PENDING
    )
    db.add_all([prospect_email, attorney_email])

    # Try committing everything
    try:
        db.commit()
        db.refresh(new_lead)
        db.refresh(prospect_email)
        db.refresh(attorney_email)
    except IntegrityError:
        db.rollback()
        # In case a concurrent request with the same idempotency key slipped past the initial check
        existing_lead = db.query(Lead).filter(Lead.idempotency_key == idempotency_key).first()
        if existing_lead:
            return existing_lead
        raise HTTPException(status_code=400, detail="Database integrity error.")

    # 6. Enqueue Background Tasks for immediate email sending
    background_tasks.add_task(
        process_email,
        email_notification_id=prospect_email.id,
        to_email=new_lead.email,
        subject="Thank you for reaching out to Alma!",
        body=f"Hi {new_lead.first_name}, we have received your resume and an attorney will reach out shortly.",
        db=db
    )
    
    background_tasks.add_task(
        process_email,
        email_notification_id=attorney_email.id,
        to_email=attorney.email,
        subject="New Lead Assigned to You",
        body=f"Hi {attorney.name}, a new lead ({new_lead.first_name} {new_lead.last_name}) has been assigned to you.",
        db=db
    )

    return new_lead


@router.get("", response_model=List[LeadResponse])
def get_leads(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    state: Optional[LeadState] = None,
    db: Session = Depends(get_db),
    current_user: Attorney = Depends(get_current_user)
):
    """
    Get leads assigned to the authenticated attorney.
    """
    query = db.query(Lead).filter(Lead.attorney_id == current_user.id)
    
    if state:
        query = query.filter(Lead.state == state)
        
    leads = query.order_by(Lead.updated_at.desc()).offset(skip).limit(limit).all()
    return leads

@router.patch("/{lead_id}/state", response_model=LeadResponse)
def update_lead_state(
    lead_id: uuid.UUID,
    state: LeadState,
    db: Session = Depends(get_db),
    current_user: Attorney = Depends(get_current_user)
):
    """
    Update the state of a lead (e.g. mark as REACHED_OUT).
    """
    lead = db.query(Lead).filter(Lead.id == lead_id, Lead.attorney_id == current_user.id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found or not assigned to you")
        
    if lead.state == state:
        return lead
        
    # If transitioning to REACHED_OUT from PENDING, decrement the pending count
    if lead.state == LeadState.PENDING and state == LeadState.REACHED_OUT:
        current_user.current_pending_leads -= 1
        
    lead.state = state
    db.commit()
    db.refresh(lead)
    return lead

@router.get("/{lead_id}/resume")
def get_resume(
    lead_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: Attorney = Depends(get_current_user)
):
    """
    Securely stream the resume file for a lead.
    """
    lead = db.query(Lead).filter(Lead.id == lead_id, Lead.attorney_id == current_user.id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found or not assigned to you")
        
    import os
    if not os.path.exists(lead.resume_path):
        raise HTTPException(status_code=404, detail="Resume file not found on server")
        
    return FileResponse(lead.resume_path)
