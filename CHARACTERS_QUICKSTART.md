# 🎭 Character Bots - Quick Reference

## Current Status:
- ✅ **Almave7** (Main) - RUNNING
- ⏳ **Brave** - Need Discord token
- ⏳ **Cipher** - Need Discord token  
- ⏳ **ShadowVanta** - Need Discord token

## Setup Checklist:

### For EACH character bot:

1. **Create Discord Application**
   - https://discord.com/developers/applications
   - New Application → Name it → Add Bot
   - Enable: MESSAGE CONTENT, SERVER MEMBERS, PRESENCE intents
   - Copy token

2. **Configure locally**
   ```bash
   # For Brave:
   cp .env.brave.example .env.brave
   nano .env.brave  # paste token
   
   # For Cipher:
   cp .env.cipher.example .env.cipher
   nano .env.cipher  # paste token
   
   # For ShadowVanta:
   cp .env.shadowvanta.example .env.shadowvanta
   nano .env.shadowvanta  # paste token
   ```

3. **Invite to server**
   - OAuth2 > URL Generator
   - Scopes: `bot`
   - Permissions: Send Messages, Read History, Add Reactions

4. **Start bot**
   ```bash
   ./start_brave.sh        # or
   ./start_cipher.sh       # or
   ./start_shadowvanta.sh  # or
   ./start_all_characters.sh  # all at once!
   ```

## Commands Overview:

### Almave7 💀 (Host)
- `!ping` - Check status
- `!schedule` - Schedule tasks
- `!context` - Workspace info
- `!research <topic>` - CTF research
- Plus all automation features

### Brave ⚔️ (Warrior)
- `!ping` - Battle readiness
- `!motivation` - Warrior wisdom

### Cipher 🔐 (Cryptographer)
- `!ping` - Signal check
- `!encode <text>` - Base64 encode
- `!decode <text>` - Base64 decode
- `!rot13 <text>` - ROT13 cipher

### ShadowVanta 🌑 (Observer)
- `!ping` - Silent ack
- `!observe` - Server observations
- `!stealth` - Stealth tips

## Quick Actions:

**Start all bots:**
```bash
./start_all_characters.sh
```

**Stop all bots:**
```bash
pkill -f "python.*bot.py"
```

**Check running bots:**
```bash
ps aux | grep "python.*bot.py"
```

**Restart Almave7:**
```bash
pkill -f "python.*bot.py" && ./start_bot.sh
```

## Files:
- `bot.py` - Almave7
- `brave_bot.py` - Brave
- `cipher_bot.py` - Cipher  
- `shadowvanta_bot.py` - ShadowVanta
- `app/libs/personality.py` - All personalities
- `CHARACTERS.md` - Full guide

🔥 Ready to bring your character squad to life!
