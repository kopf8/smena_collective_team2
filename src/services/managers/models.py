from __future__ import annotations

from typing import List

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.orm.exc import DetachedInstanceError

from core.db import Base


class Manager(Base):
    """Модель для связи менеджера и ресторана."""

    user_id: Mapped[int] = mapped_column(
        ForeignKey('user.id', ondelete='CASCADE'), unique=True)
    restaurant_id: Mapped[int] = mapped_column(
        ForeignKey('restaurant.id', ondelete='CASCADE'))

    # Relationships
    user: Mapped['User'] = relationship(  # noqa: F821
        'User',
        back_populates='manager',
        uselist=False,
        lazy='selectin',
    )
    restaurant: Mapped['Restaurant'] = relationship('Restaurant')  # noqa: F821

    intern: Mapped[List['Intern']] = relationship(  # noqa: F821
        back_populates='manager', uselist=True, lazy='selectin')

    def __str__(self) -> str:
        try:
            user = self.user
            return ' '.join(
                filter(None, [getattr(user, 'first_name', None),
                              getattr(user, 'last_name', None),
                              getattr(user, 'role', None)]),
                )
        except DetachedInstanceError:
            return 'Unknown user'
