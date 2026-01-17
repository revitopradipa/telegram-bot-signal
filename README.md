# Telegram Trading Signal Bot

A personal Telegram bot for sending trading signals and automatic Bybit funding rate updates for top gainers.

## Features

- 🚀 **Trading Signals** - Send beautifully formatted trading signals
- 💰 **Top Gainers Funding Rates** - Auto updates every 15 minutes showing top 15 gainers with their funding rates
- ⚡ **Quick Signals** - One-liner command for fast signal creation
- 🔄 **Interactive Mode** - Step-by-step signal creation

## Setup

### 1. Create a Telegram Bot

1. Open Telegram and search for [@BotFather](https://t.me/botfather)
2. Send `/newbot` and follow the instructions
3. Copy the bot token

### 2. Get Your Chat ID

**For personal chat:**
1. Send a message to your bot
2. Visit: `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates`
3. Find `"chat":{"id":123456789}` - that's your chat ID

**For a channel:**
1. Add your bot to the channel as admin (with post messages permission)
2. Forward a channel message to [@userinfobot](https://t.me/userinfobot)
3. Channel IDs start with `-100`

### 3. Configure Environment

```bash
cp .env.example .env
nano .env
```

Set:
- `BOT_TOKEN` - Your bot token from BotFather
- `CHAT_ID` - Your chat or channel ID

### 4. Install & Run

```bash
# Install
uv sync

# Run
uv run python main.py
```

## Commands

| Command | Description |
|---------|-------------|
| `/help` | Show all available commands |
| `/signal` | Interactive signal creation (step-by-step) |
| `/quick` | Quick signal: `/quick BTCUSDT LONG 42500 41800 43000` |
| `/funding` | Get top 15 gainers with funding rates |
| `/cancel` | Cancel current operation |

## Auto Updates

📊 **Top 15 gainers funding rates** are sent every 15 minutes automatically.

## Signal Output Example

```
🚀 TRADING SIGNAL

📊 Pair: BTCUSDT
📈 Direction: LONG 🟢

💰 Entry: $42,500.00

🎯 Take Profit:
   • TP1: $43,000.00
   • TP2: $44,000.00
   • TP3: $45,000.00

🛑 Stop Loss: $41,800.00
⚡ Leverage: 10x

⏰ 2026-01-17 08:44
```

## Funding Rate Output Example

```
💰 TOP 15 GAINERS - FUNDING RATES

1. XYZUSDT
   � +45.23% | � +0.0523% 🟢
2. ABCUSDT
   📈 +32.15% | 💰 -0.0120% �
...

⏰ Next Funding: 2h 45m
🕐 Updated: 08:45 UTC
```

## License

MIT
