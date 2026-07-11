from pydantic import BaseModel, EmailStr
import uuid

class AttorneyCreate(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    password: str

class AttorneyResponse(BaseModel):
    id: uuid.UUID
    name: str
    email: EmailStr
    current_pending_leads: int

    class Config:
        from_attributes = True
