from __future__ import annotations

from fastadmin import SqlAlchemyModelAdmin, action, display, register
from sqlalchemy import select, update

from core.db import AsyncSessionLocal
from services.quizzes.models import Question, Test, TestQuestion, TestResult
from services.users.models import Intern, User


@register(Test, sqlalchemy_sessionmaker=AsyncSessionLocal)
class TestModelAdmin(SqlAlchemyModelAdmin):
    """Class for Test model in admin."""

    verbose_name = 'Тест'
    verbose_name_plural = 'Тесты'

    list_display = (
        'id',
        'name',
        'description',
        'is_active',
        'checkpoint',
        'created_at',
        'updated_at',
    )
    fields = (
        'name',
        'description',
        'is_active',
        'checkpoint',
        'created_at',
        'updated_at',
    )
    readonly_fields = ('created_at', 'updated_at')
    list_select_related = ('checkpoint',)
    list_filter = ('name',)
    search_fields = ('name',)
    actions = ('activate', 'deactivate')

    @action(description='Set as active')
    async def activate(self, ids: list[int]) -> None:
        """Activate test entries by their IDs."""
        sessionmaker = self.get_sessionmaker()
        async with sessionmaker() as session:
            await session.execute(
                update(Test).where(
                Test.id.in_(ids),
                ).values(is_active=True))
            await session.commit()

    @action(description='Deactivate')
    async def deactivate(self, ids: list[int]) -> None:
        """Deactivate test entries by their IDs."""
        sessionmaker = self.get_sessionmaker()
        async with sessionmaker() as session:
            await session.execute(
                update(Test).where(
                Test.id.in_(ids),
                ).values(is_active=False))
            await session.commit()


@register(Question, sqlalchemy_sessionmaker=AsyncSessionLocal)
class QuestionModelAdmin(SqlAlchemyModelAdmin):
    """Class for Question model in admin."""

    verbose_name = 'Вопрос'
    verbose_name_plural = 'Вопросы'

    list_display = (
        'id',
        'question',
        'time_limit',
        'correct_option',
        'answer_options',
        'is_used',
        'created_at',
        'updated_at',
    )
    readonly_fields = (
        'created_at',
        'updated_at',
    )
    list_filter = ('question',)
    search_fields = ('question',)
    fields = (
        'question',
        'time_limit',
        'correct_option',
        'answer_options',
        'is_used',
        'created_at',
        'updated_at',
    )


@register(TestResult, sqlalchemy_sessionmaker=AsyncSessionLocal)
class TestResultModelAdmin(SqlAlchemyModelAdmin):
    """Class for TestResult model in admin."""

    verbose_name = 'Результат теста'
    verbose_name_plural = 'Результаты тестов'

    list_display = (
        'id',
        'test',
        'intern',
        'intern_name',
        'score',
        'total_question',
        'started_at',
        'finished_at',
    )
    fields = (
        'test',
        'intern',
        'score',
        'total_question',
        'started_at',
        'finished_at',
    )
    list_filter = ('test', 'intern', 'started_at', 'finished_at')
    search_fields = ('test', 'intern')

    @display()
    async def intern_name(self, obj: TestResult) -> str:
        """Display intern name."""
        sessionmaker = self.get_sessionmaker()
        async with sessionmaker() as session:
            query = (
                select(User)
                .join(Intern, Intern.user_id == User.id)
                .where(Intern.id == obj.intern_id)
            )
            user_result = await session.scalar(query)
            if not user_result:
                return 'Unknown Intern'

            first = user_result.first_name or ''
            last = user_result.last_name or ''
            return f'{first} {last}'.strip()


@register(TestQuestion, sqlalchemy_sessionmaker=AsyncSessionLocal)
class TestQuestionModelAdmin(SqlAlchemyModelAdmin):
    """Class for Test model in admin."""

    verbose_name = 'Вопрос теста'
    verbose_name_plural = 'Вопросы тестов'

    list_display = (
        'id',
        'test',
        'test_name',
        'question',
        'question_text',
    )
    list_select_related = ('test',  'question')

    @display()
    async def question_text(self, obj: TestQuestion) -> str:
        """Display question text."""
        async with AsyncSessionLocal() as session:
            result = await session.execute(
                select(Question).where(Question.id == obj.question_id),
            )
            question = result.scalar_one_or_none()
            return question.question if question and question.question else ""

    @display()
    async def test_name(self, obj: TestQuestion) -> str:
        """Display test name."""
        async with AsyncSessionLocal() as session:
            result = await session.execute(
                select(Test).where(Test.id == obj.test_id),
            )
            test = result.scalar_one_or_none()
            return test.name if test and test.name else ""
