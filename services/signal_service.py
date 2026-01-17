from datetime import datetime
from typing import List

from telegram import Bot

from models import TradingSignal, SignalType
from services.bybit_service import bybit_service, GainerWithFunding


def format_signal(signal: TradingSignal) -> str:
    """
    Format a trading signal for Telegram.
    
    Args:
        signal: TradingSignal object
        
    Returns:
        Formatted message string
    """
    # Direction emoji
    if signal.signal_type == SignalType.LONG:
        direction_emoji = "🟢"
        direction_text = "LONG"
    else:
        direction_emoji = "🔴"
        direction_text = "SHORT"
    
    # Build message
    lines = [
        "🚀 <b>TRADING SIGNAL</b>",
        "",
        f"📊 <b>Pair:</b> {signal.symbol}",
        f"📈 <b>Direction:</b> {direction_text} {direction_emoji}",
        "",
        f"💰 <b>Entry:</b> ${signal.entry_price:,.2f}",
        "",
    ]
    
    # Take profit levels
    if signal.take_profit:
        lines.append("🎯 <b>Take Profit:</b>")
        for i, tp in enumerate(signal.take_profit, 1):
            lines.append(f"   • TP{i}: ${tp:,.2f}")
        lines.append("")
    
    # Stop loss
    lines.append(f"🛑 <b>Stop Loss:</b> ${signal.stop_loss:,.2f}")
    
    # Leverage
    if signal.leverage:
        lines.append(f"⚡ <b>Leverage:</b> {signal.leverage}x")
    
    # Notes
    if signal.notes:
        lines.append("")
        lines.append(f"📝 <b>Notes:</b> {signal.notes}")
    
    # Timestamp
    lines.append("")
    lines.append(f"⏰ {signal.timestamp.strftime('%Y-%m-%d %H:%M')}")
    
    return "\n".join(lines)


def format_top_gainers_funding(gainers: List[GainerWithFunding]) -> str:
    """
    Format top gainers with funding rates for Telegram.
    
    Args:
        gainers: List of GainerWithFunding objects
        
    Returns:
        Formatted message string
    """
    def format_time_until(target_time: datetime) -> str:
        """Format time until next funding for a specific pair."""
        now = datetime.now()
        if target_time <= now:
            return "Now"
        delta = target_time - now
        total_seconds = int(delta.total_seconds())
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        if hours > 0:
            return f"{hours}h {minutes}m"
        return f"{minutes}m"
    
    lines = [
        "💰 <b>TOP 15 GAINERS - FUNDING RATES</b>",
        "",
    ]
    
    for g in gainers:
        # Funding rate emoji
        if g.funding_rate > 0:
            fund_emoji = "🟢"
            fund_sign = "+"
        elif g.funding_rate < 0:
            fund_emoji = "🔴"
            fund_sign = ""
        else:
            fund_emoji = "⚪"
            fund_sign = ""
        
        # Format next funding time for this pair
        next_fund_str = format_time_until(g.next_funding_time)
        
        lines.append(
            f"<b>{g.rank}.</b> {g.symbol}\n"
            f"   📈 +{g.change_24h:.2f}% | 💰 {fund_sign}{g.funding_rate:.4f}% {fund_emoji} | ⏰ {next_fund_str}\n"
        )
    
    lines.append(f"🕐 <b>Updated:</b> {datetime.now().strftime('%H:%M')} UTC")
    
    return "\n".join(lines)


async def send_message(bot: Bot, chat_id: str, message: str) -> bool:
    """
    Send a message to Telegram.
    
    Args:
        bot: Telegram Bot instance
        chat_id: Target chat/channel ID
        message: Message to send (HTML formatted)
        
    Returns:
        True if successful, False otherwise
    """
    try:
        await bot.send_message(
            chat_id=chat_id,
            text=message,
            parse_mode="HTML"
        )
        return True
    except Exception as e:
        print(f"Error sending message: {e}")
        return False


async def send_signal(bot: Bot, chat_id: str, signal: TradingSignal) -> bool:
    """
    Format and send a trading signal.
    
    Args:
        bot: Telegram Bot instance
        chat_id: Target chat/channel ID
        signal: TradingSignal object
        
    Returns:
        True if successful, False otherwise
    """
    message = format_signal(signal)
    return await send_message(bot, chat_id, message)


async def send_funding_rates(bot: Bot, chat_id: str, top_n: int = 15) -> bool:
    """
    Fetch and send funding rates for top gainers.
    
    Args:
        bot: Telegram Bot instance
        chat_id: Target chat/channel ID
        top_n: Number of top gainers to show
        
    Returns:
        True if successful, False otherwise
    """
    gainers = bybit_service.get_top_gainers_with_funding(top_n)
    if not gainers:
        return False
    
    message = format_top_gainers_funding(gainers)
    return await send_message(bot, chat_id, message)
