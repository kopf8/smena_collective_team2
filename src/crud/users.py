from typing import Any, Optional, Sequence, Union

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from crud.base import CRUDBase
from services.managers.models import Manager
from services.roadmaps.models import (
    Checkpoint,
    Roadmap,
    RoadmapCheckpoint,
)
from services.users.models import Intern, Invitation, RoadmapIntern, User


class CRUDUsers(CRUDBase):
    """Реализация CRUD для юзеров."""

    async def get_user_by_telegram_id(
        self,
        telegram_id: int,
        session: AsyncSession,
    ) -> Optional[User]:
        """Получение юзера по telegram id."""
        result = await session.execute(
            select(self.model).where(
                self.model.telegram_id == telegram_id,
            ),
        )
        return result.scalars().first()

    async def get_intern_by_telegram_id(
        self,
        telegram_id: int,
        session: AsyncSession,
    ) -> Optional[Intern]:
        """Получение стажера по telegram id."""
        result = await session.execute(
            select(Intern)
            .join(User, User.id == Intern.user_id)
            .where(
                User.telegram_id == telegram_id,
            ),
        )
        return result.scalars().first()

    async def get_user_id_by_telegram_id(
        self,
        telegram_id: int,
        session: AsyncSession,
    ) -> Optional[int]:
        """Получение id стажера по telegram id."""
        result = await session.execute(
            select(User.id).where(
                User.telegram_id == telegram_id,
            ),
        )
        return result.scalars().first()

    async def get_user_by_id(
        self,
        user_id: int,
        session: AsyncSession,
    ) -> Optional[User]:
        """Получение юзера по id."""
        result = await session.execute(
            select(self.model).where(
                self.model.id == user_id,
            ),
        )
        return result.scalars().first()

    async def get_all_users(
        self,
        session: AsyncSession,
        offset: int = 0,
        limit: int = 5,
    ) -> Sequence[User]:
        """Получение юзеров с ограничением выборки."""
        result = await session.execute(
            select(self.model).offset(offset).limit(limit),
        )
        return result.scalars().all()

    async def get_users_count(
        self,
        session: AsyncSession,
    ) -> int:
        """Получение количества юзеров."""
        result = await session.execute(
            select(
                func.count(),
            ).select_from(self.model),
        )
        return result.scalar()

    async def create_user(
        self,
        session: AsyncSession,
        **kwargs: dict[str, Any],
    ) -> User:
        """Создание юзера, тестовая версия."""
        user = self.model(**kwargs)
        session.add(user)
        await session.commit()
        await session.refresh(user)
        return user

    async def update_user(
            self,
            user_id: int,
            session: AsyncSession,
            **kwargs: dict[str, Any],
    ) -> Optional[User]:
        """Обновление объекта юзера."""
        user = await session.get(self.model, user_id)
        if user:
            for key, value in kwargs.items():
                setattr(user, key, value)
            await session.commit()
            await session.refresh(user)
        return user

    async def get_inactive_interns(
        self,
        session: AsyncSession,
    ) -> list[tuple[str, str, int]]:
        """Получение неактивных стажёров."""
        result = await session.execute(
            select(
                User.first_name, User.last_name, User.telegram_id,
            ).where(
                User.is_active.is_(False),
            ),
        )
        return result.all()

    async def get_invitation_by_code(
        self,
        user_id: int,
        invitation_code: str,
        session: AsyncSession,
    ) -> Optional[Invitation]:
        """Получение приглашения по коду."""
        result = await session.execute(
            select(Invitation)
            .options(selectinload(Invitation.intern))
            .where(
                Invitation.intern_id == user_id,
                Invitation.invitation == invitation_code,
                Invitation.is_used.is_(False),
            ),
        )
        return result.scalars().first()

    async def get_intern_id_by_user_id(
        self,
        user_id: int,
        session: AsyncSession,
    ) -> Optional[int]:
        """Получение id стажера по id юзера."""
        result = await session.execute(
            select(Intern.id).where(
                Intern.user_id == user_id,
            ),
        )
        return result.scalars().first()

    async def get_manager_id_by_intern_id(
        self,
        intern_id: int,
        session: AsyncSession,
    ) -> Optional[int]:
        """Получение id менеджера по id стажера."""
        result = await session.execute(
            select(Intern.manager_id).where(
                Intern.id == intern_id,
            ),
        )
        return result.scalars().first()

    async def get_telegram_id_by_manager_id(
        self,
        manager_id: int,
        session: AsyncSession,
    ) -> Optional[int]:
        """Получение telegram_id менеджера по id менеджера."""
        result = await session.execute(
            select(User.telegram_id)
            .join(Manager, Manager.user_id == User.id)
            .where(Manager.id == manager_id),
        )
        return result.scalars().first()

    async def get_checkpoint_by_telegram_id(
        self,
        session: AsyncSession,
        intern_id: int,
    ) -> Optional[Checkpoint]:
        """Получение контрольной точки по telegram_id."""
        db_obj = await session.execute(
            select(User).where(
                User.telegram_id == int(intern_id),
            ),
        )
        intern = db_obj.scalars().first()

        db_obj = await session.execute(
            select(Roadmap).where(
                Roadmap.user_id == intern.id,
            ),
        )
        roadmap = db_obj.scalars().first()
        if roadmap is None:
            return None
        db_obj = await session.execute(
            select(RoadmapCheckpoint).where(
                RoadmapCheckpoint.roadmap_id == roadmap.id,
            ),
        )
        roadmap_checkpoint = db_obj.scalars().first()
        if roadmap_checkpoint is None:
            return None
        db_obj = await session.execute(
            select(Checkpoint).where(
                Checkpoint.id == roadmap_checkpoint.id,
            ),
        )
        return db_obj.scalars().first()

# async def write_db_reactions(session, )


class InternRoadmapCRUD(CRUDBase):
    """CRUD для RoadmapIntern."""

    async def update_roadmapinter(
            self,
            obj_or_id: Union[int, RoadmapIntern],
            session: AsyncSession,
            **kwargs: dict[str, Any],
    ) -> Optional[RoadmapIntern]:
        """Обновление объекта RoadmapIntern."""
        if isinstance(obj_or_id, int):
            obj = await session.get(self.model, obj_or_id)
        else:
            obj = obj_or_id
        if obj:
            for key, value in kwargs.items():
                setattr(obj, key, value)
            await session.commit()
            await session.refresh(obj)
        return obj


class InvitationCRUD(CRUDBase):
    """CRUD для Invitation."""

    async def create_invitation(
        self,
        session: AsyncSession,
        **kwargs: dict[str, Any],
    ) -> Invitation:
        """Создание приглашения."""
        invitation = self.model(**kwargs)
        session.add(invitation)
        await session.commit()
        await session.refresh(invitation)
        return invitation


internroadmap_crud = InternRoadmapCRUD(RoadmapIntern)
users_crud = CRUDUsers(User)
invitation_crud = InvitationCRUD(Invitation)
