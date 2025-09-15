from __future__ import annotations

from datetime import datetime

from pydantic import ConfigDict
from sqlalchemy import Boolean, DateTime, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from constants import MAX_REST_NAME_LENGTH
from core.db import Base


class Restaurant(Base):
    """Модель ресторана."""

    name: Mapped[str] = mapped_column(
        String(MAX_REST_NAME_LENGTH),
        nullable=False,
    )
    full_address: Mapped[str] = mapped_column(Text, nullable=False)
    trainee_address: Mapped[str] = mapped_column(Text, nullable=False)
    contact_info: Mapped[str] = mapped_column(Text, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
    model_config = ConfigDict(from_attributes=True)

    def __str__(self) -> str:
        return self.name
