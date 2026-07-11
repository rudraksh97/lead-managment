from pydantic import BaseModel, EmailStr, ConfigDict
from typing import Optional
from uuid import UUID
from datetime import datetime
from app.models.lead import LeadState

class LeadResponse(BaseModel):
    id: UUID
    first_name: str
    last_name: str
    email: EmailStr
    state: LeadState
    attorney_id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
