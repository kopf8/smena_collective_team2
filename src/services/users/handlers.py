from aiogram import F, Router, types
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.logger import logger
from constants import CheckpointType
from constants_kb.intern import (
    ANSWER_FOR_REACTION_TEXT,
    CAUSE_STOP_INTERNSHIP_TEXT,
    INTERN_DIALOG_ANSWER_TEXT,
    INTERN_DIALOG_MANAGER_TEXT,
    INTERN_FEEDBACK_TEXT,
    INTERN_QUIZZES_TEXT,
    INTERN_ROADMAPS_MENU_TEXT,
    MAIN_MENU_TEXT,
    REACTION_BUTTON_1,
    REACTION_BUTTON_2,
    REACTION_BUTTON_3,
    SEND_MESSAGE_TEXT,
    STOP_INTERNSHIP_NOTIFICATION,
)
from core.db import AsyncSessionLocal
from crud.users import users_crud
from services.roadmaps.models import (
    Notice,
)
from services.users.keyboards import (
    CAUSE_STOP_INTERNSHIOP_KB,
    INTERN_DIALOG_MANAGER_KB,
    INTERN_FEEDBACK_KB,
    INTERN_MAIN_MENU_KB,
    INTERN_QUIZZES_KB,
    INTERN_ROADMAPS_FEEDBACK_STAGE_KB,
    INTERN_ROADMAPS_NOTICE_STAGE_KB,
    INTERN_ROADMAPS_QUIZZES_STAGE_KB,
    STOP_INTERNSHIOP_KB,
)

INTERN_KEYBOARD_MAPPING = {
    CheckpointType.NOTICE: INTERN_ROADMAPS_NOTICE_STAGE_KB,
    CheckpointType.FEEDBACK: INTERN_ROADMAPS_FEEDBACK_STAGE_KB,
    CheckpointType.TEST: INTERN_ROADMAPS_QUIZZES_STAGE_KB,
}


router_intern = Router()


class InternState(StatesGroup):
    """Стартовый стэйт."""

    START = State()
    USERS = State()
    RESTAURANTS = State()
    ROADMAPS = State()
    TESTS = State()


class InternDialogState(StatesGroup):
    """Состояния диалога с менеджером."""

    WRITE_MESSAGE = State()


class UserPointMenu(StatesGroup):
    """Состояния объекта."""

    intern_menu_stage = State()
    type_checkpoint_stage = State()
    stop_intern_stage = State()
    connect_manager_stage = State()
    choise_raction = State()
    choise_yes_no = State()


# Переход в главное меню
@router_intern.callback_query(F.data == 'intern_menu')
async def intern_intern_menu_callback(
    callback: types.CallbackQuery,
) -> None:
    await callback.message.answer(  # type: ignore
        MAIN_MENU_TEXT,
        reply_markup=INTERN_MAIN_MENU_KB,
    )
    await callback.message.delete()  # type: ignore


checkpoint = None


# 1. Ветка - этап роудмапа
@router_intern.callback_query(
        F.data == 'intern_roadmaps_stage')
async def intern_roadmaps_stage(
    callback: types.CallbackQuery,
    state: FSMContext,
    session: AsyncSession = AsyncSessionLocal(),
) -> None:
    intern_id = callback.from_user.id
    checkpoint = await users_crud.get_checkpoint_by_telegram_id(
        session, intern_id)
    if checkpoint is None:
        await callback.answer('Вас нет в БД.\nОбратитесь к менеджеру.')
    else:
        type_checkpoint = checkpoint.type_checkpoint
        keyboard = INTERN_KEYBOARD_MAPPING.get(type_checkpoint)
        await callback.message.answer(  # type: ignore
            INTERN_ROADMAPS_MENU_TEXT,
            reply_markup=keyboard,
        )
        # await state.update_data(choise_menu=callback.data)
        await state.set_state(UserPointMenu.type_checkpoint_stage)
        await callback.message.delete()  # type: ignore


#  1.1 Ветка - Уведомление
@router_intern.callback_query(UserPointMenu.type_checkpoint_stage,
                              F.data == 'intern_notice')
async def notice_intern_roadmaps_stage(
    callback: types.CallbackQuery,
    state: FSMContext,
    session: AsyncSession = AsyncSessionLocal(),
) -> None:
    await state.update_data(choise_menu=callback.data)
    intern_id = callback.from_user.id
    checkpoint = await users_crud.get_checkpoint_by_telegram_id(
        session, intern_id)
    if checkpoint is None:
        await callback.answer('Вам не назначен этап.\nОбратитесь к менеджеру.')
    else:
        db_obj = await session.execute(
            select(Notice).where(
                Notice.checkpoint_id == checkpoint.id,
            ),
        )
        notise = db_obj.scalars().first()
        reactions = notise.notice_reactions[0].split()
        builder = InlineKeyboardBuilder()
        for reaction in reactions:
            builder.add(InlineKeyboardButton(
                text=reaction,
                callback_data=f'num_{reaction}'),
            )
        await callback.message.answer(  # type: ignore
            'Вам пришло уведомление. оставьте реакцию!',
            reply_markup=builder.as_markup(),
        )
        await state.set_state(UserPointMenu.choise_raction)
        await callback.message.delete()  # type: ignore


@router_intern.callback_query(
        F.data.startswith("num_"),
        UserPointMenu.choise_raction)
async def callbacks_num(
    callback: types.CallbackQuery,
    state: FSMContext,
) -> None:
    action = callback.data.split("_")[1]  # type: ignore
    reactions = [REACTION_BUTTON_1, REACTION_BUTTON_2, REACTION_BUTTON_3]
    for reaction in reactions:
        if reaction == action:
            # await write_reaction_db(reaction)
            break
    await callback.answer(ANSWER_FOR_REACTION_TEXT)
    await state.set_state(state=None)
    await callback.message.delete()  # type: ignore


# 1.2 Тест
@router_intern.callback_query(
        F.data == 'intern_quizzes',
        UserPointMenu.type_checkpoint_stage)
async def quzizzes_intern_roadmaps_stage(
    callback: types.CallbackQuery,
) -> None:
    await callback.message.answer(  # type: ignore
        INTERN_QUIZZES_TEXT,
        reply_markup=INTERN_QUIZZES_KB,
    )
    await callback.message.delete()  # type: ignore


# 1.3 Обратная связь
@router_intern.callback_query(F.data == 'intern_feedback')
async def feedback_intern_roadmaps_stage(
    callback: types.CallbackQuery,
) -> None:
    await callback.message.answer(  # type: ignore
        INTERN_FEEDBACK_TEXT,
        reply_markup=INTERN_FEEDBACK_KB,
    )
    await callback.message.delete()  # type: ignore


# 2. Ветка - прекратит стажировку
# 2.1 Прекратить стажировку
@router_intern.callback_query(
        # InternState.START,
        F.data == 'stop_internship')
async def stop_internship( # noqa
    callback: types.CallbackQuery,
    state: FSMContext,
):
    await state.update_data(choise_menu=callback.data)
    await callback.message.answer(  # type: ignore
        STOP_INTERNSHIP_NOTIFICATION,
        reply_markup=STOP_INTERNSHIOP_KB,
    )
    # await callback.message.delete()
    await state.set_state(UserPointMenu.choise_yes_no)
    await callback.message.delete()  # type: ignore


# 2.2 Да
@router_intern.callback_query(F.data == 'yes', UserPointMenu.choise_yes_no)
async def intern_feedback(callback: types.CallbackQuery): # noqa
    await callback.message.answer(  # type: ignore
        CAUSE_STOP_INTERNSHIP_TEXT,
        reply_markup=CAUSE_STOP_INTERNSHIOP_KB,
    )
    intern = callback.message.from_user
    logger.info(f'Стажер {intern.first_name} {intern.last_name} добровольно'
                ' прекратил стажировку')
    await callback.message.delete()  # type: ignore


# 3. Ветка - Связь с менеджером
# 3.1 Связь с менеджером
@router_intern.callback_query(F.data == 'contact_manager')
async def contact_manager(callback: types.CallbackQuery): # noqa
    await callback.message.answer(  # type: ignore
        INTERN_DIALOG_MANAGER_TEXT,
        reply_markup=INTERN_DIALOG_MANAGER_KB,
    )
    await callback.message.delete()


@router_intern.callback_query(F.data == 'write_message')
async def write_message(callback: types.CallbackQuery, state: FSMContext): # noqa
    await state.set_state(InternDialogState.WRITE_MESSAGE)
    await callback.message.answer(  # type: ignore
        SEND_MESSAGE_TEXT,
    )
    await callback.message.delete()


@router_intern.message(InternDialogState.WRITE_MESSAGE)
async def save_message(message: types.Message,
                       state: FSMContext,
                       async_session: AsyncSession) -> None:
    """Сохранение сообщения и отправка его менеджеру."""
    await state.update_data(message_text=message.text)
    await state.clear()

    user_id = await users_crud.get_user_id_by_telegram_id(
        message.from_user.id,
        async_session,
    )
    intern_id = await users_crud.get_intern_id_by_user_id(
        user_id,
        async_session,
    )
    manager_id = await users_crud.get_manager_id_by_intern_id(
        intern_id,
        async_session,
    )
    manager_telegram_id = await users_crud.get_telegram_id_by_manager_id(
        manager_id,
        async_session,
    )
    message_text = (
        f'Вам пришло сообщение от стажера '
        f'<a href="tg://user?id={message.from_user.id}">'
        f'{message.from_user.first_name}</a>:\n\n'
        f'<b>{message.text}</b>'
    )
    await message.bot.send_message(
        manager_telegram_id,
        message_text,
        parse_mode="HTML",
    )
    await message.answer(
        INTERN_DIALOG_ANSWER_TEXT,
        reply_markup=INTERN_DIALOG_MANAGER_KB,
    )
    await message.delete()
