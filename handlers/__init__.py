"""Router registry for QR Master bot handlers."""

from aiogram import Router
from aiogram.types import Message

from database.db import Database
from handlers import generate, history, scan, settings, start
from keyboards.inline import main_menu_kb
from services.i18n import t

fallback_router = Router(name="fallback")


@fallback_router.message()
async def handle_unknown_message(message: Message, db: Database) -> None:
    """Guide users back to the main menu when they send unexpected messages."""
    if message.from_user is None:
        return
    user = await db.get_user(message.from_user.id)
    await message.answer(
        text=t(user.language, "unknown_input"),
        reply_markup=main_menu_kb(user.language),
    )


def register_routers() -> list[Router]:
    """Return all handler routers in registration order."""
    return [
        start.router,
        generate.router,
        scan.router,
        history.router,
        settings.router,
        fallback_router,
    ]
