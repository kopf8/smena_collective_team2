from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from sqlalchemy import (
    ARRAY,
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from constants import CheckpointType, RoadmapStatus
from core.db import Base


class RoadmapCheckpoint(Base):
    """Модель связи дорожных карт и чекпоинтов."""

    table_args = (
        UniqueConstraint(
            'roadmap_id',
            'checkpoint_id',
            name='uq_roadmap_checkpoint'),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    roadmap_id: Mapped[int] = mapped_column(ForeignKey('roadmap.id'))
    checkpoint_id: Mapped[int] = mapped_column(ForeignKey('checkpoint.id'))

    # Relationships
    roadmap: Mapped['Roadmap'] = relationship(
        back_populates='checkpoint_links')
    checkpoint: Mapped['Checkpoint'] = relationship(
        back_populates='roadmap_links')


class Roadmap(Base):
    """Модель родмапа (дорожной карты)."""

    name: Mapped[str] = mapped_column(String(100), nullable=False)
    user_id: Mapped[int] = mapped_column(
        ForeignKey('user.id'))
    status: Mapped[RoadmapStatus] = mapped_column(
        SQLEnum(RoadmapStatus))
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
    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True)
    parent_roadmap_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey('roadmap.id'))

    # Relationships
    user: Mapped['User'] = relationship(  # noqa: F821
        'User', back_populates='roadmap')
    checkpoint_links: Mapped[list['RoadmapCheckpoint']] = relationship(
        back_populates='roadmap',
        cascade='all, delete-orphan')
    roadmap_intern: Mapped['RoadmapIntern'] = relationship(  # noqa: F821
        'RoadmapIntern',
        back_populates='roadmap', uselist=False)
    parent_roadmap: Mapped[Optional['Roadmap']] = relationship(
        'Roadmap',
        remote_side='Roadmap.id',
        backref='children',
        uselist=False)

    def __str__(self) -> str:
        base_info = f'Roadmap "{self.name}"'

        try:
            user_data = getattr(self, '__dict__', {}).get('user')
            if user_data and hasattr(user_data, '__dict__'):
                first = user_data.__dict__.get('first_name', '')
                last = user_data.__dict__.get('last_name', '')
                return f'{base_info} ({first} {last})'.strip()
        except Exception:
            pass

        return f'{base_info} (user_id={self.user_id})'


class Checkpoint(Base):
    """Модель пункта дорожной карты."""

    description: Mapped[str] = mapped_column(
        Text, nullable=False)
    type_checkpoint: Mapped[CheckpointType] = mapped_column(
        SQLEnum(CheckpointType))
    start_time_checkpoint: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
    )
    control_time_checkpoint: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
    )
    reminder_day: Mapped[int] = mapped_column(Integer, default=0)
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
    index_checkpoint: Mapped[int] = mapped_column(Integer)

    # Relationships
    notice: Mapped[List['Notice']] = relationship(  # noqa: F821
        'Notice',
        back_populates='checkpoint',
        cascade='all, delete-orphan')
    test: Mapped[List['Test']] = relationship(  # noqa: F821
        'Test',
        back_populates='checkpoint',
        lazy='selectin',
        cascade='all, delete-orphan')
    feedback: Mapped['Feedback'] = relationship(  # noqa: F821
        'Feedback',
        back_populates='checkpoint',
        cascade='all, delete-orphan')
    roadmap_links: Mapped[list['RoadmapCheckpoint']] = relationship(
        back_populates='checkpoint',
        cascade='all, delete-orphan')

    def __str__(self) -> str:
        return f'Checkpoint #{self.id} {self.description}'


class Notice(Base):
    """Модель уведомления."""

    notice: Mapped[str] = mapped_column(Text)
    response_feedback: Mapped[bool] = mapped_column(
        Boolean, default=False)
    notice_reactions: Mapped[List[str]] = mapped_column(
        ARRAY(String), nullable=False)
    checkpoint_id: Mapped[int] = mapped_column(
        ForeignKey('checkpoint.id'))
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
    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True)

    # Relationships
    checkpoint: Mapped['Checkpoint'] = relationship(  # noqa: F821
        'Checkpoint',
        back_populates='notice')
    noticeresult: Mapped['NoticeResult'] = relationship(  # noqa: F821
        'NoticeResult',
        back_populates='notice', uselist=False,
        cascade='all, delete-orphan')

    def __str__(self) -> str:
        return f'Notice #{self.id}. {self.notice}'


class Feedback(Base):
    """Модель обратной связи."""

    text: Mapped[str] = mapped_column(Text)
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
    checkpoint_id: Mapped[int] = mapped_column(
        ForeignKey('checkpoint.id'))
    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True)

    # Relationships
    checkpoint: Mapped['Checkpoint'] = relationship(  # noqa: F821
        'Checkpoint',
        back_populates='feedback')
    feedback_result: Mapped[List['FeedbackResult']] = relationship(  # noqa: F821
        'FeedbackResult',
        back_populates='feedback', uselist=False,
        cascade='all, delete-orphan')

    def __str__(self) -> str:
        return f'Feedback #{self.id} {self.text}'


class FeedbackResult(Base):
    """Модель результата обратной связи."""

    feeback_free: Mapped[str] = mapped_column(Text)
    intern_id: Mapped[int] = mapped_column(ForeignKey('intern.id'))
    feedback_id: Mapped[int] = mapped_column(ForeignKey('feedback.id'))
    sent_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    responded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    # Relationships
    intern: Mapped['Intern'] = relationship(  # noqa: F821
        'Intern',
        back_populates='feedback_result',
        uselist=False,
    )
    feedback: Mapped['Feedback'] = relationship(  # noqa: F821
        'Feedback',
        back_populates='feedback_result',
        uselist=False,
    )


class NoticeResult(Base):
    """Модель результата уведомления."""

    notice_id: Mapped[int] = mapped_column(ForeignKey('notice.id'))
    intern_id: Mapped[int] = mapped_column(ForeignKey('intern.id'))
    sent_notice_time: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    responded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    response_index: Mapped[int] = mapped_column(Integer)

    # Relationships
    notice: Mapped['Notice'] = relationship(  # noqa: F821
        'Notice',
        back_populates='noticeresult',
        uselist=False,
    )
    intern: Mapped['Intern'] = relationship(  # noqa: F821
        'Intern',
        back_populates='noticeresult')
