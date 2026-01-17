import asyncio
import logging

from telegram.ext import Application
from apscheduler.schedulers.asyncio import AsyncIOScheduler

import config
from handlers import get_handlers
from jobs import send_funding_update

# Configure logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)


async def post_init(application: Application) -> None:
    """Post initialization hook to set up scheduler."""
    scheduler = AsyncIOScheduler()
    
    # Schedule funding rate update every 15 minutes
    scheduler.add_job(
        send_funding_update,
        "interval",
        minutes=config.FUNDING_UPDATE_INTERVAL,
        args=[application.bot],
        id="funding_update",
        name="Funding Rate Update",
    )
    
    scheduler.start()
    logger.info(f"Scheduler started - Funding updates every {config.FUNDING_UPDATE_INTERVAL} minutes")
    
    # Send initial funding update on startup
    logger.info("Sending initial funding rate update...")
    await send_funding_update(application.bot)


async def error_handler(update: object, context) -> None:
    """Handle errors."""
    logger.error(f"Exception while handling an update: {context.error}")


def main() -> None:
    """Start the bot."""
    # Validate configuration
    if not config.BOT_TOKEN:
        logger.error("BOT_TOKEN not set in environment!")
        return
    
    if not config.CHAT_ID:
        logger.error("CHAT_ID not set in environment!")
        return
    
    logger.info("Starting Trading Signal Bot...")
    logger.info(f"Target Chat ID: {config.CHAT_ID}")
    logger.info(f"Tracking: Top {config.TOP_GAINERS_COUNT} gainers by 24h change")
    
    # Build application
    application = (
        Application.builder()
        .token(config.BOT_TOKEN)
        .post_init(post_init)
        .build()
    )
    
    # Register handlers
    for handler in get_handlers():
        application.add_handler(handler)
    
    # Register error handler
    application.add_error_handler(error_handler)
    
    # Start polling
    logger.info("Bot is running. Press Ctrl+C to stop.")
    application.run_polling(allowed_updates=["message"])


if __name__ == "__main__":
    main()
