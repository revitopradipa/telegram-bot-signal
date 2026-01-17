from telegram import Update
from telegram.ext import (
    ContextTypes,
    CommandHandler,
    ConversationHandler,
    MessageHandler,
    filters,
)

import config
from models import TradingSignal, SignalType
from services import send_signal, send_funding_rates

# Conversation states for /signal command
SYMBOL, DIRECTION, ENTRY, STOP_LOSS, TAKE_PROFIT, LEVERAGE, NOTES = range(7)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /help command."""
    help_text = """
🤖 <b>Trading Signal Bot - Commands</b>

<b>Signal Commands:</b>
/signal - Create a new trading signal (interactive)
/quick - Quick signal (one command)
  Usage: /quick BTCUSDT LONG 42500 41800 43000 44000 45000
  Format: /quick &lt;symbol&gt; &lt;LONG|SHORT&gt; &lt;entry&gt; &lt;sl&gt; &lt;tp1&gt; [tp2] [tp3]

<b>Funding Rate:</b>
/funding - Get top 15 gainers with funding rates

<b>Other:</b>
/help - Show this help message
/cancel - Cancel current operation

<b>Auto Updates:</b>
📊 Top 15 gainers funding rates every 15 minutes
"""
    await update.message.reply_text(help_text, parse_mode="HTML")


async def funding_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /funding command - get top 15 gainers with funding rates."""
    await update.message.reply_text("⏳ Fetching top 15 gainers funding rates...")
    
    success = await send_funding_rates(
        bot=context.bot,
        chat_id=config.CHAT_ID,
        top_n=config.TOP_GAINERS_COUNT
    )
    
    if not success:
        await update.message.reply_text("❌ Failed to fetch funding rates")


async def quick_signal_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Handle /quick command for fast signal creation.
    Usage: /quick BTCUSDT LONG 42500 41800 43000 44000 45000
    """
    args = context.args
    
    if len(args) < 5:
        await update.message.reply_text(
            "❌ Invalid format!\n\n"
            "Usage: /quick <symbol> <LONG|SHORT> <entry> <sl> <tp1> [tp2] [tp3]\n"
            "Example: /quick BTCUSDT LONG 42500 41800 43000 44000 45000"
        )
        return
    
    try:
        symbol = args[0].upper()
        signal_type = SignalType(args[1].upper())
        entry_price = float(args[2])
        stop_loss = float(args[3])
        take_profit = [float(tp) for tp in args[4:7]]  # Max 3 TPs
        
        signal = TradingSignal(
            symbol=symbol,
            signal_type=signal_type,
            entry_price=entry_price,
            stop_loss=stop_loss,
            take_profit=take_profit
        )
        
        success = await send_signal(
            bot=context.bot,
            chat_id=config.CHAT_ID,
            signal=signal
        )
        
        if success:
            await update.message.reply_text("✅ Signal sent successfully!")
        else:
            await update.message.reply_text("❌ Failed to send signal")
            
    except ValueError as e:
        await update.message.reply_text(f"❌ Invalid value: {e}")
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")


# ============ Interactive Signal Conversation ============

async def signal_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Start the interactive signal creation."""
    await update.message.reply_text(
        "🚀 <b>Create Trading Signal</b>\n\n"
        "Enter the <b>symbol</b> (e.g., BTCUSDT):",
        parse_mode="HTML"
    )
    return SYMBOL


async def signal_symbol(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Receive symbol and ask for direction."""
    context.user_data["symbol"] = update.message.text.upper().replace("/", "")
    await update.message.reply_text(
        "Enter <b>direction</b> (LONG or SHORT):",
        parse_mode="HTML"
    )
    return DIRECTION


async def signal_direction(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Receive direction and ask for entry price."""
    direction = update.message.text.upper()
    if direction not in ["LONG", "SHORT"]:
        await update.message.reply_text("Please enter LONG or SHORT:")
        return DIRECTION
    
    context.user_data["direction"] = direction
    await update.message.reply_text(
        "Enter <b>entry price</b>:",
        parse_mode="HTML"
    )
    return ENTRY


async def signal_entry(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Receive entry price and ask for stop loss."""
    try:
        context.user_data["entry"] = float(update.message.text.replace(",", ""))
    except ValueError:
        await update.message.reply_text("Please enter a valid number:")
        return ENTRY
    
    await update.message.reply_text(
        "Enter <b>stop loss</b> price:",
        parse_mode="HTML"
    )
    return STOP_LOSS


async def signal_stop_loss(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Receive stop loss and ask for take profit."""
    try:
        context.user_data["sl"] = float(update.message.text.replace(",", ""))
    except ValueError:
        await update.message.reply_text("Please enter a valid number:")
        return STOP_LOSS
    
    await update.message.reply_text(
        "Enter <b>take profit</b> levels (comma-separated, e.g., 43000,44000,45000):",
        parse_mode="HTML"
    )
    return TAKE_PROFIT


async def signal_take_profit(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Receive take profit and ask for leverage."""
    try:
        tp_text = update.message.text.replace(" ", "")
        context.user_data["tp"] = [float(tp) for tp in tp_text.split(",")]
    except ValueError:
        await update.message.reply_text("Please enter valid numbers separated by commas:")
        return TAKE_PROFIT
    
    await update.message.reply_text(
        "Enter <b>leverage</b> (or 'skip' to skip):",
        parse_mode="HTML"
    )
    return LEVERAGE


async def signal_leverage(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Receive leverage and ask for notes."""
    text = update.message.text.lower()
    if text != "skip":
        try:
            context.user_data["leverage"] = int(text.replace("x", ""))
        except ValueError:
            await update.message.reply_text("Please enter a valid number or 'skip':")
            return LEVERAGE
    
    await update.message.reply_text(
        "Enter <b>notes</b> (or 'skip' to skip):",
        parse_mode="HTML"
    )
    return NOTES


async def signal_notes(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Receive notes and send the signal."""
    text = update.message.text
    if text.lower() != "skip":
        context.user_data["notes"] = text
    
    # Create and send signal
    signal = TradingSignal(
        symbol=context.user_data["symbol"],
        signal_type=SignalType(context.user_data["direction"]),
        entry_price=context.user_data["entry"],
        stop_loss=context.user_data["sl"],
        take_profit=context.user_data.get("tp", []),
        leverage=context.user_data.get("leverage"),
        notes=context.user_data.get("notes")
    )
    
    success = await send_signal(
        bot=context.bot,
        chat_id=config.CHAT_ID,
        signal=signal
    )
    
    if success:
        await update.message.reply_text("✅ Signal sent successfully!")
    else:
        await update.message.reply_text("❌ Failed to send signal")
    
    # Clear user data
    context.user_data.clear()
    return ConversationHandler.END


async def signal_cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Cancel the signal creation."""
    context.user_data.clear()
    await update.message.reply_text("❌ Signal creation cancelled.")
    return ConversationHandler.END


def get_handlers() -> list:
    """Return all handlers for registration."""
    
    # Conversation handler for interactive signal creation
    signal_conv_handler = ConversationHandler(
        entry_points=[CommandHandler("signal", signal_start)],
        states={
            SYMBOL: [MessageHandler(filters.TEXT & ~filters.COMMAND, signal_symbol)],
            DIRECTION: [MessageHandler(filters.TEXT & ~filters.COMMAND, signal_direction)],
            ENTRY: [MessageHandler(filters.TEXT & ~filters.COMMAND, signal_entry)],
            STOP_LOSS: [MessageHandler(filters.TEXT & ~filters.COMMAND, signal_stop_loss)],
            TAKE_PROFIT: [MessageHandler(filters.TEXT & ~filters.COMMAND, signal_take_profit)],
            LEVERAGE: [MessageHandler(filters.TEXT & ~filters.COMMAND, signal_leverage)],
            NOTES: [MessageHandler(filters.TEXT & ~filters.COMMAND, signal_notes)],
        },
        fallbacks=[CommandHandler("cancel", signal_cancel)],
    )
    
    return [
        signal_conv_handler,
        CommandHandler("help", help_command),
        CommandHandler("start", help_command),
        CommandHandler("funding", funding_command),
        CommandHandler("quick", quick_signal_command),
    ]
