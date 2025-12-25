# 🚀 Quick Start: Manus-Inspired Features

## What's New?

Your Discord bot now has 3 powerful automation features inspired by Manus.im:

1. **Task Scheduler** - Automate recurring tasks
2. **Context Monitor** - Workspace awareness 
3. **Research Agent** - Autonomous CTF research

## Installation

```bash
cd ~/almave7_discord_bot

# Install new dependencies
pip install -r requirements.txt

# Test features (optional)
python3 test_manus_features.py

# Start the bot
python bot.py
```

## Quick Command Reference

### 📅 Schedule Tasks

```bash
# Daily task at 9 AM
!schedule "Daily CTF Check" daily 09:00 !ping

# Weekly backup every Monday at 10 AM
!schedule "Weekly Backup" weekly monday 10:00 !backup

# Every hour
!schedule "Hourly Check" hourly 1 !status

# View all tasks
!tasks

# Cancel a task (use first few chars of ID)
!task-cancel 01e2c

# Pause/resume
!task-pause 01e2c
!task-resume 01e2c
```

### 🧠 Context Awareness

```bash
# Show current workspace context
!context

# Analyze last terminal error
!explain-error

# Get smart suggestions
!suggest-next
```

### 🔍 Research Agent

```bash
# Research any topic
!research pickle RCE techniques
!research graph theory actor networks

# Get tool suggestions
!suggest-tools web
!suggest-tools crypto rsa

# Analyze challenge
!analyze-challenge This challenge involves SQL injection...

# Find similar challenges
!find-similar Antakshari graph-theory
```

## Example Workflows

### Morning CTF Routine

```bash
# Set up daily morning check
!schedule "Morning Routine" daily 09:00 !context

# Bot will show your workspace status every morning
```

### Challenge Solving Flow

```bash
# 1. Analyze the challenge
!analyze-challenge <paste description>

# 2. Research techniques
!research <challenge keywords>

# 3. Get tool suggestions
!suggest-tools <category>

# 4. Check workspace context
!context

# 5. Find similar challenges
!find-similar <challenge name>
```

### Automatic Backups

```bash
# Schedule weekly workspace backup
!schedule "Backup" weekly sunday 22:00 !backup-workspace

# (You'll need to create !backup-workspace command)
```

## Testing Individual Modules

### Test Task Scheduler
```python
python3 -c "
import asyncio
from app.libs.task_scheduler import TaskScheduler

class Bot: 
    async def fetch_user(self, uid): return None

async def test():
    s = TaskScheduler(Bot())
    tid = await s.schedule_task(1, 'Test', '!ping', 'once')
    print(f'Task created: {tid}')
    
asyncio.run(test())
"
```

### Test Context Monitor
```python
python3 -c "
import asyncio
from app.libs.context_monitor import ContextMonitor

async def test():
    m = ContextMonitor()
    c = await m.get_context()
    print(f'Dir: {c.current_directory}')
    print(f'Branch: {c.git.current_branch}')
    
asyncio.run(test())
"
```

### Test Research Agent
```python
python3 -c "
from app.libs.research_agent import ResearchAgent

a = ResearchAgent()
tools = a.suggest_tools('web')
print(f'Found {len(tools)} tools')
for t in tools[:3]:
    print(f'  - {t.name}')
"
```

## File Structure

```
almave7_discord_bot/
├── bot.py                     # ✨ Updated with new commands
├── app/
│   └── libs/
│       ├── __init__.py
│       ├── task_scheduler.py  # 📅 Task scheduling
│       ├── context_monitor.py # 🧠 Workspace awareness
│       └── research_agent.py  # 🔍 CTF research
├── scheduled_tasks.json       # 💾 Task storage (auto-created)
├── requirements.txt           # ✨ Updated dependencies
├── MANUS_FEATURES.md          # 📖 Full documentation
└── test_manus_features.py     # 🧪 Test suite
```

## Tips & Tricks

### 1. Smart Scheduling
```bash
# Before a CTF
!schedule "CTF Reminder" once 08:00 !context

# During CTF
!schedule "Hourly Check" interval 60 !status
```

### 2. Context-Aware Commands
The bot now understands your workspace:
- Git status
- Python environment
- Docker containers
- Last commands

Use `!context` before asking for help!

### 3. Research Before Solving
Always research before diving in:
```bash
!research <challenge topic>
!suggest-tools <category>
!find-similar <challenge>
```

### 4. Automate Everything
Schedule routine tasks:
- Daily CTF checks
- Weekly backups
- Hourly status updates
- Post-stream cleanup

## Troubleshooting

### Bot won't start?
```bash
# Check dependencies
pip install -r requirements.txt

# Test modules
python3 test_manus_features.py

# Check logs
python bot.py 2>&1 | tee bot.log
```

### Tasks not running?
- Bot must stay running
- Check `!tasks` to see status
- Verify next_run time
- Check scheduled_tasks.json

### Research not working?
- Needs internet connection
- Some APIs have rate limits
- Try different keywords

### Context not updating?
- Requires git repository
- Python/Docker optional
- Updates every 30 seconds

## Next Steps

1. **Start the bot**: `python bot.py`
2. **Test commands**: Try `!context`, `!research pickle`, `!tasks`
3. **Schedule tasks**: Set up your routine automation
4. **Explore features**: Read [MANUS_FEATURES.md](MANUS_FEATURES.md)
5. **Customize**: Edit modules to fit your needs

## Advanced Usage

See full documentation:
- [MANUS_FEATURES.md](MANUS_FEATURES.md) - Complete feature guide
- [../../Projects/MANUS_INSPIRED_FEATURES.md](../../Projects/MANUS_INSPIRED_FEATURES.md) - Design doc
- [../../Projects/ctf_toolkit/](../../Projects/ctf_toolkit/) - CTF tools

## Need Help?

Commands have built-in help:
```bash
!help schedule
!help research
!help context
```

---

**Built for better CTF performance 🏆**

Ready to dominate the next CTF! 🚀
