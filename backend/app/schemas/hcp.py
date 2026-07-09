from pydantic import BaseModel, EmailStr, Field
import uuid
from typing import Optional
from datetime import datetime


class HCPBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=200)
    specialty: str = Field(..., min_length=2, max_length=150)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=50)
    hospital: str = Field(..., min_length=2, max_length=200)


class HCPCreate(HCPBase):
    pass


class HCPDisplay(HCPBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class HCPListResponse(BaseModel):
    total: int
    items: list[HCPDisplay]
