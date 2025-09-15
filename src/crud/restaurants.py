from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from crud.base import CRUDBase
from services.restaurants.models import Restaurant


class CRUDRestaurants(CRUDBase):
    """Класс для работы с ресторанами."""


async def block(
    restaurant_id: int,
    session: AsyncSession,
) -> Restaurant:
    db_obj = await session.execute(
            select(Restaurant).where(
                Restaurant.id == restaurant_id),
        )
    restaurant = db_obj.scalars().first()
    if not restaurant:
        raise HTTPException(
            status_code=404,
            detail=f'Ресторан с ID {restaurant_id} не найден.',
        )
    restaurant.is_active = False
    await session.commit()
    await session.refresh(restaurant)
    return restaurant


async def unblock(
    restaurant_id: int,
    session: AsyncSession,
) -> Restaurant:
    db_obj = await session.execute(
            select(Restaurant).where(
                Restaurant.id == restaurant_id),
        )
    restaurant = db_obj.scalars().first()
    if not restaurant:
        raise HTTPException(
            status_code=404,
            detail=f'Ресторан с ID {restaurant_id} не найден.',
        )
    restaurant.is_active = True
    await session.commit()
    await session.refresh(restaurant)
    return restaurant


restaurants_crud = CRUDRestaurants(Restaurant)
