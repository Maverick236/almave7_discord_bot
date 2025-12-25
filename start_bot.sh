#!/bin/bash
# Almave7 Discord Bot Startup Script
# Automatically activates venv and starts the bot

cd ~/almave7_discord_bot

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found!"
    echo "Creating venv..."
    python3 -m venv venv
    source venv/bin/activate
    echo "Installing dependencies..."
    pip install -r requirements.txt
else
    source venv/bin/activate
fi

echo "✅ Virtual environment activated"
echo "🤖 Starting Discord bot..."
echo ""

# Start the bot
python3 bot.py
