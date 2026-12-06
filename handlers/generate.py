"""Handlers for generating QR codes and downloading high-quality PNG files."""

import asyncio
import logging

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import BufferedInputFile, CallbackQuery, Message

from config import Config
from database.db import Database
from handlers.states import GenerateQRStates
from handlers.utils import edit_or_answer
from keyboards.inline import (
    cancel_kb,
    generate_menu_kb,
    qr_result_kb,
    wifi_security_kb,
)
from services.i18n import safe_html, t, type_label
from services.qr_generator import (
    format_email_payload,
    format_phone_payload,
    format_wifi_payload,
    generate_qr_png,
)
from services.validators import (
    validate_email,
    validate_phone,
    validate_text,
    validate_url,
    validate_wifi_password,
    validate_wifi_ssid,
)

logger = logging.getLogger(__name__)
router = Router(name="generate")


async def _send_generated_qr(
    target_message: Message,
    user_id: int,
    db: Database,
    qr_type: str,
    payload: str,
    display_label: str,
) -> None:
    """Generate QR PNG, store in SQLite history, and send preview with Download button."""
    user = await db.get_user(user_id)
    png_bytes = await asyncio.to_thread(
        generate_qr_png,
        payload,
        user.fill_color,
        user.back_color,
    )

    record_id = await db.add_history(
        user_id=user_id,
        qr_type=qr_type,
        content=payload,
        display_label=display_label,
        fill_color=user.fill_color,
        back_color=user.back_color,
    )

    caption = t(
        user.language,
        "qr_generated_caption",
        qr_type=type_label(user.language, qr_type),
        content=safe_html(display_label, max_len=250),
        fill=user.fill_color,
        back=user.back_color,
    )

    photo = BufferedInputFile(png_bytes, filename=f"qr_master_{qr_type}_{record_id}.png")
    await target_message.answer_photo(
        photo=photo,
        caption=caption,
        reply_markup=qr_result_kb(user.language, record_id),
    )


@router.callback_query(F.data == "menu:generate")
async def cb_generate_menu(
    callback: CallbackQuery, state: FSMContext, db: Database
) -> None:
    """Show the QR generation type selection menu."""
    await state.clear()
    user = await db.get_user(callback.from_user.id)
    await edit_or_answer(
        callback,
        text=t(
            user.language,
            "gen_menu_title",
            fill=user.fill_color,
            back=user.back_color,
        ),
        reply_markup=generate_menu_kb(user.language),
    )
    await callback.answer()


@router.callback_query(F.data == "gen:text")
async def cb_gen_text(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    user = await db.get_user(callback.from_user.id)
    await state.set_state(GenerateQRStates.waiting_text)
    await edit_or_answer(
        callback,
        text=t(user.language, "prompt_text"),
        reply_markup=cancel_kb(user.language),
    )
    await callback.answer()


@router.callback_query(F.data == "gen:url")
async def cb_gen_url(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    user = await db.get_user(callback.from_user.id)
    await state.set_state(GenerateQRStates.waiting_url)
    await edit_or_answer(
        callback,
        text=t(user.language, "prompt_url"),
        reply_markup=cancel_kb(user.language),
    )
    await callback.answer()


@router.callback_query(F.data == "gen:wifi")
async def cb_gen_wifi(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    user = await db.get_user(callback.from_user.id)
    await state.set_state(GenerateQRStates.waiting_wifi_ssid)
    await edit_or_answer(
        callback,
        text=t(user.language, "prompt_wifi_ssid"),
        reply_markup=cancel_kb(user.language),
    )
    await callback.answer()


@router.callback_query(F.data == "gen:phone")
async def cb_gen_phone(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    user = await db.get_user(callback.from_user.id)
    await state.set_state(GenerateQRStates.waiting_phone)
    await edit_or_answer(
        callback,
        text=t(user.language, "prompt_phone"),
        reply_markup=cancel_kb(user.language),
    )
    await callback.answer()


@router.callback_query(F.data == "gen:email")
async def cb_gen_email(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    user = await db.get_user(callback.from_user.id)
    await state.set_state(GenerateQRStates.waiting_email)
    await edit_or_answer(
        callback,
        text=t(user.language, "prompt_email"),
        reply_markup=cancel_kb(user.language),
    )
    await callback.answer()


@router.message(GenerateQRStates.waiting_text, F.text)
async def process_text_qr(
    message: Message, state: FSMContext, db: Database, config: Config
) -> None:
    if message.from_user is None or message.text is None:
        return
    user = await db.get_user(message.from_user.id)
    ok, result = validate_text(message.text, max_length=config.max_text_length)
    if not ok:
        await message.answer(
            t(user.language, result, max_len=config.max_text_length),
            reply_markup=cancel_kb(user.language),
        )
        return

    await state.clear()
    await _send_generated_qr(
        target_message=message,
        user_id=message.from_user.id,
        db=db,
        qr_type="text",
        payload=result,
        display_label=result,
    )


@router.message(GenerateQRStates.waiting_url, F.text)
async def process_url_qr(message: Message, state: FSMContext, db: Database) -> None:
    if message.from_user is None or message.text is None:
        return
    user = await db.get_user(message.from_user.id)
    ok, result = validate_url(message.text)
    if not ok:
        await message.answer(
            t(user.language, result),
            reply_markup=cancel_kb(user.language),
        )
        return

    await state.clear()
    await _send_generated_qr(
        target_message=message,
        user_id=message.from_user.id,
        db=db,
        qr_type="url",
        payload=result,
        display_label=result,
    )


@router.message(GenerateQRStates.waiting_wifi_ssid, F.text)
async def process_wifi_ssid(message: Message, state: FSMContext, db: Database) -> None:
    if message.from_user is None or message.text is None:
        return
    user = await db.get_user(message.from_user.id)
    ok, ssid = validate_wifi_ssid(message.text)
    if not ok:
        await message.answer(
            t(user.language, ssid),
            reply_markup=cancel_kb(user.language),
        )
        return

    await state.update_data(wifi_ssid=ssid)
    await state.set_state(GenerateQRStates.waiting_wifi_security)
    await message.answer(
        text=t(user.language, "prompt_wifi_security", ssid=safe_html(ssid)),
        reply_markup=wifi_security_kb(user.language),
    )


@router.callback_query(
    GenerateQRStates.waiting_wifi_security, F.data.startswith("wifi_sec:")
)
async def process_wifi_security(
    callback: CallbackQuery, state: FSMContext, db: Database
) -> None:
    security = (callback.data or "").split(":", 1)[1]
    if security not in ("WPA", "WEP", "nopass"):
        await callback.answer()
        return

    user = await db.get_user(callback.from_user.id)
    data = await state.get_data()
    ssid = str(data.get("wifi_ssid", ""))
    if not ssid:
        await state.clear()
        await callback.answer()
        return

    if security == "nopass":
        await state.clear()
        payload = format_wifi_payload(ssid=ssid, password="", security="nopass")
        display_label = f"Wi-Fi: {ssid} (Open)"
        await callback.answer()
        if isinstance(callback.message, Message):
            await _send_generated_qr(
                target_message=callback.message,
                user_id=callback.from_user.id,
                db=db,
                qr_type="wifi",
                payload=payload,
                display_label=display_label,
            )
        return

    await state.update_data(wifi_security=security)
    await state.set_state(GenerateQRStates.waiting_wifi_password)
    await edit_or_answer(
        callback,
        text=t(
            user.language,
            "prompt_wifi_password",
            ssid=safe_html(ssid),
            security=security,
        ),
        reply_markup=cancel_kb(user.language),
    )
    await callback.answer()


@router.message(GenerateQRStates.waiting_wifi_password, F.text)
async def process_wifi_password(
    message: Message, state: FSMContext, db: Database
) -> None:
    if message.from_user is None or message.text is None:
        return
    user = await db.get_user(message.from_user.id)
    data = await state.get_data()
    ssid = str(data.get("wifi_ssid", ""))
    security = str(data.get("wifi_security", "WPA"))

    ok, password = validate_wifi_password(message.text, security)
    if not ok:
        await message.answer(
            t(user.language, password),
            reply_markup=cancel_kb(user.language),
        )
        return

    await state.clear()
    payload = format_wifi_payload(ssid=ssid, password=password, security=security)
    display_label = f"Wi-Fi: {ssid} ({security})"
    await _send_generated_qr(
        target_message=message,
        user_id=message.from_user.id,
        db=db,
        qr_type="wifi",
        payload=payload,
        display_label=display_label,
    )


@router.message(GenerateQRStates.waiting_phone, F.text)
async def process_phone_qr(message: Message, state: FSMContext, db: Database) -> None:
    if message.from_user is None or message.text is None:
        return
    user = await db.get_user(message.from_user.id)
    ok, phone = validate_phone(message.text)
    if not ok:
        await message.answer(
            t(user.language, phone),
            reply_markup=cancel_kb(user.language),
        )
        return

    await state.clear()
    await _send_generated_qr(
        target_message=message,
        user_id=message.from_user.id,
        db=db,
        qr_type="phone",
        payload=format_phone_payload(phone),
        display_label=phone,
    )


@router.message(GenerateQRStates.waiting_email, F.text)
async def process_email_qr(message: Message, state: FSMContext, db: Database) -> None:
    if message.from_user is None or message.text is None:
        return
    user = await db.get_user(message.from_user.id)
    ok, email = validate_email(message.text)
    if not ok:
        await message.answer(
            t(user.language, email),
            reply_markup=cancel_kb(user.language),
        )
        return

    await state.clear()
    await _send_generated_qr(
        target_message=message,
        user_id=message.from_user.id,
        db=db,
        qr_type="email",
        payload=format_email_payload(email),
        display_label=email,
    )


@router.message(GenerateQRStates.waiting_text)
@router.message(GenerateQRStates.waiting_url)
@router.message(GenerateQRStates.waiting_wifi_ssid)
@router.message(GenerateQRStates.waiting_wifi_password)
@router.message(GenerateQRStates.waiting_phone)
@router.message(GenerateQRStates.waiting_email)
async def process_non_text_in_generate(message: Message, db: Database) -> None:
    """Politely inform the user when they send non-text content while text is expected."""
    if message.from_user is None:
        return
    user = await db.get_user(message.from_user.id)
    await message.answer(
        t(user.language, "err_expect_text"),
        reply_markup=cancel_kb(user.language),
    )


@router.callback_query(F.data.startswith("qr:download:"))
async def cb_download_qr_png(callback: CallbackQuery, db: Database) -> None:
    """Send the uncompressed, full-resolution PNG file for a stored QR code."""
    user = await db.get_user(callback.from_user.id)
    try:
        record_id = int((callback.data or "").split(":")[2])
    except (IndexError, ValueError):
        await callback.answer(t(user.language, "err_record_not_found"), show_alert=True)
        return

    record = await db.get_record(callback.from_user.id, record_id)
    if record is None:
        await callback.answer(t(user.language, "err_record_not_found"), show_alert=True)
        return

    await callback.answer(t(user.language, "downloading_toast"))

    try:
        png_bytes = await asyncio.to_thread(
            generate_qr_png,
            record.content,
            record.fill_color,
            record.back_color,
        )
    except Exception:
        logger.exception("Failed to regenerate PNG for record %s", record_id)
        if isinstance(callback.message, Message):
            await callback.message.answer(t(user.language, "unexpected_error"))
        return

    filename = f"QR_Master_{record.qr_type}_{record.id}.png"
    document = BufferedInputFile(png_bytes, filename=filename)
    caption = t(
        user.language,
        "download_caption",
        qr_type=type_label(user.language, record.qr_type),
        content=safe_html(record.display_label, max_len=250),
    )
    if isinstance(callback.message, Message):
        await callback.message.answer_document(document=document, caption=caption)
