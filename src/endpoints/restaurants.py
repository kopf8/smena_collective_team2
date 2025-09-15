from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from core.db import get_async_session
from crud.restaurants import restaurants_crud as rc
from services import Restaurant

router = APIRouter()


@router.patch(
    '/restaurants/{restaurant_id}/block',
    response_model=Restaurant,
)
async def block_restaurant(
    restaurant_id: int,
    session: AsyncSession = Depends(get_async_session),
) -> Restaurant:
    return await rc.block(restaurant_id, session)


@router.patch(
    '/restaurants/{restaurant_id}/unblock',
    response_model=Restaurant,
)
async def unblock_restaurant(
    restaurant_id: int,
    session: AsyncSession = Depends(get_async_session),
) -> Restaurant:
    return await rc.unblock(restaurant_id, session)
