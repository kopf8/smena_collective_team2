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
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.db import Base


class TestQuestion(Base):
    """Модель связи теста и вопроса."""

    table_args = (
        UniqueConstraint('test_id', 'question_id', name='uq_test_question'),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    test_id: Mapped[int] = mapped_column(
        ForeignKey('test.id', ondelete='CASCADE'))
    question_id: Mapped[int] = mapped_column(
        ForeignKey('question.id', ondelete='CASCADE'))

    # Relationships
    test: Mapped['Test'] = relationship(
        back_populates='question_links', passive_deletes=True)
    question: Mapped['Question'] = relationship(
        back_populates='test_links', passive_deletes=True)


class Test(Base):
    """Модель теста."""

    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    checkpoint_id: Mapped[int] = mapped_column(
        ForeignKey('checkpoint.id', ondelete='CASCADE'))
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
    checkpoint: Mapped['Checkpoint'] = relationship(  # noqa: F821
        'Checkpoint',
        back_populates='test',
        lazy='selectin')
    testresult: Mapped[List['TestResult']] = relationship(  # noqa: F821
        'TestResult',
        back_populates='test',
        passive_deletes=True)
    question_links: Mapped[List['Question']] = relationship(
        'TestQuestion',
        back_populates='test',
        passive_deletes=True)

    def __str__(self) -> str:
        """Return string representation for admin panel."""
        return f'Test #{self.id} {self.name}'


class Question(Base):
    """Модель вопроса."""

    question: Mapped[str] = mapped_column(Text)
    time_limit: Mapped[int]  # seconds
    correct_option: Mapped[str] = mapped_column(
        String(200))
    answer_options: Mapped[List[str]] = mapped_column(
        ARRAY(String), nullable=False)
    is_used: Mapped[bool] = mapped_column(Boolean, default=False)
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
    test_links: Mapped[List['Test']] = relationship(
        'TestQuestion',
        back_populates='question',
        passive_deletes=True)

    def __str__(self) -> str:
        """Return string representation for admin panel."""
        return f'Question {self.id} {self.question}'


class TestResult(Base):
    """Модель результата теста."""

    test_id: Mapped[int] = mapped_column(
        ForeignKey('test.id', ondelete='CASCADE'))
    intern_id: Mapped[int] = mapped_column(
        ForeignKey('intern.id', ondelete='CASCADE'))
    score: Mapped[int] = mapped_column(Integer, default=0)
    total_question: Mapped[int]
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    finished_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    # Relationships
    test: Mapped['Test'] = relationship(  # noqa: F821
        'Test',
        back_populates='testresult',
        passive_deletes=True)
    intern: Mapped['Intern'] = relationship(  # noqa: F821
        'Intern',
        back_populates='testresult',
        passive_deletes=True)
