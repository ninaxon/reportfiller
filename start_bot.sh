#!/bin/bash
# Quick start script for your Telegram bot

set -e

cd "$(dirname "$0")"

echo "=========================================="
echo "  Telegram Case Submission Bot Starter"
echo "=========================================="
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "❌ Error: .env file not found"
    echo "Please follow SETUP_INSTRUCTIONS.md first"
    exit 1
fi

# Check if credentials exist
if [ ! -f credentials/service-account.json ]; then
    echo "❌ Error: credentials/service-account.json not found"
    echo "Please follow SETUP_INSTRUCTIONS.md first"
    exit 1
fi

echo "✓ Configuration files found"
echo ""

# Test Google Sheets connection
echo "Testing Google Sheets connection..."
python3 -c "
import sys
sys.path.insert(0, '.')
from config import Config
from sheets_manager import SheetsManager

try:
    service_account_info = Config.get_service_account_info()
    sheets = SheetsManager(
        Config.GOOGLE_SHEETS_SPREADSHEET_ID,
        service_account_info,
        Config.LOCAL_TIMEZONE,
    )
    sheets.connect()
    print('✓ Connected to spreadsheet: ' + sheets.spreadsheet.title)
except Exception as e:
    print('❌ Connection failed: ' + str(e))
    print('')
    print('Please complete Step 1 in SETUP_INSTRUCTIONS.md:')
    print('Share your spreadsheet with: qc-bot-access@feisty-album-465905-r4.iam.gserviceaccount.com')
    sys.exit(1)
" || exit 1

echo ""
echo "✓ Connection test successful"
echo ""
echo "Starting bot..."
echo ""
echo "Bot is now running. Press Ctrl+C to stop."
echo "=========================================="
echo ""

# Run the bot
python3 bot.py
