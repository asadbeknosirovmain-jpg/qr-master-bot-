"""Shared helper utilities for handlers."""

from aiogram.exceptions import TelegramBadRequest
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, Message


async def edit_or_answer(
    callback: CallbackQuery,
    text: str,
    reply_markup: InlineKeyboardMarkup | None = None,
) -> None:
    """Edit the callback message if it is a text message, otherwise send a new message.

    This prevents crashes when users tap navigation buttons attached to photo or document
    messages (such as a generated QR code).
    """
    msg = callback.message
    if isinstance(msg, Message) and msg.text is not None:
        try:
            await msg.edit_text(text=text, reply_markup=reply_markup)
            return
        except TelegramBadRequest as exc:
            if "message is not modified" in str(exc).lower():
                return
    if isinstance(msg, Message):
        await msg.answer(text=text, reply_markup=reply_markup)
