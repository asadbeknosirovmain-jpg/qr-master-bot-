# QR Master — Telegram QR Code Generator & Scanner Bot

A clean, modern, bilingual (**English & Uzbek**) Telegram bot built with **Python 3** and **Aiogram 3** for generating high-quality customized QR codes and scanning QR code images.

## Features

- **Generate QR Codes** as high-resolution PNG images (`qrcode` + `Pillow`):
  - 📝 Plain Text
  - 🌐 Website URLs (with automatic validation & `https://` normalization)
  - 📶 Wi-Fi Networks (SSID, WPA/WEP/Open security, password)
  - 📞 Phone Numbers (`tel:`)
  - 📧 Email Addresses (`mailto:`)
- **Custom QR Colors**: 7 built-in color themes + custom Foreground/Background HEX colors with automatic contrast validation.
- **Download Lossless PNG**: Tap **⬇️ Download PNG** beneath any generated QR code (or from History) to receive the uncompressed file.
- **Scan QR Codes**: Upload a photo or image file (PNG, JPG, WEBP) to extract its text/link (supports standard and dark-mode QR codes).
- **SQLite History**: Paginated history of generated and scanned QR codes with detail view, re-download, single delete, and clear all.
- **Bilingual UI**: Full **English** and **Uzbek (O'zbekcha)** support.

## Project Structure

```text
qr code/
├── main.py                  # Bot entry point & polling startup
├── config.py                # Environment configuration (.env)
├── requirements.txt         # Python dependencies
├── .env.example             # Example environment variables
├── database/
│   ├── __init__.py
│   └── db.py                # Async SQLite database (users & history)
├── handlers/
│   ├── __init__.py
│   ├── states.py            # FSM states
│   ├── utils.py             # Safe message edit/answer helper
│   ├── start.py             # /start, /help, /cancel, main menu
│   ├── generate.py          # QR generation flows & PNG download
│   ├── scan.py              # QR image scanning handler
│   ├── history.py           # Paginated history & management
│   └── settings.py          # Language & color settings
├── keyboards/
│   ├── __init__.py
│   └── inline.py            # Localized inline keyboards
└── services/
    ├── __init__.py
    ├── i18n.py              # English & Uzbek translations
    ├── qr_generator.py      # High-res PNG QR generator
    ├── qr_scanner.py        # OpenCV + Pillow QR decoder
    └── validators.py        # Input & contrast validators
```

## Installation & Setup

### 1. Create a Telegram Bot Token
1. Open Telegram and message [@BotFather](https://t.me/BotFather).
2. Send `/newbot` and follow the instructions to name your bot (e.g., **QR Master**).
3. Copy the **HTTP API Token** provided by BotFather.

### 2. Create a Virtual Environment & Install Dependencies
**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure Your Environment Variables
Copy `.env.example` to `.env`:
```powershell
Copy-Item .env.example .env
```
Open `.env` and replace `your_telegram_bot_token_here` with your real token from BotFather:
```env
BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrSTUvwxYZ
```

### 4. Run the Bot
```powershell
python main.py
```
Open your bot in Telegram and send `/start`!
