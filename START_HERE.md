# 🚀 Discord Bot - Quick Commands

## Starting the Bot

### Easy Way (Recommended):
```bash
./start_bot.sh
```

### Manual Way:
```bash
cd ~/almave7_discord_bot
source venv/bin/activate
python3 bot.py
```

## Testing Without Starting Bot:
```bash
./test.sh
```

## Using the Bot Commands

**⚠️ IMPORTANT:** These commands work **IN DISCORD**, not in terminal!

After starting the bot, go to your Discord server and type:

### Task Scheduling:
```
!schedule "Daily CTF Check" daily 09:00 !ping
!tasks
!task-cancel <task_id>
```

### Workspace Context:
```
!context
!explain-error
!suggest-next
```

### CTF Research:
```
!research pickle RCE techniques
!suggest-tools web
!analyze-challenge <paste description>
!find-similar Antakshari graph-theory
```

## Stopping the Bot:
- Press `Ctrl+C` in the terminal where bot is running

## Troubleshooting:

**Bot won't start?**
- Check you have DISCORD_TOKEN in .env file
- Run `./test.sh` to verify features work

**Commands not working?**
- Are you typing them in Discord (not terminal)?
- Is the bot online in your server?
- Does the bot have proper permissions?

**"Module not found" errors?**
- Delete venv folder: `rm -rf venv`
- Run `./start_bot.sh` again

## File Structure:
```
almave7_discord_bot/
├── start_bot.sh           ← Run this to start bot
├── test.sh                ← Run this to test features
├── bot.py                 ← Main bot code
├── app/libs/              ← New automation modules
├── venv/                  ← Virtual environment (auto-created)
└── scheduled_tasks.json   ← Task storage (auto-created)
```

## Next Steps:

1. **Configure Discord Token:**
   ```bash
   echo "DISCORD_TOKEN=your_token_here" > .env
   ```

2. **Start the bot:**
   ```bash
   ./start_bot.sh
   ```

3. **Test in Discord:**
   ```
   !ping
   !context
   !research web exploitation
   ```

4. **Schedule your first task:**
   ```
   !schedule "Morning Check" daily 09:00 !context
   ```

---

**📖 Full Documentation:**
- [QUICKSTART.md](QUICKSTART.md) - Detailed setup guide
- [MANUS_FEATURES.md](MANUS_FEATURES.md) - Complete feature list
- [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) - Overview

**Ready to dominate CTFs! 🏆**
