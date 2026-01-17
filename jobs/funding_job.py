import asyncio
from telegram import Bot

import config
from services import send_funding_rates


async def send_funding_update(bot: Bot) -> None:
    """
    Scheduled job to send funding rate updates for top 15 gainers.
    
    Args:
        bot: Telegram Bot instance
    """
    print(f"Running funding rate update job (top 15 gainers)...")
    
    success = await send_funding_rates(
        bot=bot,
        chat_id=config.CHAT_ID,
        top_n=15
    )
    
    if success:
        print("Funding rate update sent successfully")
    else:
        print("Failed to send funding rate update")


def run_funding_job(bot: Bot) -> None:
    """
    Wrapper to run async funding job from sync scheduler.
    
    Args:
        bot: Telegram Bot instance
    """
    asyncio.get_event_loop().run_until_complete(send_funding_update(bot))
