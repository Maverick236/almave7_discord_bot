#!/bin/bash
# Start Cipher bot

cd "$(dirname "$0")"

if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Run ./start_bot.sh first to create it."
    exit 1
fi

source venv/bin/activate
echo "✅ Virtual environment activated"

if [ ! -f ".env.cipher" ]; then
    echo "❌ .env.cipher not found! Copy .env.cipher.example and add your token."
    exit 1
fi

echo "🔐 Starting Cipher bot..."
python3 cipher_bot.py
