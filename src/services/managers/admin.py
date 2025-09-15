from __future__ import annotations

from fastadmin import SqlAlchemyModelAdmin, display, register
from sqlalchemy import select

from core.db import AsyncSessionLocal
from services.managers.models import Manager
from services.restaurants.models import Restaurant
from services.users.models import User


@register(Manager, sqlalchemy_sessionmaker=AsyncSessionLocal)
class ManagerModelAdmin(SqlAlchemyModelAdmin):
    """Class for Manager model in admin."""

    verbose_name = 'Менеджер'
    verbose_name_plural = 'Менеджеры'

    list_display = (
        'user',
        'full_name_and_role',
        'restaurant',
        'restaurant_name',
    )
    list_select_related = ('user',  'restaurant')
    search_fields = ('full_name_and_role',)

    @display()
    async def full_name_and_role(self, iid: int) -> str:
        """Display full name and role of the user."""
        sessionmaker = self.get_sessionmaker()
        async with sessionmaker() as session:
            manager = iid
            query = (
            select(User)
            .join(Manager, Manager.user_id == User.id)
            .where(User.id == manager.user_id))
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
    async def restaurant_name(self, iid: int) -> str:
        """Display the name of the associated restaurant."""
        sessionmaker = self.get_sessionmaker()
        async with sessionmaker() as session:
            manager = iid
            query = (
            select(Restaurant)
            .join(Manager, Manager.restaurant_id == Restaurant.id)
            .where(Manager.user_id == manager.user_id))
            result = await session.scalars(query)
            obj = result.first()
            if not obj:
                return None
            return obj.name
