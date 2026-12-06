"""QR code image scanning service using OpenCV and Pillow."""

from io import BytesIO
from typing import List

import cv2
import numpy as np
from PIL import Image, ImageOps


def _decode_from_array(detector: cv2.QRCodeDetector, img: np.ndarray) -> List[str]:
    """Attempt multi-QR and single-QR decoding on an OpenCV image array."""
    results: List[str] = []

    try:
        ok, decoded_info, _, _ = detector.detectAndDecodeMulti(img)
        if ok and decoded_info:
            for item in decoded_info:
                if item and item.strip():
                    results.append(item)
    except cv2.error:
        pass

    if not results:
        try:
            data, _, _ = detector.detectAndDecode(img)
            if data and data.strip():
                results.append(data)
        except cv2.error:
            pass

    return results


def scan_qr_from_bytes(image_bytes: bytes) -> List[str]:
    """Extract QR code text(s) from raw image bytes.

    Uses multiple preprocessing passes (original, grayscale, inverted for dark-mode QR,
    Otsu threshold, and upscaling for small images) to maximize recognition accuracy.
    """
    if not image_bytes:
        return []

    # Open with Pillow to handle EXIF rotation and broad format support (PNG, JPEG, WEBP)
    pil_img = Image.open(BytesIO(image_bytes))
    pil_img = ImageOps.exif_transpose(pil_img)

    # Composite transparent PNGs onto a white background
    if pil_img.mode in ("RGBA", "LA") or (
        pil_img.mode == "P" and "transparency" in pil_img.info
    ):
        rgba = pil_img.convert("RGBA")
        background = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        pil_img = Image.alpha_composite(background, rgba).convert("RGB")
    else:
        pil_img = pil_img.convert("RGB")

    rgb_array = np.array(pil_img)
    bgr = cv2.cvtColor(rgb_array, cv2.COLOR_RGB2BGR)

    # Upscale small images for better detector reliability
    h, w = bgr.shape[:2]
    if min(h, w) < 400:
        scale = max(2, 600 // max(1, min(h, w)))
        bgr = cv2.resize(bgr, (w * scale, h * scale), interpolation=cv2.INTER_CUBIC)

    detector = cv2.QRCodeDetector()

    # Pass 1: Original BGR image
    results = _decode_from_array(detector, bgr)
    if results:
        return list(dict.fromkeys(results))

    # Pass 2: Grayscale
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    results = _decode_from_array(detector, gray)
    if results:
        return list(dict.fromkeys(results))

    # Pass 3: Inverted grayscale (handles dark-mode / light-on-dark QR codes)
    inverted = cv2.bitwise_not(gray)
    results = _decode_from_array(detector, inverted)
    if results:
        return list(dict.fromkeys(results))

    # Pass 4: Otsu binary threshold
    _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    results = _decode_from_array(detector, thresh)
    if results:
        return list(dict.fromkeys(results))

    # Pass 5: Inverted Otsu threshold
    _, inv_thresh = cv2.threshold(inverted, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    results = _decode_from_array(detector, inv_thresh)
    return list(dict.fromkeys(results))
