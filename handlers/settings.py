"""Handlers for user settings: language (UZ/EN) and QR code color customization."""

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from config import Config
from database.db import Database
from handlers.states import SettingsStates
from handlers.utils import edit_or_answer
from keyboards.inline import (
    cancel_kb,
    color_presets_kb,
    language_kb,
    settings_menu_kb,
)
from services.i18n import t
from services.qr_generator import COLOR_PRESETS
from services.validators import has_sufficient_contrast, validate_hex_color

router = Router(name="settings")


def _settings_text(lang: str, fill: str, back: str) -> str:
    lang_name = t(lang, "lang_uz") if lang == "uz" else t(lang, "lang_en")
    return t(lang, "settings_title", lang_name=lang_name, fill=fill, back=back)


@router.callback_query(F.data == "menu:settings")
async def cb_settings_menu(
    callback: CallbackQuery, state: FSMContext, db: Database
) -> None:
    """Open the settings menu."""
    await state.clear()
    user = await db.get_user(callback.from_user.id)
    await edit_or_answer(
        callback,
        text=_settings_text(user.language, user.fill_color, user.back_color),
        reply_markup=settings_menu_kb(user.language),
    )
    await callback.answer()


@router.callback_query(F.data == "settings:lang")
async def cb_language_menu(
    callback: CallbackQuery, state: FSMContext, db: Database
) -> None:
    """Show English / Uzbek language selector."""
    await state.clear()
    user = await db.get_user(callback.from_user.id)
    await edit_or_answer(
        callback,
        text=t(user.language, "language_title"),
        reply_markup=language_kb(user.language),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("set_lang:"))
async def cb_set_language(callback: CallbackQuery, db: Database) -> None:
    """Persist the chosen language and refresh the settings menu."""
    new_lang = (callback.data or "").split(":", 1)[1]
    if new_lang not in ("en", "uz"):
        await callback.answer()
        return

    await db.set_language(callback.from_user.id, new_lang)
    user = await db.get_user(callback.from_user.id)
    await edit_or_answer(
        callback,
        text=_settings_text(user.language, user.fill_color, user.back_color),
        reply_markup=settings_menu_kb(user.language),
    )
    await callback.answer(
        t(user.language, "language_updated").replace("<b>", "").replace("</b>", "")
    )


@router.callback_query(F.data == "settings:presets")
async def cb_color_presets(
    callback: CallbackQuery, state: FSMContext, db: Database
) -> None:
    """Show preset QR color themes."""
    await state.clear()
    user = await db.get_user(callback.from_user.id)
    await edit_or_answer(
        callback,
        text=t(
            user.language,
            "presets_title",
            fill=user.fill_color,
            back=user.back_color,
        ),
        reply_markup=color_presets_kb(user.language, user.fill_color, user.back_color),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("set_preset:"))
async def cb_apply_preset(callback: CallbackQuery, db: Database) -> None:
    """Apply a selected preset color theme."""
    preset_key = (callback.data or "").split(":", 1)[1]
    colors = COLOR_PRESETS.get(preset_key)
    if colors is None:
        await callback.answer()
        return

    fill_hex, back_hex = colors
    await db.set_colors(callback.from_user.id, fill_hex, back_hex)
    user = await db.get_user(callback.from_user.id)
    await edit_or_answer(
        callback,
        text=t(
            user.language,
            "presets_title",
            fill=user.fill_color,
            back=user.back_color,
        ),
        reply_markup=color_presets_kb(user.language, user.fill_color, user.back_color),
    )
    await callback.answer(f"🎨 {fill_hex} / {back_hex}")


@router.callback_query(F.data == "settings:custom_fg")
async def cb_custom_fg(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    """Prompt user for a custom foreground HEX color."""
    user = await db.get_user(callback.from_user.id)
    await state.set_state(SettingsStates.waiting_custom_fg)
    await edit_or_answer(
        callback,
        text=t(user.language, "prompt_custom_fg"),
        reply_markup=cancel_kb(user.language),
    )
    await callback.answer()


@router.callback_query(F.data == "settings:custom_bg")
async def cb_custom_bg(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    """Prompt user for a custom background HEX color."""
    user = await db.get_user(callback.from_user.id)
    await state.set_state(SettingsStates.waiting_custom_bg)
    await edit_or_answer(
        callback,
        text=t(user.language, "prompt_custom_bg"),
        reply_markup=cancel_kb(user.language),
    )
    await callback.answer()


@router.message(SettingsStates.waiting_custom_fg, F.text)
async def process_custom_fg(message: Message, state: FSMContext, db: Database) -> None:
    """Validate and save custom foreground HEX color."""
    if message.from_user is None or message.text is None:
        return
    user = await db.get_user(message.from_user.id)
    ok, hex_color = validate_hex_color(message.text)
    if not ok:
        await message.answer(
            t(user.language, hex_color),
            reply_markup=cancel_kb(user.language),
        )
        return

    if not has_sufficient_contrast(hex_color, user.back_color):
        await message.answer(
            t(user.language, "err_low_contrast"),
            reply_markup=cancel_kb(user.language),
        )
        return

    await db.set_colors(message.from_user.id, hex_color, user.back_color)
    await state.clear()
    updated = await db.get_user(message.from_user.id)
    await message.answer(
        t(
            updated.language,
            "colors_updated",
            fill=updated.fill_color,
            back=updated.back_color,
        )
        + "\n\n"
        + _settings_text(updated.language, updated.fill_color, updated.back_color),
        reply_markup=settings_menu_kb(updated.language),
    )


@router.message(SettingsStates.waiting_custom_bg, F.text)
async def process_custom_bg(message: Message, state: FSMContext, db: Database) -> None:
    """Validate and save custom background HEX color."""
    if message.from_user is None or message.text is None:
        return
    user = await db.get_user(message.from_user.id)
    ok, hex_color = validate_hex_color(message.text)
    if not ok:
        await message.answer(
            t(user.language, hex_color),
            reply_markup=cancel_kb(user.language),
        )
        return

    if not has_sufficient_contrast(user.fill_color, hex_color):
        await message.answer(
            t(user.language, "err_low_contrast"),
            reply_markup=cancel_kb(user.language),
        )
        return

    await db.set_colors(message.from_user.id, user.fill_color, hex_color)
    await state.clear()
    updated = await db.get_user(message.from_user.id)
    await message.answer(
        t(
            updated.language,
            "colors_updated",
            fill=updated.fill_color,
            back=updated.back_color,
        )
        + "\n\n"
        + _settings_text(updated.language, updated.fill_color, updated.back_color),
        reply_markup=settings_menu_kb(updated.language),
    )


@router.message(SettingsStates.waiting_custom_fg)
@router.message(SettingsStates.waiting_custom_bg)
async def process_non_text_in_settings(message: Message, db: Database) -> None:
    """Inform user to send a HEX color text message."""
    if message.from_user is None:
        return
    user = await db.get_user(message.from_user.id)
    await message.answer(
        t(user.language, "err_invalid_hex"),
        reply_markup=cancel_kb(user.language),
    )


@router.callback_query(F.data == "settings:reset_colors")
async def cb_reset_colors(
    callback: CallbackQuery, db: Database, config: Config
) -> None:
    """Reset QR code colors to default black-on-white."""
    await db.set_colors(
        callback.from_user.id,
        config.default_fill_color,
        config.default_back_color,
    )
    user = await db.get_user(callback.from_user.id)
    await edit_or_answer(
        callback,
        text=_settings_text(user.language, user.fill_color, user.back_color),
        reply_markup=settings_menu_kb(user.language),
    )
    await callback.answer("🔄 #000000 / #FFFFFF")
