from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from crud.base import CRUDBase
from services.quizzes.models import Question, Test, TestQuestion

# Инициализация CRUD-классов для работы с тестами и вопросами
test_crud = CRUDBase(Test)
question_crud = CRUDBase(Question)


async def get_active_tests(
        async_session: AsyncSession,
        ) -> list[Test]:
    """Получение списка активных тестов."""
    result = await async_session.execute(
        select(Test)
        .filter(Test.is_active)  # Фикс здесь
        .options(
            selectinload(Test.question_links)
            .selectinload(TestQuestion.question)),
    )
    return result.scalars().all()


async def get_test_by_id(
        async_session: AsyncSession,
        test_id: int,
        ) -> Test | None:
    """Получает тест по ID с вопросами."""
    result = await async_session.execute(
        select(Test)
        .filter(Test.id == test_id)
        .options(
            selectinload(Test.question_links)
            .selectinload(TestQuestion.question)),
    )
    return result.scalars().first()
