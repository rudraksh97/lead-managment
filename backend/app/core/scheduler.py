import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone

from app.db.session import SessionLocal
from app.models.email_notification import EmailNotification, EmailStatus
from app.services.email import EmailService

logger = logging.getLogger(__name__)

async def email_sweeper_job():
    """
    Finds PENDING emails that are older than 5 minutes and retries them.
    This ensures fault tolerance if an API worker dies before executing its BackgroundTask.
    """
    db: Session = SessionLocal()
    try:
        five_mins_ago = datetime.now(timezone.utc) - timedelta(minutes=5)
        
        # In a real system, you'd lock these rows (SELECT FOR UPDATE SKIP LOCKED) 
        # to prevent multiple sweepers from picking up the same emails.
        stuck_notifications = db.query(EmailNotification).filter(
            EmailNotification.status == EmailStatus.PENDING,
            EmailNotification.created_at < five_mins_ago
        ).all()

        if not stuck_notifications:
            return

        logger.info(f"Sweeper found {len(stuck_notifications)} stuck emails. Retrying...")

        for notif in stuck_notifications:
            lead = notif.lead
            if not lead:
                continue
                
            if notif.type == "PROSPECT":
                to_email = lead.email
                subject = "Thank you for reaching out to Alma!"
                body = f"Hi {lead.first_name}, we have received your resume."
            else:
                to_email = lead.attorney.email
                subject = "New Lead Assigned to You (Retry)"
                body = f"Hi {lead.attorney.name}, a new lead has been assigned."

            success = await EmailService.send_email(to_email=to_email, subject=subject, body=body)
            if success:
                notif.status = EmailStatus.SENT
            else:
                notif.status = EmailStatus.FAILED
                
            db.commit()

    except Exception as e:
        logger.error(f"Error in email sweeper job: {e}")
    finally:
        db.close()

scheduler = AsyncIOScheduler()
scheduler.add_job(email_sweeper_job, 'interval', minutes=5)
