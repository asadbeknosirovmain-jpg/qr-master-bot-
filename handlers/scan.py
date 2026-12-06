"""Handlers for scanning QR codes from uploaded photos or image documents."""

import asyncio
from io import BytesIO
import logging

from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from database.db import Database
from handlers.states import ScanQRStates
from handlers.utils import edit_or_answer
from keyboards.inline import cancel_kb, scan_result_kb
from services.i18n import safe_html, t
from services.qr_scanner import scan_qr_from_bytes

logger = logging.getLogger(__name__)
router = Router(name="scan")

MAX_IMAGE_BYTES = 10 * 1024 * 1024  # 10 MB


@router.callback_query(F.data == "menu:scan")
async def cb_scan_menu(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    """Enter QR scanning mode and prompt user to upload an image."""
    user = await db.get_user(callback.from_user.id)
    await state.set_state(ScanQRStates.waiting_image)
    await edit_or_answer(
        callback,
        text=t(user.language, "scan_prompt"),
        reply_markup=cancel_kb(user.language),
    )
    await callback.answer()


@router.message(ScanQRStates.waiting_image, F.photo | F.document)
async def process_scan_image(
    message: Message, state: FSMContext, bot: Bot, db: Database
) -> None:
    """Download the uploaded photo or image document and decode QR code(s)."""
    if message.from_user is None:
        return

    user = await db.get_user(message.from_user.id)
    file_id: str | None = None
    file_size: int = 0

    if message.photo:
        largest_photo = message.photo[-1]
        file_id = largest_photo.file_id
        file_size = largest_photo.file_size or 0
    elif message.document:
        mime = (message.document.mime_type or "").lower()
        if not mime.startswith("image/"):
            await message.answer(
                t(user.language, "scan_invalid_file"),
                reply_markup=cancel_kb(user.language),
            )
            return
        file_id = message.document.file_id
        file_size = message.document.file_size or 0

    if not file_id:
        await message.answer(
            t(user.language, "scan_invalid_file"),
            reply_markup=cancel_kb(user.language),
        )
        return

    if file_size > MAX_IMAGE_BYTES:
        await message.answer(
            t(user.language, "scan_file_too_large"),
            reply_markup=cancel_kb(user.language),
        )
        return

    status_msg = await message.answer(t(user.language, "scan_processing"))

    try:
        buffer = BytesIO()
        await bot.download(file=file_id, destination=buffer)
        decoded_items = await asyncio.to_thread(scan_qr_from_bytes, buffer.getvalue())
    except Exception:
        logger.exception("Error while scanning QR image for user %s", message.from_user.id)
        await status_msg.edit_text(
            t(user.language, "scan_not_found"),
            reply_markup=cancel_kb(user.language),
        )
        return

    if not decoded_items:
        await status_msg.edit_text(
            t(user.language, "scan_not_found"),
            reply_markup=cancel_kb(user.language),
        )
        return

    await state.clear()

    # Save decoded QR items into user history
    for item in decoded_items:
        await db.add_history(
            user_id=message.from_user.id,
            qr_type="scanned",
            content=item,
            display_label=item[:120],
            fill_color=user.fill_color,
            back_color=user.back_color,
        )

    if len(decoded_items) == 1:
        text = t(
            user.language,
            "scan_success",
            content=safe_html(decoded_items[0], max_len=3500),
        )
    else:
        formatted = "\n\n".join(
            f"<b>{idx}.</b> <code>{safe_html(val, max_len=1000)}</code>"
            for idx, val in enumerate(decoded_items, start=1)
        )
        text = t(
            user.language,
            "scan_success_multi",
            count=len(decoded_items),
            items=formatted,
        )

    await status_msg.edit_text(text=text, reply_markup=scan_result_kb(user.language))


@router.message(ScanQRStates.waiting_image)
async def process_non_image_in_scan(message: Message, db: Database) -> None:
    """Remind user to send an image while in scanning mode."""
    if message.from_user is None:
        return
    user = await db.get_user(message.from_user.id)
    await message.answer(
        t(user.language, "scan_invalid_file"),
        reply_markup=cancel_kb(user.language),
    )
