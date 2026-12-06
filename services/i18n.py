"""Localization (English and Uzbek) for QR Master bot."""

from html import escape
from typing import Dict

SUPPORTED_LANGUAGES = ("en", "uz")

TRANSLATIONS: Dict[str, Dict[str, str]] = {
    "en": {
        # Main menu & welcome
        "welcome": (
            "👋 <b>Welcome to QR Master!</b>\n\n"
            "Your all-in-one assistant for creating and scanning high-quality QR codes.\n\n"
            "✨ <b>What I can do:</b>\n"
            "• Create QR codes for Text, URLs, Wi-Fi, Phone & Email\n"
            "• Customize QR code colors & download lossless PNG files\n"
            "• Scan and extract text from any QR code image\n"
            "• Save and manage your QR history\n\n"
            "👇 <i>Choose an option below to get started:</i>"
        ),
        "main_menu_title": "🏠 <b>QR Master — Main Menu</b>\n\nChoose an action below:",
        "btn_generate": "✨ Generate QR",
        "btn_scan": "📷 Scan QR",
        "btn_history": "📜 History",
        "btn_settings": "⚙️ Settings",
        "btn_help": "❓ Help",
        "btn_back": "⬅️ Back",
        "btn_main_menu": "🏠 Main Menu",
        "btn_cancel": "❌ Cancel",

        # Generate QR menu
        "gen_menu_title": (
            "✨ <b>Generate QR Code</b>\n\n"
            "Select the type of QR code you want to create:\n"
            "🎨 <i>Current colors:</i> <code>{fill}</code> on <code>{back}</code>"
        ),
        "btn_type_text": "📝 Text",
        "btn_type_url": "🌐 Website URL",
        "btn_type_wifi": "📶 Wi-Fi",
        "btn_type_phone": "📞 Phone Number",
        "btn_type_email": "📧 Email Address",
        "btn_customize_colors": "🎨 Customize Colors",

        # Type labels
        "type_text": "📝 Text",
        "type_url": "🌐 Website URL",
        "type_wifi": "📶 Wi-Fi",
        "type_phone": "📞 Phone",
        "type_email": "📧 Email",
        "type_scanned": "📷 Scanned QR",

        # Prompts for QR generation
        "prompt_text": (
            "📝 <b>Text QR Code</b>\n\n"
            "Send me the text you want to encode into a QR code.\n"
            "<i>(Maximum 2000 characters)</i>"
        ),
        "prompt_url": (
            "🌐 <b>Website URL QR Code</b>\n\n"
            "Send me a website link.\n"
            "<i>Example:</i> <code>https://example.com</code> or <code>telegram.org</code>"
        ),
        "prompt_wifi_ssid": (
            "📶 <b>Wi-Fi QR Code (Step 1/3)</b>\n\n"
            "Enter the Wi-Fi network name (<b>SSID</b>):"
        ),
        "prompt_wifi_security": (
            "📶 <b>Wi-Fi QR Code (Step 2/3)</b>\n\n"
            "Network: <b>{ssid}</b>\n"
            "Select the Wi-Fi security type:"
        ),
        "prompt_wifi_password": (
            "📶 <b>Wi-Fi QR Code (Step 3/3)</b>\n\n"
            "Network: <b>{ssid}</b> ({security})\n"
            "Enter the Wi-Fi password:"
        ),
        "btn_wifi_wpa": "🔒 WPA / WPA2 / WPA3",
        "btn_wifi_wep": "🔑 WEP",
        "btn_wifi_nopass": "🔓 Open (No Password)",
        "prompt_phone": (
            "📞 <b>Phone Number QR Code</b>\n\n"
            "Send the phone number (international format recommended).\n"
            "<i>Example:</i> <code>+998901234567</code> or <code>+14155552671</code>"
        ),
        "prompt_email": (
            "📧 <b>Email Address QR Code</b>\n\n"
            "Send the email address.\n"
            "<i>Example:</i> <code>hello@example.com</code>"
        ),

        # Validation errors
        "err_text_empty": "⚠️ Please send non-empty text.",
        "err_text_too_long": "⚠️ Text is too long! Maximum allowed length is {max_len} characters.",
        "err_invalid_url": (
            "⚠️ That doesn't look like a valid URL.\n"
            "Please try again, e.g. <code>https://example.com</code>."
        ),
        "err_invalid_phone": (
            "⚠️ Invalid phone number.\n"
            "Please enter 7 to 15 digits (optional leading <code>+</code>), e.g. <code>+998901234567</code>."
        ),
        "err_invalid_email": (
            "⚠️ Invalid email address.\n"
            "Please enter a valid email, e.g. <code>user@example.com</code>."
        ),
        "err_invalid_ssid": "⚠️ Wi-Fi name (SSID) must be between 1 and 32 characters.",
        "err_invalid_wifi_pass_wpa": "⚠️ WPA/WPA2 passwords must be between 8 and 63 characters.",
        "err_invalid_wifi_pass_wep": "⚠️ WEP passwords must be at least 5 characters (5, 10, 13, or 26 characters).",
        "err_invalid_hex": (
            "⚠️ Invalid HEX color code.\n"
            "Please send a valid color like <code>#1E3A8A</code> or <code>#FF5733</code>."
        ),
        "err_low_contrast": (
            "⚠️ The foreground and background colors are too similar! "
            "QR scanners won't be able to read it. Please pick a color with higher contrast."
        ),
        "err_expect_text": "⚠️ Please send a text message for this step.",

        # QR result
        "qr_generated_caption": (
            "✅ <b>QR Code Ready!</b>\n\n"
            "📌 <b>Type:</b> {qr_type}\n"
            "📄 <b>Content:</b> <code>{content}</code>\n"
            "🎨 <b>Colors:</b> <code>{fill}</code> / <code>{back}</code>\n\n"
            "💡 <i>Tap \"Download PNG\" below to receive the uncompressed high-quality file.</i>"
        ),
        "btn_download_png": "⬇️ Download PNG",
        "btn_generate_another": "➕ Generate Another",
        "download_caption": "🖼️ <b>High-Quality PNG</b> ({qr_type})\n📄 <code>{content}</code>",
        "err_record_not_found": "⚠️ This QR record is no longer available.",
        "downloading_toast": "Preparing your high-quality PNG...",

        # Scan QR
        "scan_prompt": (
            "📷 <b>Scan QR Code</b>\n\n"
            "Send me a <b>photo</b> or an <b>image file</b> (PNG, JPG, WEBP) containing a QR code, "
            "and I will extract its content for you."
        ),
        "scan_processing": "🔍 Scanning image for QR code...",
        "scan_success": (
            "✅ <b>QR Code Decoded!</b>\n\n"
            "📄 <b>Extracted Content:</b>\n"
            "<code>{content}</code>"
        ),
        "scan_success_multi": (
            "✅ <b>{count} QR Codes Decoded!</b>\n\n"
            "{items}"
        ),
        "scan_not_found": (
            "❌ <b>No QR code detected.</b>\n\n"
            "Tips for better scanning:\n"
            "• Make sure the QR code is sharp and well-lit\n"
            "• Avoid glare, blur, or heavy cropping\n"
            "• Send the original image without extra borders cut off\n\n"
            "Try sending another image, or return to the menu."
        ),
        "scan_invalid_file": "⚠️ Please send a photo or an image file (PNG, JPG, WEBP).",
        "scan_file_too_large": "⚠️ Image is too large. Please send an image smaller than 10 MB.",
        "btn_scan_another": "📷 Scan Another",

        # History
        "history_empty": (
            "📜 <b>Your QR History</b>\n\n"
            "You don't have any saved QR codes yet.\n"
            "Generate or scan a QR code and it will appear here!"
        ),
        "history_title": (
            "📜 <b>Your QR History</b> (Page {page}/{total_pages})\n\n"
            "Total records: <b>{total}</b>\n"
            "👇 <i>Tap any item below to view details or download its PNG:</i>"
        ),
        "history_detail": (
            "📌 <b>QR Record #{record_id}</b>\n\n"
            "🏷️ <b>Type:</b> {qr_type}\n"
            "🕒 <b>Date:</b> {created_at}\n"
            "🎨 <b>Colors:</b> <code>{fill}</code> / <code>{back}</code>\n"
            "📄 <b>Content:</b>\n<code>{content}</code>"
        ),
        "btn_prev_page": "◀️ Prev",
        "btn_next_page": "Next ▶️",
        "btn_clear_history": "🗑️ Clear History",
        "btn_confirm_clear": "✅ Yes, Clear All",
        "history_clear_confirm": (
            "⚠️ <b>Clear History?</b>\n\n"
            "Are you sure you want to delete all <b>{total}</b> saved QR records? "
            "This action cannot be undone."
        ),
        "history_cleared": "🗑️ Your QR history has been cleared.",
        "btn_delete_item": "🗑️ Delete",
        "history_item_deleted": "🗑️ Record deleted.",

        # Settings
        "settings_title": (
            "⚙️ <b>Settings</b>\n\n"
            "🌐 <b>Language:</b> {lang_name}\n"
            "🎨 <b>QR Foreground:</b> <code>{fill}</code>\n"
            "🖼️ <b>QR Background:</b> <code>{back}</code>\n\n"
            "Choose what you'd like to customize:"
        ),
        "btn_language": "🌐 Language / Til",
        "btn_color_presets": "🎨 Color Themes",
        "btn_custom_fg": "🖌️ Custom Foreground (HEX)",
        "btn_custom_bg": "🖼️ Custom Background (HEX)",
        "btn_reset_colors": "🔄 Reset Colors",
        "language_title": "🌐 <b>Choose Language / Tilni tanlang</b>",
        "lang_en": "🇬🇧 English",
        "lang_uz": "🇺🇿 O'zbekcha",
        "language_updated": "✅ Language switched to <b>English</b>!",
        "presets_title": (
            "🎨 <b>QR Color Themes</b>\n\n"
            "Current: <code>{fill}</code> on <code>{back}</code>\n"
            "Pick a preset theme below:"
        ),
        "preset_classic": "⚫ Classic (Black & White)",
        "preset_ocean": "🔵 Ocean Blue",
        "preset_forest": "🟢 Forest Green",
        "preset_royal": "🟣 Royal Purple",
        "preset_crimson": "🔴 Crimson Red",
        "preset_sunset": "🟠 Sunset Orange",
        "preset_dark": "🌙 Dark Mode (White on Black)",
        "colors_updated": "✅ Colors updated to <code>{fill}</code> on <code>{back}</code>!",
        "colors_reset": "🔄 Colors reset to Classic Black & White (<code>#000000</code> / <code>#FFFFFF</code>).",
        "prompt_custom_fg": (
            "🖌️ <b>Custom Foreground Color</b>\n\n"
            "Send a HEX color code for the QR code pattern.\n"
            "<i>Examples:</i> <code>#1E3A8A</code>, <code>#059669</code>, <code>#DC2626</code>"
        ),
        "prompt_custom_bg": (
            "🖼️ <b>Custom Background Color</b>\n\n"
            "Send a HEX color code for the QR code background.\n"
            "<i>Examples:</i> <code>#FFFFFF</code>, <code>#FEF3C7</code>, <code>#F0FDF4</code>"
        ),

        # Help
        "help_text": (
            "❓ <b>QR Master — Help & Guide</b>\n\n"
            "✨ <b>Generate QR</b>\n"
            "Create high-resolution PNG QR codes for:\n"
            "• <b>Text</b> — any note, message, or code\n"
            "• <b>Website URL</b> — instant browser links\n"
            "• <b>Wi-Fi</b> — guests connect with one scan\n"
            "• <b>Phone</b> — one-tap calling\n"
            "• <b>Email</b> — one-tap email compose\n\n"
            "📷 <b>Scan QR</b>\n"
            "Upload any QR code photo or image file to extract its hidden text or link.\n\n"
            "🎨 <b>Custom Colors</b>\n"
            "Pick from 7 built-in color themes or enter any custom HEX color in <b>Settings</b>.\n\n"
            "📜 <b>History</b>\n"
            "All your generated and scanned QR codes are saved so you can view or re-download them anytime.\n\n"
            "⌨️ <b>Commands:</b>\n"
            "/start — Open main menu\n"
            "/help — Show this help guide\n"
            "/cancel — Cancel current action"
        ),

        # Misc
        "cancelled": "❌ Action cancelled. Back to the main menu.",
        "unexpected_error": "⚠️ Something went wrong. Please try again or use /start.",
        "unknown_input": "ℹ️ Use the menu buttons below or send /start to open the main menu.",
    },
    "uz": {
        # Main menu & welcome
        "welcome": (
            "👋 <b>QR Master botiga xush kelibsiz!</b>\n\n"
            "Yuqori sifatli QR kodlarni yaratish va skanerlash uchun qulay yordamchingiz.\n\n"
            "✨ <b>Bot imkoniyatlari:</b>\n"
            "• Matn, veb-sayt, Wi-Fi, telefon va email uchun QR kod yaratish\n"
            "• QR kod ranglarini sozlash va sifatli PNG faylni yuklab olish\n"
            "• Yuklangan QR kod rasmlaridan matnni ajratib olish (skanerlash)\n"
            "• QR kodlar tarixini saqlash va boshqarish\n\n"
            "👇 <i>Boshlash uchun quyidagi tugmalardan birini tanlang:</i>"
        ),
        "main_menu_title": "🏠 <b>QR Master — Asosiy menyu</b>\n\nKerakli bo'limni tanlang:",
        "btn_generate": "✨ QR yaratish",
        "btn_scan": "📷 QR skanerlash",
        "btn_history": "📜 Tarix",
        "btn_settings": "⚙️ Sozlamalar",
        "btn_help": "❓ Yordam",
        "btn_back": "⬅️ Orqaga",
        "btn_main_menu": "🏠 Asosiy menyu",
        "btn_cancel": "❌ Bekor qilish",

        # Generate QR menu
        "gen_menu_title": (
            "✨ <b>QR kod yaratish</b>\n\n"
            "Qaysi turdagi QR kod yaratmoqchisiz?\n"
            "🎨 <i>Joriy ranglar:</i> <code>{fill}</code> / <code>{back}</code>"
        ),
        "btn_type_text": "📝 Matn",
        "btn_type_url": "🌐 Veb-sayt (URL)",
        "btn_type_wifi": "📶 Wi-Fi",
        "btn_type_phone": "📞 Telefon raqam",
        "btn_type_email": "📧 Email manzil",
        "btn_customize_colors": "🎨 Ranglarni sozlash",

        # Type labels
        "type_text": "📝 Matn",
        "type_url": "🌐 Veb-sayt",
        "type_wifi": "📶 Wi-Fi",
        "type_phone": "📞 Telefon",
        "type_email": "📧 Email",
        "type_scanned": "📷 Skanerlangan QR",

        # Prompts for QR generation
        "prompt_text": (
            "📝 <b>Matnli QR kod</b>\n\n"
            "QR kodga aylantirmoqchi bo'lgan matnni yuboring.\n"
            "<i>(Maksimal 2000 ta belgi)</i>"
        ),
        "prompt_url": (
            "🌐 <b>Veb-sayt QR kodi</b>\n\n"
            "Veb-sayt havolasini yuboring.\n"
            "<i>Misol:</i> <code>https://example.com</code> yoki <code>telegram.org</code>"
        ),
        "prompt_wifi_ssid": (
            "📶 <b>Wi-Fi QR kodi (1/3-qadam)</b>\n\n"
            "Wi-Fi tarmog'i nomini (<b>SSID</b>) kiriting:"
        ),
        "prompt_wifi_security": (
            "📶 <b>Wi-Fi QR kodi (2/3-qadam)</b>\n\n"
            "Tarmoq: <b>{ssid}</b>\n"
            "Wi-Fi xavfsizlik turini tanlang:"
        ),
        "prompt_wifi_password": (
            "📶 <b>Wi-Fi QR kodi (3/3-qadam)</b>\n\n"
            "Tarmoq: <b>{ssid}</b> ({security})\n"
            "Wi-Fi parolini kiriting:"
        ),
        "btn_wifi_wpa": "🔒 WPA / WPA2 / WPA3",
        "btn_wifi_wep": "🔑 WEP",
        "btn_wifi_nopass": "🔓 Ochiq (Parolsiz)",
        "prompt_phone": (
            "📞 <b>Telefon raqam QR kodi</b>\n\n"
            "Telefon raqamini yuboring (xalqaro format tavsiya etiladi).\n"
            "<i>Misol:</i> <code>+998901234567</code>"
        ),
        "prompt_email": (
            "📧 <b>Email manzil QR kodi</b>\n\n"
            "Email manzilini yuboring.\n"
            "<i>Misol:</i> <code>salom@example.com</code>"
        ),

        # Validation errors
        "err_text_empty": "⚠️ Iltimos, bo'sh bo'lmagan matn yuboring.",
        "err_text_too_long": "⚠️ Matn juda uzun! Maksimal ruxsat etilgan uzunlik: {max_len} belgi.",
        "err_invalid_url": (
            "⚠️ Noto'g'ri veb-sayt havolasi.\n"
            "Qaytadan urinib ko'ring, masalan: <code>https://example.com</code>."
        ),
        "err_invalid_phone": (
            "⚠️ Noto'g'ri telefon raqami.\n"
            "7 dan 15 tagacha raqam kiriting (boshida <code>+</code> bo'lishi mumkin), masalan: <code>+998901234567</code>."
        ),
        "err_invalid_email": (
            "⚠️ Noto'g'ri email manzili.\n"
            "To'g'ri email kiriting, masalan: <code>user@example.com</code>."
        ),
        "err_invalid_ssid": "⚠️ Wi-Fi nomi (SSID) 1 dan 32 tagacha belgidan iborat bo'lishi kerak.",
        "err_invalid_wifi_pass_wpa": "⚠️ WPA/WPA2 paroli 8 dan 63 tagacha belgidan iborat bo'lishi kerak.",
        "err_invalid_wifi_pass_wep": "⚠️ WEP paroli kamida 5 ta belgidan (5, 10, 13 yoki 26) iborat bo'lishi kerak.",
        "err_invalid_hex": (
            "⚠️ Noto'g'ri HEX rang kodi.\n"
            "Masalan, <code>#1E3A8A</code> yoki <code>#FF5733</code> ko'rinishida yuboring."
        ),
        "err_low_contrast": (
            "⚠️ Old va orqa fon ranglari juda o'xshash! "
            "QR skaner uni o'qiy olmaydi. Iltimos, farqi katta bo'lgan rang tanlang."
        ),
        "err_expect_text": "⚠️ Iltimos, bu bosqichda matnli xabar yuboring.",

        # QR result
        "qr_generated_caption": (
            "✅ <b>QR kod tayyor!</b>\n\n"
            "📌 <b>Turi:</b> {qr_type}\n"
            "📄 <b>Mazmuni:</b> <code>{content}</code>\n"
            "🎨 <b>Ranglar:</b> <code>{fill}</code> / <code>{back}</code>\n\n"
            "💡 <i>Siqilmagan yuqori sifatli faylni olish uchun \"PNG yuklab olish\" tugmasini bosing.</i>"
        ),
        "btn_download_png": "⬇️ PNG yuklab olish",
        "btn_generate_another": "➕ Yana yaratish",
        "download_caption": "🖼️ <b>Yuqori sifatli PNG</b> ({qr_type})\n📄 <code>{content}</code>",
        "err_record_not_found": "⚠️ Ushbu QR yozuvi topilmadi.",
        "downloading_toast": "Yuqori sifatli PNG tayyorlanmoqda...",

        # Scan QR
        "scan_prompt": (
            "📷 <b>QR kodni skanerlash</b>\n\n"
            "QR kod tushirilgan <b>rasm</b> yoki <b>fayl</b> (PNG, JPG, WEBP) yuboring — "
            "men undagi matnni chiqarib beraman."
        ),
        "scan_processing": "🔍 Rasmdan QR kod qidirilmoqda...",
        "scan_success": (
            "✅ <b>QR kod o'qildi!</b>\n\n"
            "📄 <b>Ajratib olingan matn:</b>\n"
            "<code>{content}</code>"
        ),
        "scan_success_multi": (
            "✅ <b>{count} ta QR kod o'qildi!</b>\n\n"
            "{items}"
        ),
        "scan_not_found": (
            "❌ <b>QR kod topilmadi.</b>\n\n"
            "Yaxshiroq skanerlash uchun maslahatlar:\n"
            "• QR kod aniq va yaxshi yoritilgan bo'lsin\n"
            "• Xiralik, yaltirash yoki chetlari kesilgan bo'lmasin\n"
            "• Asl rasmni yuboring\n\n"
            "Boshqa rasm yuboring yoki menyuga qayting."
        ),
        "scan_invalid_file": "⚠️ Iltimos, rasm (foto) yoki rasm fayli (PNG, JPG, WEBP) yuboring.",
        "scan_file_too_large": "⚠️ Rasm hajmi juda katta. 10 MB dan kichik rasm yuboring.",
        "btn_scan_another": "📷 Yana skanerlash",

        # History
        "history_empty": (
            "📜 <b>QR kodlar tarixi</b>\n\n"
            "Hozircha saqlangan QR kodlaringiz yo'q.\n"
            "QR kod yarating yoki skanerlang — u shu yerda saqlanadi!"
        ),
        "history_title": (
            "📜 <b>QR kodlar tarixi</b> ({page}/{total_pages}-sahifa)\n\n"
            "Jami yozuvlar: <b>{total}</b>\n"
            "👇 <i>Batafsil ko'rish yoki PNG yuklab olish uchun birini tanlang:</i>"
        ),
        "history_detail": (
            "📌 <b>QR yozuvi #{record_id}</b>\n\n"
            "🏷️ <b>Turi:</b> {qr_type}\n"
            "🕒 <b>Sana:</b> {created_at}\n"
            "🎨 <b>Ranglar:</b> <code>{fill}</code> / <code>{back}</code>\n"
            "📄 <b>Mazmuni:</b>\n<code>{content}</code>"
        ),
        "btn_prev_page": "◀️ Oldingi",
        "btn_next_page": "Keyingi ▶️",
        "btn_clear_history": "🗑️ Tarixni tozalash",
        "btn_confirm_clear": "✅ Ha, hammasini o'chirish",
        "history_clear_confirm": (
            "⚠️ <b>Tarixni tozalaysizmi?</b>\n\n"
            "Barcha <b>{total}</b> ta saqlangan QR yozuvini o'chirishga ishonchingiz komilmi? "
            "Bu amalni ortga qaytarib bo'lmaydi."
        ),
        "history_cleared": "🗑️ QR tarixingiz tozalandi.",
        "btn_delete_item": "🗑️ O'chirish",
        "history_item_deleted": "🗑️ Yozuv o'chirildi.",

        # Settings
        "settings_title": (
            "⚙️ <b>Sozlamalar</b>\n\n"
            "🌐 <b>Til:</b> {lang_name}\n"
            "🎨 <b>QR rangi:</b> <code>{fill}</code>\n"
            "🖼️ <b>Fon rangi:</b> <code>{back}</code>\n\n"
            "Nimani o'zgartirmoqchisiz?"
        ),
        "btn_language": "🌐 Til / Language",
        "btn_color_presets": "🎨 Rang mavzulari",
        "btn_custom_fg": "🖌️ QR rangi (HEX)",
        "btn_custom_bg": "🖼️ Fon rangi (HEX)",
        "btn_reset_colors": "🔄 Ranglarni tiklash",
        "language_title": "🌐 <b>Tilni tanlang / Choose Language</b>",
        "lang_en": "🇬🇧 English",
        "lang_uz": "🇺🇿 O'zbekcha",
        "language_updated": "✅ Til <b>O'zbekcha</b>ga o'zgartirildi!",
        "presets_title": (
            "🎨 <b>QR rang mavzulari</b>\n\n"
            "Joriy: <code>{fill}</code> / <code>{back}</code>\n"
            "Tayyor rang mavzusini tanlang:"
        ),
        "preset_classic": "⚫ Klassik (Qora va Oq)",
        "preset_ocean": "🔵 Okean ko'ki",
        "preset_forest": "🟢 O'rmon yashili",
        "preset_royal": "🟣 Binafsha",
        "preset_crimson": "🔴 Qirmizi qizil",
        "preset_sunset": "🟠 Quyosh to'q sariq",
        "preset_dark": "🌙 Tungi rejim (Qora fonda oq)",
        "colors_updated": "✅ Ranglar yangilandi: <code>{fill}</code> / <code>{back}</code>!",
        "colors_reset": "🔄 Ranglar standart holatga qaytarildi (<code>#000000</code> / <code>#FFFFFF</code>).",
        "prompt_custom_fg": (
            "🖌️ <b>QR kod rangi (HEX)</b>\n\n"
            "QR kod naqshi uchun HEX rang kodini yuboring.\n"
            "<i>Misollar:</i> <code>#1E3A8A</code>, <code>#059669</code>, <code>#DC2626</code>"
        ),
        "prompt_custom_bg": (
            "🖼️ <b>Fon rangi (HEX)</b>\n\n"
            "QR kod orqa foni uchun HEX rang kodini yuboring.\n"
            "<i>Misollar:</i> <code>#FFFFFF</code>, <code>#FEF3C7</code>, <code>#F0FDF4</code>"
        ),

        # Help
        "help_text": (
            "❓ <b>QR Master — Yordam va qo'llanma</b>\n\n"
            "✨ <b>QR yaratish</b>\n"
            "Quyidagilar uchun yuqori sifatli PNG QR kod yarating:\n"
            "• <b>Matn</b> — istalgan yozuv yoki xabar\n"
            "• <b>Veb-sayt (URL)</b> — saytlarga tezkor o'tish\n"
            "• <b>Wi-Fi</b> — bitta skanerlash bilan ulanish\n"
            "• <b>Telefon</b> — tezkor qo'ng'iroq qilish\n"
            "• <b>Email</b> — tezkor xat yozish\n\n"
            "📷 <b>QR skanerlash</b>\n"
            "Istalgan QR kod rasmini yuboring — bot undagi matn yoki havolani chiqarib beradi.\n\n"
            "🎨 <b>Ranglarni sozlash</b>\n"
            "<b>Sozlamalar</b> bo'limida 7 ta tayyor rang mavzusidan birini tanlang yoki o'zingizning HEX rangingizni kiriting.\n\n"
            "📜 <b>Tarix</b>\n"
            "Yaratilgan va skanerlangan barcha QR kodlaringiz saqlanadi — ularni istalgan vaqtda ko'rishingiz yoki qayta yuklab olishingiz mumkin.\n\n"
            "⌨️ <b>Buyruqlar:</b>\n"
            "/start — Asosiy menyuni ochish\n"
            "/help — Yordam qo'llanmasi\n"
            "/cancel — Joriy amalni bekor qilish"
        ),

        # Misc
        "cancelled": "❌ Amal bekor qilindi. Asosiy menyuga qaytdingiz.",
        "unexpected_error": "⚠️ Kutilmagan xatolik yuz berdi. Qaytadan urinib ko'ring yoki /start bosing.",
        "unknown_input": "ℹ️ Quyidagi tugmalardan foydalaning yoki /start buyrug'ini yuboring.",
    },
}


def t(lang: str, key: str, **kwargs: object) -> str:
    """Return a localized string for the given language and key."""
    normalized_lang = lang if lang in TRANSLATIONS else "en"
    template = TRANSLATIONS[normalized_lang].get(key) or TRANSLATIONS["en"].get(key, key)
    if kwargs:
        return template.format(**kwargs)
    return template


def safe_html(text: str, max_len: int | None = None) -> str:
    """Escape HTML special characters and optionally truncate text."""
    if max_len is not None and len(text) > max_len:
        text = text[: max_len - 1] + "…"
    return escape(text)


def type_label(lang: str, qr_type: str) -> str:
    """Return a localized human-readable label for a QR record type."""
    return t(lang, f"type_{qr_type}")
