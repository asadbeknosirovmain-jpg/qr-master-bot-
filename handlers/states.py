"""Finite State Machine (FSM) states for QR Master bot flows."""

from aiogram.fsm.state import State, StatesGroup


class GenerateQRStates(StatesGroup):
    """States for collecting input to generate QR codes."""

    waiting_text = State()
    waiting_url = State()
    waiting_wifi_ssid = State()
    waiting_wifi_security = State()
    waiting_wifi_password = State()
    waiting_phone = State()
    waiting_email = State()


class ScanQRStates(StatesGroup):
    """States for scanning QR codes from uploaded images."""

    waiting_image = State()


class SettingsStates(StatesGroup):
    """States for custom HEX color input in settings."""

    waiting_custom_fg = State()
    waiting_custom_bg = State()
