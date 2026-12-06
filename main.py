"""Entry point for the QR Master Telegram Bot."""

import asyncio
import logging
import os
import socket
import sys
from urllib.request import getproxies

from aiohttp import web
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand, ErrorEvent

from config import load_config
from database.db import Database
from handlers import register_routers
from services.i18n import t

logger = logging.getLogger(__name__)


async def set_bot_commands(bot: Bot) -> None:
    """Register bot slash commands in Telegram's command menu."""
    commands = [
        BotCommand(command="start", description="Open QR Master main menu"),
        BotCommand(command="help", description="How to use QR Master"),
        BotCommand(command="cancel", description="Cancel current action"),
    ]
    await bot.set_my_commands(commands)


async def on_error(event: ErrorEvent, db: Database) -> bool:
    """Global error handler to log unexpected exceptions and notify the user gracefully."""
    logger.exception("Unhandled exception while processing update: %s", event.exception)

    update = event.update
    user_id: int | None = None
    if update.message and update.message.from_user:
        user_id = update.message.from_user.id
    elif update.callback_query and update.callback_query.from_user:
        user_id = update.callback_query.from_user.id

    lang = "en"
    if user_id is not None:
        try:
            user = await db.get_user(user_id)
            lang = user.language
        except Exception:
            pass

    try:
        if update.message:
            await update.message.answer(t(lang, "unexpected_error"))
        elif update.callback_query:
            await update.callback_query.answer(
                t(lang, "unexpected_error"), show_alert=True
            )
    except Exception:
        logger.exception("Failed to send error notification to user")

    return True


async def start_health_server(port: int) -> web.AppRunner:
    """Start a minimal HTTP health endpoint when hosted on cloud platforms (Render/Koyeb)."""
    app = web.Application()

    async def health(_request: web.Request) -> web.Response:
        return web.Response(text="QR Master Bot is running!")

    app.router.add_get("/", health)
    app.router.add_get("/health", health)

    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()
    logger.info("Health check server listening on port %s", port)
    return runner


async def main() -> None:
    """Initialize configuration, database, bot, dispatcher, and start polling."""
    config = load_config()

    logging.basicConfig(
        level=getattr(logging, config.log_level, logging.INFO),
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        stream=sys.stdout,
    )

    db = Database(config.db_path)
    await db.init()
    logger.info("SQLite database initialized at %s", config.db_path)

    # Use PROXY_URL from .env, or auto-detect Windows/OS system proxy if enabled
    proxy_url = config.proxy_url
    if not proxy_url:
        sys_proxies = getproxies()
        proxy_url = sys_proxies.get("https") or sys_proxies.get("http")
    if proxy_url:
        logger.info("Using proxy: %s", proxy_url)

    # Force IPv4 to prevent Windows IPv6 semaphore timeouts when connecting to Telegram
    session = AiohttpSession(proxy=proxy_url, timeout=60)
    session._connector_init["family"] = socket.AF_INET

    bot = Bot(
        token=config.bot_token,
        session=session,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )

    dp = Dispatcher(storage=MemoryStorage())
    # Inject shared dependencies into all handlers
    dp["db"] = db
    dp["config"] = config

    dp.errors.register(on_error)
    for router in register_routers():
        dp.include_router(router)

    health_runner: web.AppRunner | None = None
    port_env = os.getenv("PORT", "").strip()
    if port_env.isdigit():
        health_runner = await start_health_server(int(port_env))

    try:
        await set_bot_commands(bot)
        await bot.delete_webhook(drop_pending_updates=True)
        logger.info("QR Master bot is running...")
        await dp.start_polling(bot)
    finally:
        await bot.session.close()
        if health_runner is not None:
            await health_runner.cleanup()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logging.info("QR Master bot stopped.")
