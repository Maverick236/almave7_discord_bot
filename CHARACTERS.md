# Character Bots Guide

## 🎭 Your Character Squad

You now have **4 unique Discord bots**, each with their own personality:

### 1. **Almave7** 💀 (Main Host)
- **Role**: Server owner, CTF enthusiast, hacker mentor
- **Personality**: Welcoming, knowledgeable, enthusiastic, supportive
- **Commands**: All automation features (!schedule, !context, !research, etc.)
- **Responds to**: CTF talk, help requests, greetings
- **Status**: Already running ✅

---

### 2. **Brave** ⚔️ (The Warrior)
- **Role**: Fearless warrior, motivator, protector
- **Personality**: Courageous, determined, loyal, inspirational
- **Unique Commands**:
  - `!motivation` - Get warrior wisdom
  - `!ping` - Battle readiness check
- **Responds to**: Fear/doubt, challenges, encouragement needed
- **Catchphrases**: "Stand strong!", "Victory awaits!", "Face it head-on!"
- **Emoji Style**: ⚔️ 🛡️ 💪 🔥 ⚡

---

### 3. **Cipher** 🔐 (The Cryptographer)
- **Role**: Master of codes, encryption expert, puzzle maker
- **Personality**: Mysterious, analytical, cryptic, precise
- **Unique Commands**:
  - `!encode <text>` - Convert to base64
  - `!decode <text>` - Decode base64
  - `!rot13 <text>` - Apply ROT13 cipher
  - `!ping` - Signal check
- **Responds to**: Crypto talk, encoding/decoding, logic puzzles
- **Catchphrases**: "The code reveals all...", "Decrypt your path...", "Think logically..."
- **Emoji Style**: 🔐 🔑 📜 🧩 🔒

---

### 4. **ShadowVanta** 🌑 (The Silent Observer)
- **Role**: Stealth expert, reconnaissance master, observer
- **Personality**: Quiet, patient, strategic, elusive
- **Unique Commands**:
  - `!observe` - Get Shadow's observations
  - `!stealth` - Stealth and infiltration tips
  - `!ping` - Silent acknowledgment
- **Responds to**: Stealth talk, observation requests (but rarely)
- **Catchphrases**: "...", "*observes silently*", "Always watching..."
- **Emoji Style**: 🌑 👁️ 🥷 🕶️
- **Special**: Always appears "idle" status, responds slowly

---

## 🚀 Setup Instructions

### Step 1: Create Discord Bot Applications

For **each character bot**, you need to:

1. Go to **Discord Developer Portal**: https://discord.com/developers/applications
2. Click **"New Application"**
3. Name it (e.g., "Brave", "Cipher", "ShadowVanta")
4. Go to **"Bot"** section → Click **"Add Bot"**
5. **Enable these intents**:
   - ✅ MESSAGE CONTENT INTENT
   - ✅ SERVER MEMBERS INTENT
   - ✅ PRESENCE INTENT
6. Click **"Reset Token"** and copy it
7. Go to **OAuth2 > URL Generator**:
   - Scopes: `bot`
   - Permissions: 
     - Send Messages
     - Read Message History
     - Add Reactions
     - Use Slash Commands
8. Copy the generated URL and invite the bot to your server

### Step 2: Configure Tokens

For each bot, create its `.env` file:

```bash
# Brave
cp .env.brave.example .env.brave
nano .env.brave  # Paste Brave's token

# Cipher
cp .env.cipher.example .env.cipher
nano .env.cipher  # Paste Cipher's token

# ShadowVanta
cp .env.shadowvanta.example .env.shadowvanta
nano .env.shadowvanta  # Paste ShadowVanta's token
```

### Step 3: Start the Bots

**Option A: Start individual bots**
```bash
./start_brave.sh        # Start Brave only
./start_cipher.sh       # Start Cipher only
./start_shadowvanta.sh  # Start ShadowVanta only
```

**Option B: Start all bots at once**
```bash
./start_all_characters.sh  # Starts all bots simultaneously
```

**Stop all bots:**
```bash
pkill -f "python.*bot.py"
```

---

## 💬 Personality Differences

### Response Patterns:

| Character | Mention Response | Keyword Trigger | Random Chat | Typing Speed |
|-----------|-----------------|-----------------|-------------|--------------|
| **Almave7** | Always | 70% on triggers | 10% when active | 0.5-1.5s |
| **Brave** | Always | 70% on triggers | 10% when active | 0.5-1.5s |
| **Cipher** | Always | 70% on triggers | 10% when active | 1.0-2.0s (slower) |
| **ShadowVanta** | Always | 70% on triggers | 10% when active | 2.0-3.0s (slowest) |

### Conversation Examples:

**Almave7:**
```
User: "Hey, working on a CTF challenge"
Almave7: "CTFs are my jam! What challenge you working on? 🔥"
```

**Brave:**
```
User: "This challenge is so hard, I'm stuck"
Brave: "Don't give up! Every challenge makes you stronger! 💪"
```

**Cipher:**
```
User: "How do I decode this base64?"
Cipher: "!decode <your_string> - or analyze the structure yourself... 🔐"
```

**ShadowVanta:**
```
User: "Anyone else watching this channel?"
ShadowVanta: "... 👁️" (always watching, rarely speaks)
```

---

## 🎨 Character Customization

### Want to modify personalities?

Edit `/home/almave7/almave7_discord_bot/app/libs/personality.py`:

- **greeting_phrases**: What they say to new members
- **response_triggers**: Keywords → responses mapping
- **conversation_starters**: Random things they might say
- **emoji_style**: Their preferred emojis
- **traits**: Personality descriptors

### Want to add new commands?

Edit the respective bot file:
- `brave_bot.py` for Brave
- `cipher_bot.py` for Cipher
- `shadowvanta_bot.py` for ShadowVanta

---

## 🔧 Technical Details

### File Structure:
```
almave7_discord_bot/
├── bot.py                    # Almave7 (main bot)
├── brave_bot.py              # Brave bot
├── cipher_bot.py             # Cipher bot
├── shadowvanta_bot.py        # ShadowVanta bot
├── .env                      # Almave7's token
├── .env.brave               # Brave's token
├── .env.cipher              # Cipher's token
├── .env.shadowvanta         # ShadowVanta's token
├── app/libs/personality.py  # Personality system
└── start_*.sh              # Startup scripts
```

### Shared Features:
- All use the same personality engine
- All support welcome messages
- All have memory of recent conversations
- All respond naturally with typing indicators

### Unique Features:
- **Almave7**: Full automation suite (scheduler, context, research)
- **Brave**: Motivational commands
- **Cipher**: Encoding/decoding tools
- **ShadowVanta**: Stealth tips, minimal responses

---

## 📊 Monitoring

Check if bots are running:
```bash
ps aux | grep "python.*bot.py"
```

View live logs:
```bash
tail -f nohup.out  # If running in background
```

Check Discord server:
- Look at member list (right sidebar)
- All bots should show as "Online" (except ShadowVanta shows "Idle")

---

## 🐛 Troubleshooting

**Bot not responding:**
1. Check if bot is online in Discord
2. Verify token in `.env.X` file
3. Check MESSAGE CONTENT INTENT is enabled
4. Restart the bot

**Bot crashed:**
```bash
cd ~/almave7_discord_bot
./start_X.sh  # Replace X with character name
```

**Multiple bots responding at once:**
- This is normal! They each have 70% chance to respond to triggers
- If too chatty, reduce response probability in personality.py

---

## 🎯 Next Steps

1. **Set up all 3 character bots** (create Discord apps, get tokens)
2. **Test each personality** - mention them and see responses
3. **Customize personalities** - edit traits, phrases, triggers
4. **Add more characters** - create new bot files with new personalities
5. **Create character interactions** - make bots respond to each other

**Your server will feel ALIVE with multiple characters chatting!** 🔥
