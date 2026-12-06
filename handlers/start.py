"""Start, main menu, help, cancel, and fallback handlers."""

from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from database.db import Database
from handlers.utils import edit_or_answer
from keyboards.inline import help_kb, main_menu_kb
from services.i18n import t

router = Router(name="start")


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext, db: Database) -> None:
    """Handle /start command and display welcome menu."""
    await state.clear()
    tg_user = message.from_user
    if tg_user is None:
        return

    detected_lang = "uz" if (tg_user.language_code or "").lower().startswith("uz") else "en"
    user = await db.ensure_user(
        user_id=tg_user.id,
        username=tg_user.username,
        full_name=tg_user.full_name,
        default_lang=detected_lang,
    )
    await message.answer(
        text=t(user.language, "welcome"),
        reply_markup=main_menu_kb(user.language),
    )


@router.message(Command("help"))
async def cmd_help(message: Message, state: FSMContext, db: Database) -> None:
    """Handle /help command."""
    await state.clear()
    if message.from_user is None:
        return
    user = await db.get_user(message.from_user.id)
    await message.answer(
        text=t(user.language, "help_text"),
        reply_markup=help_kb(user.language),
    )


@router.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext, db: Database) -> None:
    """Cancel any active FSM flow via /cancel command."""
    await state.clear()
    if message.from_user is None:
        return
    user = await db.get_user(message.from_user.id)
    await message.answer(
        text=t(user.language, "cancelled"),
        reply_markup=main_menu_kb(user.language),
    )


@router.callback_query(F.data == "menu:main")
async def cb_main_menu(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    """Return to the main menu."""
    await state.clear()
    user = await db.get_user(callback.from_user.id)
    await edit_or_answer(
        callback,
        text=t(user.language, "main_menu_title"),
        reply_markup=main_menu_kb(user.language),
    )
    await callback.answer()


@router.callback_query(F.data == "menu:help")
async def cb_help(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    """Display the help guide."""
    await state.clear()
    user = await db.get_user(callback.from_user.id)
    await edit_or_answer(
        callback,
        text=t(user.language, "help_text"),
        reply_markup=help_kb(user.language),
    )
    await callback.answer()


@router.callback_query(F.data == "action:cancel")
async def cb_cancel(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    """Cancel the current action via inline button."""
    await state.clear()
    user = await db.get_user(callback.from_user.id)
    await edit_or_answer(
        callback,
        text=t(user.language, "cancelled"),
        reply_markup=main_menu_kb(user.language),
    )
    await callback.answer()


@router.callback_query(F.data == "noop")
async def cb_noop(callback: CallbackQuery) -> None:
    """Acknowledge non-interactive indicator buttons (e.g. page counter)."""
    await callback.answer()
