from fastadmin import SqlAlchemyModelAdmin, action, register
from sqlalchemy import update

from core.db import AsyncSessionLocal
from services.restaurants.models import Restaurant


@register(Restaurant, sqlalchemy_sessionmaker=AsyncSessionLocal)
class RestaurantModelAdmin(SqlAlchemyModelAdmin):
    """Class for Restaurant model in admin."""

    verbose_name = 'Ресторан'
    verbose_name_plural = 'Рестораны'

    list_display = (
        'id',
        'name',
        'full_address',
        'trainee_address',
        'contact_info',
        'is_active',
        'created_at',
        'updated_at',
    )
    readonly_fields = (
        'created_at',
        'updated_at',
    )
    list_display_links = ('name',)
    list_filter = (
        'name',
        'full_address',
        'contact_info',
    )
    search_fields = (
        'name',
    )
    fields = (
        'name',
        'full_address',
        'trainee_address',
        'contact_info',
        'is_active',
        'created_at',
        'updated_at',
    )
    actions = (
        'activate',
        'deactivate',
    )

    @action(description='Activate')
    async def activate(self, ids: list[int]) -> None:
        """Activate restaurants by their IDs."""
        sessionmaker = self.get_sessionmaker()
        async with sessionmaker() as session:
            await session.execute(
                update(Restaurant).where(
                Restaurant.id.in_(ids),
                ).values(is_active=True))
            await session.commit()

    @action(description='Deactivate')
    async def deactivate(self, ids: list[int]) -> None:
        """Deactivate restaurants by their IDs."""
        sessionmaker = self.get_sessionmaker()
        async with sessionmaker() as session:
            await session.execute(
                update(Restaurant).where(
                Restaurant.id.in_(ids),
                ).values(is_active=False))
            await session.commit()
