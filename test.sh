#!/bin/bash
# Quick test script - tests features without starting full bot

cd ~/almave7_discord_bot

if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found! Run ./start_bot.sh first"
    exit 1
fi

source venv/bin/activate
echo "🧪 Running tests..."
python3 test_manus_features.py
