# Manus-Inspired Features

## 🚀 New Bot Commands

### Task Scheduler 

Schedule recurring tasks automatically:

```bash
# Schedule daily task
!schedule "Daily CTF Check" daily 09:00 !ctf-check

# Schedule weekly backup
!schedule "Weekly Backup" weekly monday 10:00 !backup-workspace

# Schedule hourly status check
!schedule "Status Check" hourly 1 !status

# List your tasks
!tasks

# Cancel a task
!task-cancel <task_id>

# Pause/resume tasks
!task-pause <task_id>
!task-resume <task_id>
```

### Context Awareness 🧠

Get intelligent insights about your workspace:

```bash
# Show current context
!context

# Analyze last terminal error
!explain-error

# Get suggestions based on context
!suggest-next
```

### Research Agent 🔍

Autonomous CTF research:

```bash
# Research a topic
!research pickle RCE techniques
!research actor network graphs

# Suggest tools for category
!suggest-tools web
!suggest-tools crypto rsa

# Analyze challenge description
!analyze-challenge <paste description>

# Find similar challenges
!find-similar Antakshari graph-theory
```

## 📦 Installation

1. Install dependencies:
```bash
cd almave7_discord_bot
pip install -r requirements.txt
```

2. Run the bot:
```bash
python bot.py
```

## 🎯 Features Overview

### Task Scheduler
- **Cron-like scheduling**: Daily, weekly, hourly, interval, one-time
- **Persistent storage**: Tasks saved to JSON file
- **Error tracking**: Monitors failed executions
- **User-specific**: Each user manages their own tasks

### Context Monitor
- **Terminal tracking**: Last command, errors, exit codes
- **Git integration**: Branch, uncommitted changes, remote status
- **Python detection**: Virtual environments, Python version
- **Docker awareness**: Running containers and images
- **Auto-refresh**: Updates every 30 seconds

### Research Agent
- **Multi-source search**: CTFtime, GitHub, HackTricks
- **Tool suggestions**: Category-specific tool recommendations
- **Challenge analysis**: Auto-detect challenge type from description
- **Similarity search**: Find related CTF challenges
- **Relevance scoring**: Smart result ranking

## 🔧 Configuration

### Task Scheduler
Edit `scheduled_tasks.json` to persist tasks between restarts.

### Context Monitor
Customize monitoring interval:
```python
context_monitor.update_interval = 60  # seconds
```

### Research Agent
Extend tool database in `research_agent.py`:
```python
TOOL_DATABASE = {
    'your_category': [
        {
            'name': 'Tool Name',
            'description': 'What it does',
            'install_command': 'how to install',
            'usage_example': 'how to use'
        }
    ]
}
```

## 💡 Usage Examples

### Example 1: Schedule Daily CTF Updates
```bash
# Set up daily CTF check at 9 AM
!schedule "Morning CTF Check" daily 09:00 !ctf-check

# Bot will automatically run !ctf-check every day at 9 AM
```

### Example 2: Research Before Solving
```bash
# Got a pickle challenge?
!research pickle deserialization python
!suggest-tools pickle
!analyze-challenge "This challenge gives you a .pkl file..."

# Bot provides writeups, tools, and analysis
```

### Example 3: Context-Aware Debugging
```bash
# Ran a command that failed?
!context              # See what you're working on
!explain-error        # Analyze the error
!suggest-next         # Get suggestions

# Bot understands your workspace state
```

## 🎮 Advanced Features

### Custom Task Handlers
Register custom handlers for scheduled tasks:

```python
async def custom_handler(task, user):
    # Your custom logic
    await user.send(f"Task {task.name} executed!")

scheduler.register_handler("!custom-command", custom_handler)
```

### Context-Based Triggers
Use context in your commands:

```python
@bot.command()
async def smart_command(ctx):
    context = await context_monitor.get_context()
    
    if context.git.uncommitted_changes > 0:
        await ctx.send("⚠️ You have uncommitted changes!")
```

## 📚 Architecture

```
almave7_discord_bot/
├── bot.py                        # Main bot with new commands
├── app/
│   └── libs/
│       ├── __init__.py
│       ├── task_scheduler.py     # Task scheduling system
│       ├── context_monitor.py    # Workspace awareness
│       └── research_agent.py     # CTF research agent
├── scheduled_tasks.json          # Persisted tasks
└── requirements.txt              # Updated dependencies
```

## 🔒 Security Notes

- Tasks run with your Discord bot permissions
- Context monitor only reads local workspace
- Research agent makes external API calls
- Scheduled tasks stored in plaintext JSON

## 🐛 Troubleshooting

**Tasks not running?**
- Check bot is running continuously
- Verify task is enabled: `!tasks`
- Check task next_run time

**Context not updating?**
- Ensure workspace permissions
- Check git repository exists
- Verify Python/Docker installed

**Research returning no results?**
- Check internet connection
- Try different keywords
- External APIs may have rate limits

## 🚀 Future Enhancements

Planned features (see `MANUS_INSPIRED_FEATURES.md`):
- [ ] Browser automation for CTFs
- [ ] Workflow engine (multi-step tasks)
- [ ] Database persistence (replace JSON)
- [ ] Real-time notifications
- [ ] Content generation (writeups, thumbnails)
- [ ] Integration with CTF toolkit

## 📖 References

- Inspired by: [Manus.im](https://manus.im)
- Full analysis: [MANUS_INSPIRED_FEATURES.md](../../Projects/MANUS_INSPIRED_FEATURES.md)
- CTF Toolkit: [ctf_toolkit/](../../Projects/ctf_toolkit/)

---

**Built with ❤️ for better CTF performance**
