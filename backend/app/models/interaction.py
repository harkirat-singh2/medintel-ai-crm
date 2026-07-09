import uuid
from datetime import date, time
from typing import List, Optional
from sqlalchemy import Date, Time, String, Text, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base, TimestampMixin


class InteractionProduct(Base):
    __tablename__ = "interaction_products"

    interaction_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("interactions.id", ondelete="CASCADE"),
        primary_key=True,
    )
    product: Mapped[str] = mapped_column(
        String(100),
        primary_key=True,
    )


class InteractionTopic(Base):
    __tablename__ = "interaction_topics"

    interaction_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("interactions.id", ondelete="CASCADE"),
        primary_key=True,
    )
    topic: Mapped[str] = mapped_column(
        String(100),
        primary_key=True,
    )


class InteractionFollowUp(Base, TimestampMixin):
    __tablename__ = "interaction_follow_ups"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4,
        nullable=False,
    )
    interaction_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("interactions.id", ondelete="CASCADE"),
        nullable=False,
    )
    task: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )
    due_date: Mapped[Optional[date]] = mapped_column(
        Date,
        nullable=True,
    )
    completed: Mapped[bool] = mapped_column(
        default=False,
        nullable=False,
    )

    # Relationships
    interaction = relationship("Interaction", back_populates="follow_ups")


class Interaction(Base, TimestampMixin):
    __tablename__ = "interactions"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4,
        nullable=False,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    hcp_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("hcps.id", ondelete="CASCADE"),
        nullable=False,
    )
    date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )
    time: Mapped[Optional[time]] = mapped_column(
        Time,
        nullable=True,
    )
    sentiment: Mapped[Optional[str]] = mapped_column(
        String(50),
        nullable=True,
    )
    samples_distributed: Mapped[Optional[list]] = mapped_column(
        JSON,
        nullable=True,
    )
    materials_shared: Mapped[Optional[list]] = mapped_column(
        JSON,
        nullable=True,
    )
    outcomes: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
    )
    notes: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
    )

    # Relationships
    user = relationship("User", back_populates="interactions")
    hcp = relationship("HCP", back_populates="interactions")
    
    products = relationship(
        "InteractionProduct",
        cascade="all, delete-orphan",
    )
    topics = relationship(
        "InteractionTopic",
        cascade="all, delete-orphan",
    )
    follow_ups = relationship(
        "InteractionFollowUp",
        back_populates="interaction",
        cascade="all, delete-orphan",
    )
