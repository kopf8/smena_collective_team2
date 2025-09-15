from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from services.managers.models import Manager
from services.users.models import Intern, User


class CRUDManager:
    """Класс для работы с менеджерами."""

    async def get_list_user_for_manager(  # noqa: ANN201 - #TODO: добавить аннотацию
            self,
            telegram_id: int,
            session: AsyncSession):
        """Получение списка пользователей для менеджера."""
        manager_id = (await session.execute(
            select(User).join(Manager, Manager.user_id == User.id,
                ).where(User.telegram_id == telegram_id),
        )).scalar().manager.id

        users = await session.execute(
            select(User)
            .join(Intern, User.id == Intern.user_id)
            .where(
                Intern.manager_id == manager_id,
            ),
        )

        return users.scalars().all()

    # async def get_manager_by_user_id(self, user_id: int) -> Manager:
    #     """Получение менеджера по id пользователя."""
    #     async with AsyncSession(engine) as session:
    #         return (await session.execute(
    #             select(Manager).where(Manager.user_id == user_id)
    #         )).scalars().first()


manager_crud = CRUDManager()
