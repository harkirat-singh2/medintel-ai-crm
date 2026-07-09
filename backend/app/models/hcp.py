import uuid
from typing import Optional
from sqlalchemy import String, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base, TimestampMixin


class HCP(Base, TimestampMixin):
    __tablename__ = "hcps"
    __table_args__ = (
        UniqueConstraint("user_id", "email", name="uq_hcps_user_email"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4,
        nullable=False,
    )
    name: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
        index=True,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    specialty: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
        index=True,
    )
    email: Mapped[Optional[str]] = mapped_column(
        String(255),
        nullable=True,
    )
    phone: Mapped[Optional[str]] = mapped_column(
        String(50),
        nullable=True,
    )
    hospital: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    # Relationships
    user = relationship("User", back_populates="hcps")
    interactions = relationship(
        "Interaction",
        back_populates="hcp",
        cascade="all, delete-orphan",
    )
