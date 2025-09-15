from __future__ import annotations

from fastadmin import (
    SqlAlchemyModelAdmin,
    WidgetType,
    action,
    display,
    register,
)
from sqlalchemy import delete, select, update

from constants import pwd_context
from core.db import AsyncSessionLocal
from services.managers.models import Manager
from services.users.models import (
    Admin,
    Intern,
    Invitation,
    RoadmapIntern,
    User,
)


@register(User, sqlalchemy_sessionmaker=AsyncSessionLocal)
class UserModelAdmin(SqlAlchemyModelAdmin):
    """Class for User model in admin."""

    verbose_name = 'Пользователь'
    verbose_name_plural = 'Пользователи'

    list_display = (
        'id',
        'first_name',
        'last_name',
        'middle_name',
        'role',
        'telegram_id',
        'email',
        'phone',
        'timezone',
        'additional_info',
        'is_active',
        'created_at',
        'updated_at',
    )
    readonly_fields = (
        'created_at',
        'updated_at',
    )
    list_filter = (
        'first_name',
        'last_name',
        'middle_name',
        'role',
    )
    search_fields = (
        'last_name',
    )
    fields = (
        'first_name',
        'last_name',
        'middle_name',
        'role',
        'telegram_id',
        'email',
        'phone',
        'timezone',
        'additional_info',
        'is_active',
        'created_at',
        'updated_at',
    )
    formfield_overrides = {
        'telegram_id': (WidgetType.InputNumber, {'required': True}),
    }
    actions = ('activate', 'deactivate')

    @action(description='Set as active')
    async def activate(self, ids: list[int]) -> None:
        """Activate user entries by their IDs."""
        sessionmaker = self.get_sessionmaker()
        async with sessionmaker() as session:
            await session.execute(
                update(User).where(
                User.id.in_(ids),
                ).values(is_active=True))
            await session.commit()

    @action(description='Deactivate')
    async def deactivate(self, ids: list[int]) -> None:
        """Deactivate user entries by their IDs."""
        sessionmaker = self.get_sessionmaker()
        async with sessionmaker() as session:
            await session.execute(
                update(User).where(
                User.id.in_(ids),
                ).values(is_active=False))
            await session.commit()

    async def delete(self, ids: list[int]) -> None:
        """Delete user entries by their IDs."""
        sessionmaker = self.get_sessionmaker()
        async with sessionmaker() as session:
            await session.execute(
                delete(Admin).where(
                    Admin.user_id.in_(ids),
                ),
            )
            await session.execute(
                delete(User).where(
                    User.id.in_(ids),
                ),
            )
            await session.commit()


@register(Admin, sqlalchemy_sessionmaker=AsyncSessionLocal)
class AdminModelAdmin(SqlAlchemyModelAdmin):
    """Class for Admin model in admin."""

    verbose_name = 'Админ'
    verbose_name_plural = 'Админы'

    list_display = ('id', 'user', 'full_name_and_role', 'password')
    list_select_related = ('user',)
    fields = ('user', 'password')
    formfield_overrides = {
        'password': (WidgetType.PasswordInput, {'required': True}),
    }

    @display()
    async def full_name_and_role(self, iid: int) -> str:
        """Display full name and role of the user."""
        sessionmaker = self.get_sessionmaker()
        async with sessionmaker() as session:
            admin = iid
            query = (
            select(User)
            .join(Admin, Admin.user_id == User.id)
            .where(User.id == admin.user_id))
            result = await session.scalars(query)
            obj = result.first()
            if not obj:
                return None
            midle = obj.middle_name if obj.middle_name else ''
            return (
                obj.first_name+' '
                +midle+' '
                +obj.last_name+' '
                +obj.role
            )

    async def authenticate(
            self,
            telegram_id: str,
            password: str,
        ) -> int | None:
        """Authenticate the user."""
        sessionmaker = self.get_sessionmaker()
        async with sessionmaker() as session:
            try:
                # Преобразуем telegram_id в число
                telegram_id_int = int(telegram_id)
            except (ValueError, TypeError):
                return None

            query = (
            select(Admin)
            .join(User, Admin.user_id == User.id)
            .where(User.telegram_id == telegram_id_int)
            )
            result = await session.scalars(query)
            obj = result.first()
            if not obj:
                return None

            if pwd_context.verify(password, obj.password):
                return obj.id
            return None

    async def change_password(self, user_id: int, password: str) -> None:
        """Change the password of the user."""
        sessionmaker = self.get_sessionmaker()
        async with sessionmaker() as session:
            hashed_password = pwd_context.hash(password)
            query = update(self.model_cls).where(
                Admin.id.in_([user_id]),
                ).values(password=hashed_password)
            await session.execute(query)
            await session.commit()


@register(Intern, sqlalchemy_sessionmaker=AsyncSessionLocal)
class InternModelAdmin(SqlAlchemyModelAdmin):
    """Class for Intern model in admin."""

    verbose_name = 'Стажер'
    verbose_name_plural = 'Стажеры'

    list_display = (
        'user',
        'full_name_and_role',
        'manager',
        'manager_name',
    )
    list_select_related = ('user',  'manager')

    @display()
    async def full_name_and_role(self, iid : int) -> str:
        """Display full name and role of the user."""
        sessionmaker = self.get_sessionmaker()
        async with sessionmaker() as session:
            intern = iid
            query = (
            select(User)
            .join(Intern, Intern.user_id == User.id)
            .where(User.id == intern.user_id))
            result = await session.scalars(query)
            obj = result.first()
            if not obj:
                return None
            midle = obj.middle_name if obj.middle_name else ''
            return (
                obj.first_name+' '
                +midle+' '
                +obj.last_name+' '
                +obj.role
            )

    @display()
    async def manager_name(self, obj: Intern) -> str:
        """Display the name of the manager."""
        sessionmaker = self.get_sessionmaker()
        async with sessionmaker() as session:
            manager_id = obj.manager_id
            if not manager_id:
                return 'Unknown manager'

            query = (
                select(User)
                .join(Manager, Manager.user_id == User.id)
                .where(Manager.id == manager_id)
            )
            user_result = await session.scalar(query)
            if not user_result:
                return 'Unknown manager'

            first = user_result.first_name or ''
            middle = user_result.middle_name \
                if user_result.middle_name else ''
            last = user_result.last_name or ''
            role = user_result.role.value \
                if hasattr(user_result.role, 'value') \
                else user_result.role
            return f'{first} {middle} {last} {role}'.strip()


@register(Invitation, sqlalchemy_sessionmaker=AsyncSessionLocal)
class InvitationModelAdmin(SqlAlchemyModelAdmin):
    """Class for Invitation model in admin."""

    verbose_name = 'Пригласительная ссылка'
    verbose_name_plural = 'Пригласительные ссылки'

    empty_value_display: str = '-'
    list_display = (
        'id',
        'invitation',
        'intern',
        'intern_name',
        'expires_at',
        'is_used',
        'created_at',
    )
    readonly_fields = ('created_at',)
    list_filter = (
        'invitaion',
        'expires_at',
        'is_used',
    )
    search_fields = ('invitation',)
    list_select_related = ('intern',)
    fields = (
        'invitation',
        'intern',
        'expires_at',
        'is_used',
        'created_at',
    )

    @display()
    async def intern_name(self, obj: Invitation) -> str:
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
            return f"{first} {last}".strip()


@register(RoadmapIntern, sqlalchemy_sessionmaker=AsyncSessionLocal)
class RoadmapInternModelAdmin(SqlAlchemyModelAdmin):
    """Class for RoadmapIntern model in admin."""

    verbose_name = 'Роудмап стажера'
    verbose_name_plural = 'Роудмапы стажеров'

    list_display = (
        'id',
        'intern',
        'intern_name',
        'roadmap',
        'start_roadmap',
        'finished_roadmap',
        'canceled_roadmap',
        'reason_canceled',

    )
    list_filter = (
        'roadmap',
        'intern',
        'start_roadmap',
        'finished_roadmap',
    )
    search_fields = (
        'roadmap',
        'intern',
        'phone',
    )
    fields = (
        'intern',
        'roadmap',
        'start_roadmap',
        'finished_roadmap',
        'canceled_roadmap',
        'reason_canceled',
    )

    @display()
    async def intern_name(self, obj: RoadmapIntern) -> str:
        """Display full name and role of the user."""
        sessionmaker = self.get_sessionmaker()
        async with sessionmaker() as session:
            intern = await session.get(
                Intern,
                obj.intern_id,
                populate_existing=True,
            )
            user = await session.get(User, intern.user_id)
            return f'{user.first_name} {user.last_name}'
