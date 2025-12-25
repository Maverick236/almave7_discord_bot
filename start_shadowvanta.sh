#!/bin/bash
# Start ShadowVanta bot

cd "$(dirname "$0")"

if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Run ./start_bot.sh first to create it."
    exit 1
fi

source venv/bin/activate
echo "✅ Virtual environment activated"

if [ ! -f ".env.shadowvanta" ]; then
    echo "❌ .env.shadowvanta not found! Copy .env.shadowvanta.example and add your token."
    exit 1
fi

echo "🌑 Starting ShadowVanta bot..."
python3 shadowvanta_bot.py
