from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
import uuid

from app.api.deps import get_db
from app.core.security import verify_password, create_access_token, get_password_hash
from app.core.config import settings
from app.models.attorney import Attorney
from app.schemas.token import Token
from app.schemas.attorney import AttorneyCreate, AttorneyResponse

router = APIRouter()

@router.get("/attorneys-exist", response_model=bool)
def check_attorneys_exist(db: Session = Depends(get_db)):
    """
    Check if at least one attorney exists in the database.
    """
    count = db.query(Attorney).count()
    return count > 0

@router.post("/register", response_model=AttorneyResponse, status_code=status.HTTP_201_CREATED)
def register_attorney(
    attorney_in: AttorneyCreate, db: Session = Depends(get_db)
):
    """
    Register a new attorney account.
    """
    user = db.query(Attorney).filter(Attorney.email == attorney_in.email).first()
    if user:
        raise HTTPException(
            status_code=400,
            detail="The attorney with this email already exists in the system.",
        )
    
    hashed_password = get_password_hash(attorney_in.password)
    db_attorney = Attorney(
        id=uuid.uuid4(),
        name=f"{attorney_in.first_name} {attorney_in.last_name}",
        email=attorney_in.email,
        hashed_password=hashed_password,
        current_pending_leads=0
    )
    db.add(db_attorney)
    db.commit()
    db.refresh(db_attorney)
    return db_attorney

@router.post("/login", response_model=Token)
def login_access_token(
    db: Session = Depends(get_db), form_data: OAuth2PasswordRequestForm = Depends()
) -> Token:
    """
    OAuth2 compatible token login, get an access token for future requests.
    """
    user = db.query(Attorney).filter(Attorney.email == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect email or password",
        )
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    return Token(
        access_token=create_access_token(
            user.id, expires_delta=access_token_expires
        ),
        token_type="bearer",
    )
