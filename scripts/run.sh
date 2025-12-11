#!/bin/bash
# Script to run the Telegram bot locally

set -e

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}Starting Telegram Case Submission Bot${NC}"

# Check if .env file exists
if [ ! -f .env ]; then
    echo -e "${RED}Error: .env file not found${NC}"
    echo -e "${YELLOW}Please copy .env.example to .env and fill in your credentials${NC}"
    exit 1
fi

# Load environment variables
export $(cat .env | grep -v '^#' | xargs)

# Validate required environment variables
if [ -z "$TELEGRAM_BOT_TOKEN" ]; then
    echo -e "${RED}Error: TELEGRAM_BOT_TOKEN not set${NC}"
    exit 1
fi

if [ -z "$GOOGLE_SHEETS_SPREADSHEET_ID" ]; then
    echo -e "${RED}Error: GOOGLE_SHEETS_SPREADSHEET_ID not set${NC}"
    exit 1
fi

if [ -z "$GOOGLE_SERVICE_ACCOUNT_JSON" ] && [ -z "$GOOGLE_SERVICE_ACCOUNT_FILE" ]; then
    echo -e "${RED}Error: Either GOOGLE_SERVICE_ACCOUNT_JSON or GOOGLE_SERVICE_ACCOUNT_FILE must be set${NC}"
    exit 1
fi

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Error: Python 3 is not installed${NC}"
    exit 1
fi

# Check if requirements are installed
if ! python3 -c "import telegram" &> /dev/null; then
    echo -e "${YELLOW}Installing requirements...${NC}"
    pip install -r requirements.txt
fi

echo -e "${GREEN}Configuration validated${NC}"
echo -e "${GREEN}Starting bot...${NC}"

# Run the bot
python3 bot.py
