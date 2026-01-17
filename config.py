import os
from dotenv import load_dotenv

load_dotenv()

# Telegram Bot Configuration
BOT_TOKEN = os.getenv("BOT_TOKEN", "")
CHAT_ID = os.getenv("CHAT_ID", "")

# Funding rate update interval in minutes
FUNDING_UPDATE_INTERVAL = int(os.getenv("FUNDING_UPDATE_INTERVAL", "15"))

# Number of top gainers to track
TOP_GAINERS_COUNT = int(os.getenv("TOP_GAINERS_COUNT", "15"))
