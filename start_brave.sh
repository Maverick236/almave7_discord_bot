#!/bin/bash
# Start Brave bot

cd "$(dirname "$0")"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Run ./start_bot.sh first to create it."
    exit 1
fi

# Activate virtual environment
source venv/bin/activate
echo "✅ Virtual environment activated"

# Check if .env.brave exists
if [ ! -f ".env.brave" ]; then
    echo "❌ .env.brave not found! Copy .env.brave.example and add your token."
    exit 1
fi

echo "⚔️  Starting Brave bot..."
python3 brave_bot.py
