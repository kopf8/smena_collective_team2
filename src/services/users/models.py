from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.orm.exc import DetachedInstanceError

from constants import UserRole, pwd_context
from core.db import Base


class User(Base):
    """Модель пользователя."""

    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    middle_name: Mapped[str] = mapped_column(String(100), nullable=True)
    role: Mapped[UserRole] = mapped_column(
        SQLEnum(UserRole),
        nullable=False,
        default=UserRole.INTERN,
    )
    telegram_id: Mapped[int] = mapped_column(BigInteger, unique=True)
    email: Mapped[Optional[str]] = mapped_column(String(100))
    phone: Mapped[str] = mapped_column(String(20), nullable=False)
    timezone: Mapped[int] = mapped_column(Integer, default=0)
    additional_info: Mapped[Optional[str]] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(Boolean, default=False)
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

    # Relationships
    manager: Mapped['Manager'] = relationship(  # noqa: F821
        'Manager', back_populates='user', uselist=False, lazy='selectin',
        cascade='all, delete-orphan')
    intern: Mapped['Intern'] = relationship(  # noqa: F821
        'Intern', back_populates='user', uselist=False, lazy='selectin',
        cascade='all, delete-orphan')
    roadmap: Mapped['Roadmap'] = relationship(  # noqa: F821
        'Roadmap', back_populates='user',
        cascade='all, delete-orphan')
    admin: Mapped['Admin'] = relationship(  # noqa: F821
        'Admin', back_populates='user', uselist=False,
        cascade='all, delete-orphan')

    def __str__(self) -> str:
        try:
            object_dict = object.__getattribute__(self, '__dict__')
            first = object_dict.get('first_name', '')
            last = object_dict.get('last_name', '')
            role = object_dict.get('role', '')
            role_str = role.value if hasattr(role, 'value') else ''
            return f'{first} {last} {role_str}'.strip()
        except DetachedInstanceError:
                return 'Unknown user'


class Admin(Base):
    """Уточнение модели пользователя для администратора."""

    user_id: Mapped[int] = mapped_column(ForeignKey('user.id'), unique=True)
    password: Mapped[str] = mapped_column(String(100), nullable=False)

    # Relationships
    user: Mapped['User'] = relationship(  # noqa: F821
        'User',
        back_populates='admin', uselist=False,
    )

    def set_password(self, password: str) -> None:
        """Установка пароля."""
        self.password = pwd_context.hash(password)

    def verify_password(self, password: str) -> bool:
        """Проверка пароля."""
        return pwd_context.verify(password, self.password)


class Intern(Base):
    """Модель для связи стажера и менеджера."""

    user_id: Mapped[int] = mapped_column(
        ForeignKey('user.id'), unique=True)
    manager_id: Mapped[int] = mapped_column(
        ForeignKey('manager.id'))

    # Relationships
    user: Mapped['User'] = relationship(  # noqa: F821
        'User',
        back_populates='intern', uselist=False, lazy='selectin',
    )
    manager: Mapped['Manager'] = relationship(  # noqa: F821
        'Manager',
        back_populates='intern', uselist=False, lazy='selectin',
    )
    testresult: Mapped[List['TestResult']] = relationship(  # noqa: F821
        'TestResult',
        back_populates='intern',
        cascade='all, delete-orphan')
    feedback_result: Mapped[List['FeedbackResult']] = relationship(   # noqa: F821
        'FeedbackResult',
        back_populates='intern', uselist=False,
        cascade='all, delete-orphan')
    noticeresult: Mapped[List['NoticeResult']] = relationship(  # noqa: F821
        'NoticeResult',
        back_populates='intern',
        cascade='all, delete-orphan')
    roadmapintern: Mapped['RoadmapIntern'] = relationship(  # noqa: F821
        'RoadmapIntern',
        back_populates='intern',
        cascade='all, delete-orphan')
    invitations: Mapped[List['Invitation']] = relationship(
        back_populates='intern',
        cascade='all, delete-orphan')

    def __str__(self) -> str:
        user = self.__dict__.get('user')
        if user:
            first = getattr(user, 'first_name', '')
            last = getattr(user, 'last_name', '')
            return f'{first} {last}'.strip()
        return 'Unknown Intern'


class Invitation(Base):
    """Модель приглашения стажера."""

    invitation: Mapped[str] = mapped_column(String(100), unique=True)
    intern_id: Mapped[int] = mapped_column(ForeignKey('intern.id'))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    is_used: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    intern: Mapped['Intern'] = relationship(  # noqa: F821
        'Intern',
        back_populates='invitations')


class RoadmapIntern(Base):
    """Модель связи стажера и родмапа."""

    intern_id: Mapped[int] = mapped_column(ForeignKey('intern.id'))
    roadmap_id: Mapped[int] = mapped_column(ForeignKey('roadmap.id'))
    start_roadmap: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    finished_roadmap: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
    )
    canceled_roadmap: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
    )
    reason_canceled: Mapped[Optional[str]] = mapped_column(Text)

    # Relationships
    intern: Mapped['Intern'] = relationship(  # noqa: F821
        'Intern',
        back_populates='roadmapintern')
    roadmap: Mapped['Roadmap'] = relationship(  # noqa: F821
        'Roadmap',
        back_populates='roadmap_intern', uselist=False,
    )
