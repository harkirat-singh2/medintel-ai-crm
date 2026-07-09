from pydantic import BaseModel, Field
import uuid
from typing import List, Optional
from datetime import date, time as datetime_time, datetime


class ProductDiscussedSchema(BaseModel):
    product: str

    class Config:
        from_attributes = True


class TopicDiscussedSchema(BaseModel):
    topic: str

    class Config:
        from_attributes = True


class SampleDistributedSchema(BaseModel):
    product: str
    quantity: int


class MaterialSharedSchema(BaseModel):
    name: str
    url: Optional[str] = None


class FollowUpBase(BaseModel):
    task: str
    due_date: Optional[date] = None
    completed: bool = False


class FollowUpCreate(FollowUpBase):
    pass


class FollowUpDisplay(FollowUpBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class InteractionBase(BaseModel):
    hcp_id: uuid.UUID
    date: date
    time: Optional[datetime_time] = None
    sentiment: Optional[str] = None
    samples_distributed: Optional[List[SampleDistributedSchema]] = None
    materials_shared: Optional[List[MaterialSharedSchema]] = None
    outcomes: Optional[str] = None
    notes: Optional[str] = None


class InteractionCreate(InteractionBase):
    products_discussed: List[str] = Field(default_factory=list)
    topics_discussed: List[str] = Field(default_factory=list)
    follow_ups: List[FollowUpCreate] = Field(default_factory=list)


class InteractionDisplay(InteractionBase):
    id: uuid.UUID
    user_id: uuid.UUID
    products: List[ProductDiscussedSchema] = Field(default_factory=list)
    topics: List[TopicDiscussedSchema] = Field(default_factory=list)
    follow_ups: List[FollowUpDisplay] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class InteractionListResponse(BaseModel):
    total: int
    items: List[InteractionDisplay]
