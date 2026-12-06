"""High-quality QR code generation and payload formatting using qrcode and Pillow."""

from io import BytesIO
from typing import Dict, Tuple

from PIL import Image
import qrcode
from qrcode.constants import ERROR_CORRECT_H, ERROR_CORRECT_M

# Preset color themes: key -> (fill_hex, back_hex)
COLOR_PRESETS: Dict[str, Tuple[str, str]] = {
    "classic": ("#000000", "#FFFFFF"),
    "ocean": ("#1E3A8A", "#EFF6FF"),
    "forest": ("#065F46", "#ECFDF5"),
    "royal": ("#5B21B6", "#F5F3FF"),
    "crimson": ("#991B1B", "#FEF2F2"),
    "sunset": ("#C2410C", "#FFF7ED"),
    "dark": ("#FFFFFF", "#111827"),
}


def _escape_wifi_field(value: str) -> str:
    """Escape special characters in Wi-Fi QR payload fields per ZXing specification."""
    for char in ("\\", ";", ",", ":", '"'):
        value = value.replace(char, f"\\{char}")
    return value


def format_wifi_payload(ssid: str, password: str, security: str) -> str:
    """Build standard Wi-Fi QR payload string."""
    escaped_ssid = _escape_wifi_field(ssid)
    if security == "nopass":
        return f"WIFI:T:nopass;S:{escaped_ssid};;"
    escaped_password = _escape_wifi_field(password)
    return f"WIFI:T:{security};S:{escaped_ssid};P:{escaped_password};;"


def format_phone_payload(phone: str) -> str:
    """Build standard tel: QR payload."""
    return f"tel:{phone}"


def format_email_payload(email: str) -> str:
    """Build standard mailto: QR payload."""
    return f"mailto:{email}"


def generate_qr_png(
    data: str,
    fill_color: str = "#000000",
    back_color: str = "#FFFFFF",
    min_size_px: int = 800,
) -> bytes:
    """Generate a crisp, high-resolution PNG QR code and return its raw bytes."""
    if not data:
        raise ValueError("QR code data cannot be empty.")

    # Use High error correction for short/medium payloads, Medium for very long text
    error_correction = ERROR_CORRECT_H if len(data) <= 800 else ERROR_CORRECT_M

    qr = qrcode.QRCode(
        version=None,  # Auto-select smallest version that fits
        error_correction=error_correction,
        box_size=16,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)

    img = qr.make_image(fill_color=fill_color, back_color=back_color).convert("RGB")

    # Guarantee crisp high-resolution output using nearest-neighbor scaling
    width, height = img.size
    if width < min_size_px or height < min_size_px:
        scale = max(1, (min_size_px + width - 1) // width)
        img = img.resize((width * scale, height * scale), Image.Resampling.NEAREST)

    buffer = BytesIO()
    img.save(buffer, format="PNG", optimize=True)
    return buffer.getvalue()
