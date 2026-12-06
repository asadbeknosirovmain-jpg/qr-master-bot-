"""Handlers for browsing, viewing, and managing user QR code history."""

import math

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery

from config import Config
from database.db import Database
from handlers.utils import edit_or_answer
from keyboards.inline import (
    history_clear_confirm_kb,
    history_detail_kb,
    history_empty_kb,
    history_list_kb,
)
from services.i18n import safe_html, t, type_label

router = Router(name="history")


async def _show_history_page(
    callback: CallbackQuery, db: Database, config: Config, page: int
) -> None:
    """Render a paginated list of the user's QR history."""
    user = await db.get_user(callback.from_user.id)
    page_size = config.history_page_size
    records, total = await db.get_history_page(
        user_id=callback.from_user.id, page=page, page_size=page_size
    )

    if total == 0:
        await edit_or_answer(
            callback,
            text=t(user.language, "history_empty"),
            reply_markup=history_empty_kb(user.language),
        )
        return

    total_pages = max(1, math.ceil(total / page_size))
    if page > total_pages:
        page = total_pages
        records, total = await db.get_history_page(
            user_id=callback.from_user.id, page=page, page_size=page_size
        )

    await edit_or_answer(
        callback,
        text=t(
            user.language,
            "history_title",
            page=page,
            total_pages=total_pages,
            total=total,
        ),
        reply_markup=history_list_kb(user.language, records, page, total_pages),
    )


@router.callback_query(F.data.startswith("menu:history:"))
async def cb_history_page(
    callback: CallbackQuery, state: FSMContext, db: Database, config: Config
) -> None:
    """Open the user's QR history at the requested page."""
    await state.clear()
    try:
        page = int((callback.data or "menu:history:1").split(":")[2])
    except (IndexError, ValueError):
        page = 1

    await _show_history_page(callback, db, config, page=max(1, page))
    await callback.answer()


@router.callback_query(F.data.startswith("history:view:"))
async def cb_history_view(callback: CallbackQuery, db: Database) -> None:
    """Show full details for a selected history item."""
    user = await db.get_user(callback.from_user.id)
    parts = (callback.data or "").split(":")
    try:
        record_id = int(parts[2])
        page = int(parts[3]) if len(parts) > 3 else 1
    except (IndexError, ValueError):
        await callback.answer(t(user.language, "err_record_not_found"), show_alert=True)
        return

    record = await db.get_record(callback.from_user.id, record_id)
    if record is None:
        await callback.answer(t(user.language, "err_record_not_found"), show_alert=True)
        return

    await edit_or_answer(
        callback,
        text=t(
            user.language,
            "history_detail",
            record_id=record.id,
            qr_type=type_label(user.language, record.qr_type),
            created_at=record.created_at,
            fill=record.fill_color,
            back=record.back_color,
            content=safe_html(record.content, max_len=2500),
        ),
        reply_markup=history_detail_kb(user.language, record.id, page),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("history:delete:"))
async def cb_history_delete(
    callback: CallbackQuery, db: Database, config: Config
) -> None:
    """Delete a single QR history entry and refresh the list."""
    user = await db.get_user(callback.from_user.id)
    parts = (callback.data or "").split(":")
    try:
        record_id = int(parts[2])
        page = int(parts[3]) if len(parts) > 3 else 1
    except (IndexError, ValueError):
        await callback.answer(t(user.language, "err_record_not_found"), show_alert=True)
        return

    await db.delete_record(callback.from_user.id, record_id)
    await callback.answer(t(user.language, "history_item_deleted"))
    await _show_history_page(callback, db, config, page=max(1, page))


@router.callback_query(F.data == "history:clear_ask")
async def cb_history_clear_ask(callback: CallbackQuery, db: Database) -> None:
    """Prompt user to confirm clearing all history."""
    user = await db.get_user(callback.from_user.id)
    total = await db.count_history(callback.from_user.id)
    if total == 0:
        await edit_or_answer(
            callback,
            text=t(user.language, "history_empty"),
            reply_markup=history_empty_kb(user.language),
        )
        await callback.answer()
        return

    await edit_or_answer(
        callback,
        text=t(user.language, "history_clear_confirm", total=total),
        reply_markup=history_clear_confirm_kb(user.language),
    )
    await callback.answer()


@router.callback_query(F.data == "history:clear_confirm")
async def cb_history_clear_confirm(callback: CallbackQuery, db: Database) -> None:
    """Clear all QR history records for the current user."""
    user = await db.get_user(callback.from_user.id)
    await db.clear_history(callback.from_user.id)
    await edit_or_answer(
        callback,
        text=t(user.language, "history_cleared"),
        reply_markup=history_empty_kb(user.language),
    )
    await callback.answer()
