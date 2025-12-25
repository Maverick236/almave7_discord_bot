#!/bin/bash
# Start ALL character bots at once

cd "$(dirname "$0")"

echo "🚀 Starting all character bots..."
echo ""

# Start Almave7 (main bot)
if [ -f ".env" ]; then
    echo "Starting Almave7..."
    ./start_bot.sh &
    sleep 2
else
    echo "⚠️  Skipping Almave7 - no .env file"
fi

# Start Brave
if [ -f ".env.brave" ]; then
    echo "Starting Brave..."
    ./start_brave.sh &
    sleep 2
else
    echo "⚠️  Skipping Brave - no .env.brave file"
fi

# Start Cipher
if [ -f ".env.cipher" ]; then
    echo "Starting Cipher..."
    ./start_cipher.sh &
    sleep 2
else
    echo "⚠️  Skipping Cipher - no .env.cipher file"
fi

# Start ShadowVanta
if [ -f ".env.shadowvanta" ]; then
    echo "Starting ShadowVanta..."
    ./start_shadowvanta.sh &
    sleep 2
else
    echo "⚠️  Skipping ShadowVanta - no .env.shadowvanta file"
fi

echo ""
echo "✅ All available bots started!"
echo "📝 Check logs or Discord to verify they're online"
echo "⏹️  To stop all bots: pkill -f 'python.*bot.py'"
