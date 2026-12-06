"""Modern localized inline keyboards for QR Master bot."""

from typing import Sequence

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from database.db import QRRecord
from services.i18n import t
from services.qr_generator import COLOR_PRESETS

_TYPE_EMOJI = {
    "text": "📝",
    "url": "🌐",
    "wifi": "📶",
    "phone": "📞",
    "email": "📧",
    "scanned": "📷",
}


def main_menu_kb(lang: str) -> InlineKeyboardMarkup:
    """Primary navigation menu."""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=t(lang, "btn_generate"), callback_data="menu:generate"),
        InlineKeyboardButton(text=t(lang, "btn_scan"), callback_data="menu:scan"),
    )
    builder.row(
        InlineKeyboardButton(text=t(lang, "btn_history"), callback_data="menu:history:1"),
        InlineKeyboardButton(text=t(lang, "btn_settings"), callback_data="menu:settings"),
    )
    builder.row(
        InlineKeyboardButton(text=t(lang, "btn_help"), callback_data="menu:help"),
    )
    return builder.as_markup()


def generate_menu_kb(lang: str) -> InlineKeyboardMarkup:
    """QR code category selection menu."""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=t(lang, "btn_type_text"), callback_data="gen:text"),
        InlineKeyboardButton(text=t(lang, "btn_type_url"), callback_data="gen:url"),
    )
    builder.row(
        InlineKeyboardButton(text=t(lang, "btn_type_wifi"), callback_data="gen:wifi"),
        InlineKeyboardButton(text=t(lang, "btn_type_phone"), callback_data="gen:phone"),
    )
    builder.row(
        InlineKeyboardButton(text=t(lang, "btn_type_email"), callback_data="gen:email"),
    )
    builder.row(
        InlineKeyboardButton(
            text=t(lang, "btn_customize_colors"), callback_data="settings:presets"
        ),
    )
    builder.row(
        InlineKeyboardButton(text=t(lang, "btn_back"), callback_data="menu:main"),
    )
    return builder.as_markup()


def wifi_security_kb(lang: str) -> InlineKeyboardMarkup:
    """Wi-Fi encryption selection keyboard."""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=t(lang, "btn_wifi_wpa"), callback_data="wifi_sec:WPA"),
    )
    builder.row(
        InlineKeyboardButton(text=t(lang, "btn_wifi_wep"), callback_data="wifi_sec:WEP"),
    )
    builder.row(
        InlineKeyboardButton(
            text=t(lang, "btn_wifi_nopass"), callback_data="wifi_sec:nopass"
        ),
    )
    builder.row(
        InlineKeyboardButton(text=t(lang, "btn_cancel"), callback_data="action:cancel"),
    )
    return builder.as_markup()


def cancel_kb(lang: str) -> InlineKeyboardMarkup:
    """Simple cancel button during active FSM input."""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=t(lang, "btn_cancel"), callback_data="action:cancel"),
    )
    return builder.as_markup()


def qr_result_kb(lang: str, record_id: int) -> InlineKeyboardMarkup:
    """Action buttons shown beneath a generated QR code image."""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=t(lang, "btn_download_png"),
            callback_data=f"qr:download:{record_id}",
        ),
    )
    builder.row(
        InlineKeyboardButton(
            text=t(lang, "btn_generate_another"), callback_data="menu:generate"
        ),
        InlineKeyboardButton(text=t(lang, "btn_main_menu"), callback_data="menu:main"),
    )
    return builder.as_markup()


def scan_result_kb(lang: str) -> InlineKeyboardMarkup:
    """Action buttons shown after scanning a QR code."""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=t(lang, "btn_scan_another"), callback_data="menu:scan"),
        InlineKeyboardButton(text=t(lang, "btn_main_menu"), callback_data="menu:main"),
    )
    return builder.as_markup()


def history_empty_kb(lang: str) -> InlineKeyboardMarkup:
    """Keyboard shown when user has no history yet."""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=t(lang, "btn_generate"), callback_data="menu:generate"),
        InlineKeyboardButton(text=t(lang, "btn_scan"), callback_data="menu:scan"),
    )
    builder.row(
        InlineKeyboardButton(text=t(lang, "btn_main_menu"), callback_data="menu:main"),
    )
    return builder.as_markup()


def history_list_kb(
    lang: str, records: Sequence[QRRecord], page: int, total_pages: int
) -> InlineKeyboardMarkup:
    """Paginated list of user QR history items."""
    builder = InlineKeyboardBuilder()

    for record in records:
        emoji = _TYPE_EMOJI.get(record.qr_type, "📌")
        label = record.display_label.replace("\n", " ").strip()
        if len(label) > 32:
            label = label[:31] + "…"
        builder.row(
            InlineKeyboardButton(
                text=f"{emoji} {label}",
                callback_data=f"history:view:{record.id}:{page}",
            )
        )

    if total_pages > 1:
        nav_buttons = []
        if page > 1:
            nav_buttons.append(
                InlineKeyboardButton(
                    text=t(lang, "btn_prev_page"),
                    callback_data=f"menu:history:{page - 1}",
                )
            )
        nav_buttons.append(
            InlineKeyboardButton(text=f"{page} / {total_pages}", callback_data="noop")
        )
        if page < total_pages:
            nav_buttons.append(
                InlineKeyboardButton(
                    text=t(lang, "btn_next_page"),
                    callback_data=f"menu:history:{page + 1}",
                )
            )
        builder.row(*nav_buttons)

    builder.row(
        InlineKeyboardButton(
            text=t(lang, "btn_clear_history"), callback_data="history:clear_ask"
        ),
        InlineKeyboardButton(text=t(lang, "btn_main_menu"), callback_data="menu:main"),
    )
    return builder.as_markup()


def history_detail_kb(lang: str, record_id: int, page: int) -> InlineKeyboardMarkup:
    """Detail view buttons for a single QR history entry."""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=t(lang, "btn_download_png"),
            callback_data=f"qr:download:{record_id}",
        ),
    )
    builder.row(
        InlineKeyboardButton(
            text=t(lang, "btn_delete_item"),
            callback_data=f"history:delete:{record_id}:{page}",
        ),
        InlineKeyboardButton(
            text=t(lang, "btn_back"),
            callback_data=f"menu:history:{page}",
        ),
    )
    builder.row(
        InlineKeyboardButton(text=t(lang, "btn_main_menu"), callback_data="menu:main"),
    )
    return builder.as_markup()


def history_clear_confirm_kb(lang: str) -> InlineKeyboardMarkup:
    """Confirmation dialog before clearing all history."""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=t(lang, "btn_confirm_clear"), callback_data="history:clear_confirm"
        ),
        InlineKeyboardButton(text=t(lang, "btn_cancel"), callback_data="menu:history:1"),
    )
    return builder.as_markup()


def settings_menu_kb(lang: str) -> InlineKeyboardMarkup:
    """Settings main menu."""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=t(lang, "btn_language"), callback_data="settings:lang"),
    )
    builder.row(
        InlineKeyboardButton(
            text=t(lang, "btn_color_presets"), callback_data="settings:presets"
        ),
    )
    builder.row(
        InlineKeyboardButton(
            text=t(lang, "btn_custom_fg"), callback_data="settings:custom_fg"
        ),
        InlineKeyboardButton(
            text=t(lang, "btn_custom_bg"), callback_data="settings:custom_bg"
        ),
    )
    builder.row(
        InlineKeyboardButton(
            text=t(lang, "btn_reset_colors"), callback_data="settings:reset_colors"
        ),
    )
    builder.row(
        InlineKeyboardButton(text=t(lang, "btn_main_menu"), callback_data="menu:main"),
    )
    return builder.as_markup()


def language_kb(lang: str) -> InlineKeyboardMarkup:
    """Language selector for English and Uzbek."""
    en_label = f"{t(lang, 'lang_en')} {'✅' if lang == 'en' else ''}".strip()
    uz_label = f"{t(lang, 'lang_uz')} {'✅' if lang == 'uz' else ''}".strip()

    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=en_label, callback_data="set_lang:en"),
        InlineKeyboardButton(text=uz_label, callback_data="set_lang:uz"),
    )
    builder.row(
        InlineKeyboardButton(text=t(lang, "btn_back"), callback_data="menu:settings"),
    )
    return builder.as_markup()


def color_presets_kb(
    lang: str, current_fill: str, current_back: str
) -> InlineKeyboardMarkup:
    """Preset QR color theme buttons."""
    builder = InlineKeyboardBuilder()
    for preset_key, (fill_hex, back_hex) in COLOR_PRESETS.items():
        active = (
            current_fill.upper() == fill_hex.upper()
            and current_back.upper() == back_hex.upper()
        )
        label = t(lang, f"preset_{preset_key}")
        if active:
            label = f"{label} ✅"
        builder.row(
            InlineKeyboardButton(
                text=label, callback_data=f"set_preset:{preset_key}"
            )
        )

    builder.row(
        InlineKeyboardButton(
            text=t(lang, "btn_custom_fg"), callback_data="settings:custom_fg"
        ),
        InlineKeyboardButton(
            text=t(lang, "btn_custom_bg"), callback_data="settings:custom_bg"
        ),
    )
    builder.row(
        InlineKeyboardButton(text=t(lang, "btn_back"), callback_data="menu:settings"),
        InlineKeyboardButton(text=t(lang, "btn_main_menu"), callback_data="menu:main"),
    )
    return builder.as_markup()


def help_kb(lang: str) -> InlineKeyboardMarkup:
    """Help screen navigation buttons."""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=t(lang, "btn_generate"), callback_data="menu:generate"),
        InlineKeyboardButton(text=t(lang, "btn_scan"), callback_data="menu:scan"),
    )
    builder.row(
        InlineKeyboardButton(text=t(lang, "btn_main_menu"), callback_data="menu:main"),
    )
    return builder.as_markup()
