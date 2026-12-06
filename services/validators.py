"""Input validation utilities for QR Master bot."""

import re
from typing import Tuple
from urllib.parse import urlparse

_EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
_HEX_RE = re.compile(r"^#?([0-9A-Fa-f]{3}|[0-9A-Fa-f]{6})$")
_DOMAIN_RE = re.compile(
    r"^(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+[A-Za-z]{2,63}$"
)
_IPV4_RE = re.compile(r"^(?:\d{1,3}\.){3}\d{1,3}$")


def validate_text(text: str, max_length: int = 2000) -> Tuple[bool, str]:
    """Validate general text input. Returns (is_valid, cleaned_text_or_error_key)."""
    cleaned = text.strip()
    if not cleaned:
        return False, "err_text_empty"
    if len(cleaned) > max_length:
        return False, "err_text_too_long"
    return True, cleaned


def validate_url(raw_url: str) -> Tuple[bool, str]:
    """Validate and normalize a website URL."""
    cleaned = raw_url.strip()
    if not cleaned or " " in cleaned:
        return False, "err_invalid_url"

    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", cleaned):
        cleaned = f"https://{cleaned}"

    parsed = urlparse(cleaned)
    if parsed.scheme not in ("http", "https"):
        return False, "err_invalid_url"

    host = (parsed.hostname or "").strip()
    if not host:
        return False, "err_invalid_url"

    if host != "localhost" and not _DOMAIN_RE.match(host) and not _IPV4_RE.match(host):
        return False, "err_invalid_url"

    return True, cleaned


def validate_phone(raw_phone: str) -> Tuple[bool, str]:
    """Validate and normalize a phone number."""
    cleaned = raw_phone.strip()
    if not cleaned:
        return False, "err_invalid_phone"

    has_plus = cleaned.startswith("+")
    # Remove common formatting characters
    digits_only = re.sub(r"[\s\-().]", "", cleaned[1:] if has_plus else cleaned)

    if not digits_only.isdigit() or not (7 <= len(digits_only) <= 15):
        return False, "err_invalid_phone"

    normalized = f"+{digits_only}" if has_plus else digits_only
    return True, normalized


def validate_email(raw_email: str) -> Tuple[bool, str]:
    """Validate and normalize an email address."""
    cleaned = raw_email.strip()
    if not _EMAIL_RE.match(cleaned) or len(cleaned) > 254:
        return False, "err_invalid_email"
    return True, cleaned


def validate_wifi_ssid(raw_ssid: str) -> Tuple[bool, str]:
    """Validate Wi-Fi SSID (1 to 32 characters)."""
    cleaned = raw_ssid.strip()
    if not (1 <= len(cleaned) <= 32):
        return False, "err_invalid_ssid"
    return True, cleaned


def validate_wifi_password(raw_password: str, security: str) -> Tuple[bool, str]:
    """Validate Wi-Fi password based on selected security protocol."""
    password = raw_password.strip()
    if security == "nopass":
        return True, ""
    if security == "WPA":
        if not (8 <= len(password) <= 63):
            return False, "err_invalid_wifi_pass_wpa"
        return True, password
    if security == "WEP":
        if len(password) < 5 or len(password) > 26:
            return False, "err_invalid_wifi_pass_wep"
        return True, password
    return True, password


def validate_hex_color(raw_color: str) -> Tuple[bool, str]:
    """Validate and normalize a HEX color to #RRGGBB uppercase."""
    match = _HEX_RE.match(raw_color.strip())
    if not match:
        return False, "err_invalid_hex"
    hex_part = match.group(1)
    if len(hex_part) == 3:
        hex_part = "".join(ch * 2 for ch in hex_part)
    return True, f"#{hex_part.upper()}"


def _relative_luminance(hex_color: str) -> float:
    """Calculate WCAG relative luminance for a #RRGGBB hex color."""
    hex_color = hex_color.lstrip("#")
    r, g, b = (int(hex_color[i : i + 2], 16) / 255.0 for i in (0, 2, 4))

    def linearize(channel: float) -> float:
        return channel / 12.92 if channel <= 0.03928 else ((channel + 0.055) / 1.055) ** 2.4

    return 0.2126 * linearize(r) + 0.7152 * linearize(g) + 0.0722 * linearize(b)


def has_sufficient_contrast(fill_hex: str, back_hex: str, min_ratio: float = 2.0) -> bool:
    """Ensure foreground and background colors have enough contrast to remain scannable."""
    l1 = _relative_luminance(fill_hex)
    l2 = _relative_luminance(back_hex)
    lighter, darker = max(l1, l2), min(l1, l2)
    ratio = (lighter + 0.05) / (darker + 0.05)
    return ratio >= min_ratio
