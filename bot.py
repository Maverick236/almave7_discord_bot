import asyncio
import json
import logging
import os
import random
import signal
import sys
from dataclasses import dataclass

from dotenv import load_dotenv
import discord
from discord.ext import commands

# Import new modules
from app.libs.task_scheduler import TaskScheduler
from app.libs.context_monitor import ContextMonitor
from app.libs.research_agent import ResearchAgent
from app.libs.personality import almave7_engine

# OBS bridge helper (calls local obs-websocket writer)
from app.libs.obs_bridge import send_to_obs
from app.libs.obs_settings import get_obs_role, set_obs_role, clear_obs_role

# OBS permission config: allow by OWNER_ID env var, by role name, or by guild perms
OBS_OWNER_ID = os.getenv("OBS_OWNER_ID")
OBS_ALLOWED_ROLE = os.getenv("OBS_ALLOWED_ROLE", "OBS Controller")

# Import ICML-inspired upgrades
from app.libs.adaptive_learning import create_adaptive_engine
from app.libs.meta_learning import create_few_shot_learner
from app.libs.graph_similarity import create_challenge_graph


load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

if not TOKEN:
    print(
        (
            "ERROR: DISCORD_TOKEN not set. Create a .env file or set the "
            "environment variable DISCORD_TOKEN."
        )
    )
    sys.exit(1)


# Optional owner-protection fingerprint mechanism
# If a file named `.owner_fingerprint` exists in the project root, the bot will
# require an OWNER_KEY to be present (either in the environment variable
# `OWNER_KEY` or in the file at `~/.almave7_owner_key`). The OWNER_KEY is a secret
# kept by the project owner; the repository stores only the SHA-256 fingerprint
# to allow verification without exposing the secret.
def _owner_check(project_root: str = ".") -> None:
    import hashlib
    from pathlib import Path

    fp_path = Path(project_root) / ".owner_fingerprint"
    if not fp_path.exists():
        return
    try:
        owner_key = os.getenv("OWNER_KEY")
        if not owner_key:
            # try reading from a user-local file
            home_key = Path.home() / ".almave7_owner_key"
            if home_key.exists():
                owner_key = home_key.read_text().strip()
        if not owner_key:
            print(
                (
                    "ERROR: Project is locked. OWNER_KEY not provided. "
                    "Contact the project owner to obtain access."
                )
            )
            sys.exit(1)
        hf = hashlib.sha256(owner_key.encode("utf-8")).hexdigest()
        expected = fp_path.read_text().strip()
        if hf != expected:
            print(
                (
                    "ERROR: Provided OWNER_KEY does not match repository "
                    "fingerprint. Access denied."
                )
            )
            sys.exit(1)
    except Exception:
        print("ERROR: Failed to verify OWNER_KEY. Access denied.")
        sys.exit(1)


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "timestamp": self.formatTime(record, self.datefmt),
            "level": record.levelname,
            "module": record.module,
            "message": record.getMessage(),
        }
        if record.exc_info:
            payload["exc_info"] = self.formatException(record.exc_info)
        if hasattr(record, "extra"):
            payload.update(record.extra)
        return json.dumps(payload, default=str)


def configure_logging() -> None:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.setLevel(logging.INFO)
    # avoid duplicate handlers when reloading
    if not any(isinstance(h, logging.StreamHandler) for h in root.handlers):
        root.addHandler(handler)


configure_logging()
logger = logging.getLogger(__name__)


intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

# Initialize Manus-inspired features
scheduler = TaskScheduler(bot)
context_monitor = ContextMonitor()
research_agent = ResearchAgent()

# Initialize ICML-inspired ML systems
adaptive_engine = create_adaptive_engine("Almave7")
few_shot_learner = create_few_shot_learner("Almave7")
challenge_graph = create_challenge_graph()


@bot.event
async def on_ready():
    logger.info(
        "bot_ready", extra={"user": str(bot.user), "id": getattr(bot.user, "id", None)}
    )
    # Set bot presence/status
    await bot.change_presence(
        activity=discord.Activity(
            type=discord.ActivityType.watching,
            name="the server | Almave7's digital assistant 🔥"
        ),
        status=discord.Status.online
    )
    # Start automation features
    await scheduler.start()
    await context_monitor.start()
    logger.info("automation_features_started")


@bot.event
async def on_message(message):
    """Handle all incoming messages with ICML-inspired adaptive learning."""
    
    # FIRST: Ignore ALL bot messages (including self and other bots)
    if message.author.bot:
        return
    
    # Always process commands first
    await bot.process_commands(message)
    
    # Skip if message is a command (starts with !)
    if message.content.startswith("!"):
        return
    
    # Check if bot was mentioned
    is_mentioned = bot.user.mentioned_in(message)
    
    # Get personalized context from few-shot learner
    user_context = few_shot_learner.get_personalized_context(message.author.id)
    
    # Use ADAPTIVE ENGINE instead of old response logic
    should_respond = adaptive_engine.should_respond(
        message=message.content,
        is_mentioned=is_mentioned,
        is_bot=message.author.bot,
        channel_id=str(message.channel.id),
        user_id=message.author.id,
        is_new_user=user_context['is_new']
    )
    
    if should_respond:
        # Get selected strategy for tracking
        strategy, _ = adaptive_engine.select_strategy({
            'channel_id': str(message.channel.id),
            'is_mentioned': is_mentioned,
            'is_new_user': user_context['is_new']
        })
        
        # Generate response (with learning and personalization)
        response = almave7_engine.generate_response(
            message.content,
            message.author.display_name,
            message.author.id,
            is_mentioned,
            context=message.content
        )
        
        if response:
            # Add typing indicator for natural feel
            async with message.channel.typing():
                await asyncio.sleep(random.uniform(0.5, 1.5))  # Simulate thinking
                await message.channel.send(response)

                # Learn from interaction (Few-Shot Meta-Learning)
                few_shot_learner.learn_from_interaction(
                    user_id=message.author.id,
                    username=message.author.display_name,
                    message=message.content,
                    bot_response=response,
                    user_reaction=None,  # Will be updated if user reacts
                    context={
                        'channel': str(message.channel.id),
                        'mentioned': is_mentioned,
                        'strategy': strategy
                    }
                )

                # Update old memory system
                almave7_engine.update_memory(
                    message.author.id,
                    message.author.display_name,
                    message.content,
                    bot_responded=True
                )

                logger.info("ai_response_sent", extra={
                    "user": message.author.name,
                    "mentioned": is_mentioned,
                    "strategy": strategy
                })
        else:
            # Update memory even if no response
            almave7_engine.update_memory(
                message.author.id,
                message.author.display_name,
                message.content,
                bot_responded=False
            )
    else:
        # Track interaction even when not responding
        almave7_engine.update_memory(
            message.author.id,
            message.author.display_name,
            message.content,
            bot_responded=False
        )


@bot.event
async def on_member_join(member):
    """Welcome new members to the server."""
    # Find general or welcome channel
    welcome_channels = [
        ch for ch in member.guild.text_channels 
        if any(name in ch.name.lower() for name in ["general", "welcome", "lobby"])
    ]
    
    if welcome_channels:
        channel = welcome_channels[0]
        welcome_msg = almave7_engine.greet_new_member(member.display_name)
        await channel.send(welcome_msg)
        logger.info("new_member_welcomed", extra={"member": member.name})


@bot.command(name="ping")
async def ping(ctx):
    """Responds with pong and latency in ms."""
    latency_ms = round(bot.latency * 1000)
    await ctx.send(f"Pong! {latency_ms}ms")


@bot.command(name="echo")
async def echo(ctx, *, message: str):
    """Echo back a message."""
    await ctx.send(message)


def _obs_permission_check(ctx):
    """Return True if the invoking user is allowed to use OBS commands."""
    try:
        # explicit owner id
        if OBS_OWNER_ID and str(ctx.author.id) == str(OBS_OWNER_ID):
            return True

        # server-level permission (admins or manage_guild)
        perms = getattr(ctx.author, "guild_permissions", None)
        if perms and (perms.administrator or perms.manage_guild):
            return True

        # guild-specific role name (persisted) takes precedence
        try:
            guild_id = getattr(ctx.guild, 'id', None)
            if guild_id:
                guild_role = get_obs_role(guild_id)
                if guild_role:
                    role_names = {r.name for r in getattr(ctx.author, "roles", [])}
                    if guild_role in role_names:
                        return True
        except Exception:
            pass

        # fallback to configured env role name
        role_names = {r.name for r in getattr(ctx.author, "roles", [])}
        if OBS_ALLOWED_ROLE in role_names:
            return True

    except Exception:
        return False


@bot.command(name="obs")
@commands.check(lambda ctx: _obs_permission_check(ctx))
async def obs(ctx, *, message: str):
    """Send a message to the configured OBS text source.

    Usage: `!obs Hello viewers!` — sends text to OBS via the obs_writer.
    """
    try:
        loop = asyncio.get_running_loop()
        # call the blocking writer in a thread to avoid blocking the event loop
        await loop.run_in_executor(None, send_to_obs, message)
        await ctx.send("✅ Sent to OBS")
    except Exception as e:
        logger.exception("obs_send_error", extra={"error": str(e)})
        await ctx.send(f"❌ Failed to send to OBS: {e}")


@obs.error
async def obs_error(ctx, error):
    from discord.ext.commands import CheckFailure
    if isinstance(error, CheckFailure):
        await ctx.send(
            "❌ You don't have permission to use this command. "
            "Ask a server admin to grant the 'OBS Controller' role or set OBS_OWNER_ID."
        )
    else:
        logger.exception("obs_command_error", extra={"error": str(error)})


@bot.command(name="set-obs-role")
@commands.has_guild_permissions(manage_guild=True)
async def set_obs_role_cmd(ctx, *, role_name: str):
    """Set the OBS control role for this guild. Requires Manage Server permission.

    Usage: `!set-obs-role OBS Controller`
    """
    try:
        set_obs_role(ctx.guild.id, role_name)
        await ctx.send(f"✅ OBS role for this server set to: **{role_name}**")
    except Exception as e:
        logger.exception("set_obs_role_error", extra={"error": str(e)})
        await ctx.send(f"❌ Failed to set OBS role: {e}")


@bot.command(name="show-obs-role")
async def show_obs_role_cmd(ctx):
    """Show the configured OBS role for this guild."""
    try:
        role = get_obs_role(ctx.guild.id)
        if role:
            await ctx.send(f"🔎 OBS role for this server: **{role}**")
        else:
            await ctx.send(f"ℹ️ No guild-specific OBS role configured. Using env role: **{OBS_ALLOWED_ROLE}**")
    except Exception as e:
        logger.exception("show_obs_role_error", extra={"error": str(e)})
        await ctx.send(f"❌ Failed to read OBS role: {e}")


@bot.command(name="clear-obs-role")
@commands.has_guild_permissions(manage_guild=True)
async def clear_obs_role_cmd(ctx):
    """Clear the guild-specific OBS role, reverting to the env default."""
    try:
        clear_obs_role(ctx.guild.id)
        await ctx.send("✅ Cleared guild-specific OBS role; using env/default role.")
    except Exception as e:
        logger.exception("clear_obs_role_error", extra={"error": str(e)})
        await ctx.send(f"❌ Failed to clear OBS role: {e}")


@bot.event
async def on_reaction_add(reaction, user):
    """Track reactions to bot messages for adaptive learning."""
    # Ignore bot's own reactions
    if user.bot:
        return
    
    # Check if reaction is on bot's message
    if reaction.message.author != bot.user:
        return
    
    # Determine if reaction is positive or negative
    positive_emojis = ['👍', '❤️', '🔥', '✅', '💯', '😊', '👏', '🎉']
    negative_emojis = ['👎', '❌', '😕', '😠', '💔', '😞']
    
    user_reaction = None
    if reaction.emoji in positive_emojis or str(reaction.emoji) in positive_emojis:
        user_reaction = 'positive'
    elif reaction.emoji in negative_emojis or str(reaction.emoji) in negative_emojis:
        user_reaction = 'negative'
    else:
        user_reaction = 'neutral'
    
    # Get strategy from message context (simplified - you'd normally track this)
    strategy = 'moderate'  # Default
    
    # Update adaptive engine
    success = (user_reaction == 'positive')
    adaptive_engine.update_strategy_outcome(strategy, success, 'reaction')
    
    # Update few-shot learner
    few_shot_learner.learn_from_interaction(
        user_id=user.id,
        username=user.display_name,
        message="[Reacted to bot message]",
        bot_response=reaction.message.content,
        user_reaction=user_reaction
    )
    
    logger.info("reaction_learned", extra={
        'user': user.name,
        'reaction': user_reaction,
        'emoji': str(reaction.emoji)
    })


@bot.command(name="learned")
async def show_learning(ctx):
    """Show what the bot has learned about users and interactions."""
    stats = almave7_engine.get_learning_stats()
    
    embed = discord.Embed(
        title="🧠 My Learning Stats",
        description="Here's what I've learned so far!",
        color=discord.Color.purple()
    )
    
    embed.add_field(
        name="📊 Overall Stats",
        value=f"👥 Users tracked: **{stats['total_users']}**\n"
              f"💬 Total interactions: **{stats['total_interactions']}**\n"
              f"📚 Topics learned: **{stats['tracked_topics']}**",
        inline=False
    )
    
    if stats['top_triggers']:
        triggers_text = "\n".join(f"• `{trigger}`" for trigger in stats['top_triggers'][:5])
        embed.add_field(
            name="🎯 Best Response Triggers",
            value=triggers_text,
            inline=False
        )
    
    # Show personal stats for the user
    user_interests = almave7_engine.learning.get_user_interests(ctx.author.id)
    if user_interests:
        interests_text = ", ".join(f"`{interest}`" for interest in user_interests)
        embed.add_field(
            name=f"🔥 {ctx.author.display_name}'s Interests",
            value=interests_text,
            inline=False
        )
    
    embed.set_footer(text="I learn from every interaction! 🧠")
    await ctx.send(embed=embed)


# ============================================================================
# TASK SCHEDULER COMMANDS
# ============================================================================

@bot.command(name="schedule")
async def schedule_task(ctx, name: str, schedule_type: str = "daily", time: str = "09:00", *, command: str):
    """Schedule a recurring task.
    
    Usage:
        !schedule "Daily CTF Check" daily 09:00 !ctf-check
        !schedule "Weekly Backup" weekly monday 10:00 !backup
        !schedule "Hourly Status" hourly 1 !status
    """
    try:
        # Parse schedule parameters
        metadata = {'time': time}
        
        if schedule_type == "weekly":
            # For weekly, time param is actually the day
            metadata['day'] = time
            # Next param would be actual time, but we'll use default
            metadata['time'] = "09:00"
        
        task_id = await scheduler.schedule_task(
            user_id=ctx.author.id,
            name=name,
            command=command,
            schedule_type=schedule_type,
            time=metadata.get('time'),
            day=metadata.get('day'),
            metadata=metadata
        )
        
        await ctx.send(
            f"✅ **Task Scheduled**\n"
            f"📌 Name: {name}\n"
            f"🔄 Type: {schedule_type}\n"
            f"⏰ Next run: {scheduler.get_task(task_id).next_run.strftime('%Y-%m-%d %H:%M')}\n"
            f"🆔 Task ID: `{task_id[:8]}...`"
        )
        
    except Exception as e:
        await ctx.send(f"❌ Failed to schedule task: {str(e)}")
        logger.error("schedule_task_error", extra={"error": str(e)})


@bot.command(name="tasks")
async def list_tasks(ctx):
    """List all your scheduled tasks."""
    tasks = scheduler.list_tasks(user_id=ctx.author.id)
    
    if not tasks:
        await ctx.send("📋 You have no scheduled tasks.")
        return
    
    lines = ["📋 **Your Scheduled Tasks**\n"]
    
    for task in tasks:
        status = "✅" if task.enabled else "⏸️"
        lines.append(f"{status} **{task.name}**")
        lines.append(f"   🆔 ID: `{task.id[:8]}...`")
        lines.append(f"   🔄 Type: {task.schedule_type.value}")
        lines.append(f"   ⏰ Next run: {task.next_run.strftime('%Y-%m-%d %H:%M')}")
        lines.append(f"   📊 Runs: {task.run_count} | Errors: {task.error_count}")
        lines.append("")
    
    await ctx.send('\n'.join(lines))


@bot.command(name="task-cancel")
async def cancel_task(ctx, task_id: str):
    """Cancel a scheduled task.
    
    Usage: !task-cancel <task_id>
    """
    # Find task by partial ID
    matching_tasks = [t for t in scheduler.list_tasks(ctx.author.id) if t.id.startswith(task_id)]
    
    if not matching_tasks:
        await ctx.send(f"❌ No task found with ID starting with `{task_id}`")
        return
    
    task = matching_tasks[0]
    success = await scheduler.cancel_task(task.id)
    
    if success:
        await ctx.send(f"✅ Cancelled task: **{task.name}**")
    else:
        await ctx.send("❌ Failed to cancel task")


@bot.command(name="task-pause")
async def pause_task(ctx, task_id: str):
    """Pause a scheduled task."""
    matching_tasks = [t for t in scheduler.list_tasks(ctx.author.id) if t.id.startswith(task_id)]
    
    if not matching_tasks:
        await ctx.send(f"❌ No task found with ID starting with `{task_id}`")
        return
    
    task = matching_tasks[0]
    success = await scheduler.disable_task(task.id)
    
    if success:
        await ctx.send(f"⏸️ Paused task: **{task.name}**")
    else:
        await ctx.send("❌ Failed to pause task")


@bot.command(name="task-resume")
async def resume_task(ctx, task_id: str):
    """Resume a paused task."""
    matching_tasks = [t for t in scheduler.list_tasks(ctx.author.id) if t.id.startswith(task_id)]
    
    if not matching_tasks:
        await ctx.send(f"❌ No task found with ID starting with `{task_id}`")
        return
    
    task = matching_tasks[0]
    success = await scheduler.enable_task(task.id)
    
    if success:
        await ctx.send(f"▶️ Resumed task: **{task.name}**")
    else:
        await ctx.send("❌ Failed to resume task")


# ============================================================================
# CONTEXT MONITOR COMMANDS
# ============================================================================

@bot.command(name="context")
async def show_context(ctx):
    """Show current workspace context."""
    await context_monitor.get_context()
    summary = context_monitor.format_context_summary()
    await ctx.send(summary)


@bot.command(name="explain-error")
async def explain_error(ctx):
    """Analyze the last error from terminal."""
    error = await context_monitor.get_last_error()
    
    if error:
        await ctx.send(
            f"🔍 **Last Error Analysis**\n"
            f"```\n{error}\n```\n"
            f"💡 Tip: Use `!research <error>` to find solutions"
        )
    else:
        await ctx.send("✅ No recent errors detected")


@bot.command(name="suggest-next")
async def suggest_next(ctx):
    """Suggest next steps based on current context."""
    context = await context_monitor.get_context()
    
    suggestions = []
    
    if context.git.uncommitted_changes > 0:
        suggestions.append("💾 You have uncommitted changes. Consider: `git add . && git commit`")
    
    if context.terminal.last_command:
        cmd = context.terminal.last_command
        if 'error' in cmd.lower() or 'failed' in cmd.lower():
            suggestions.append("🔍 Last command might have failed. Check with `!explain-error`")
    
    if not context.python.virtual_env:
        suggestions.append("🐍 No virtual environment active. Consider creating one with `python -m venv venv`")
    
    if not suggestions:
        suggestions.append("✅ Everything looks good! Ready to tackle challenges.")
    
    await ctx.send("💡 **Suggestions**\n" + '\n'.join(suggestions))


# ============================================================================
# RESEARCH AGENT COMMANDS
# ============================================================================

@bot.command(name="research")
async def research(ctx, *, query: str):
    """Research a CTF topic.
    
    Usage: !research pickle RCE techniques
    """
    await ctx.send(f"🔍 Researching: **{query}**...")
    
    async with research_agent as agent:
        results = await agent.research(query, max_results=5)
        
        if results:
            formatted = agent.format_results(results)
            # Split if too long
            if len(formatted) > 1900:
                chunks = [formatted[i:i+1900] for i in range(0, len(formatted), 1900)]
                for chunk in chunks:
                    await ctx.send(chunk)
            else:
                await ctx.send(formatted)
        else:
            await ctx.send("❌ No results found. Try different keywords.")


@bot.command(name="suggest-tools")
async def suggest_tools_cmd(ctx, category: str, *keywords):
    """Suggest tools for a challenge category.
    
    Usage: !suggest-tools web
           !suggest-tools crypto rsa
    """
    tools = research_agent.suggest_tools(category, list(keywords) if keywords else None)
    
    if tools:
        formatted = research_agent.format_tool_suggestions(tools[:5])
        await ctx.send(formatted)
    else:
        await ctx.send(f"❌ No tools found for category: {category}")


@bot.command(name="analyze-challenge")
async def analyze_challenge(ctx, *, description: str):
    """Analyze a challenge description.
    
    Usage: !analyze-challenge <paste challenge description>
    """
    analysis = research_agent.analyze_challenge_type(description)
    
    await ctx.send(
        f"🎯 **Challenge Analysis**\n\n"
        f"📂 Category: **{analysis['category'].upper()}**\n"
        f"📊 Confidence: {analysis['confidence']:.0%}\n"
        f"🔑 Keywords: {', '.join(analysis['keywords'])}\n\n"
        f"🛠️ Suggested Tools:\n" + 
        '\n'.join(f"  • {tool}" for tool in analysis['suggested_tools'])
    )


@bot.command(name="find-similar")
async def find_similar(ctx, challenge_name: str, category: str = None):
    """Find similar CTF challenges using GRAPH-BASED similarity.
    
    Usage: !find-similar Antakshari
           !find-similar "Web Challenge" web
    """
    await ctx.send(f"🔍 Using graph neural network similarity for **{challenge_name}**...")
    
    # Use new graph-based similarity
    similar = challenge_graph.find_similar_challenges(challenge_name, top_k=5)
    
    if similar:
        embed = discord.Embed(
            title=f"📊 Similar Challenges to '{challenge_name}'",
            description="Using graph-based ML similarity",
            color=discord.Color.blue()
        )
        
        for i, (challenge, similarity_score) in enumerate(similar, 1):
            techniques_str = ', '.join(list(challenge.techniques)[:3])
            embed.add_field(
                name=f"{i}. {challenge.name} ({similarity_score:.2f} similarity)",
                value=f"**Category:** {challenge.category}\n**Techniques:** {techniques_str}",
                inline=False
            )
        
        await ctx.send(embed=embed)
    else:
        await ctx.send(f"❌ Challenge '{challenge_name}' not found in graph. Use !add-challenge to add it!")


@bot.command(name="add-challenge")
async def add_challenge_cmd(ctx, name: str, category: str, difficulty: str, *, tags_and_techniques: str):
    """Add a challenge to the knowledge graph.
    
    Usage: !add-challenge "Challenge Name" web easy tags:xss,sqli techniques:injection
    """
    # Parse tags and techniques
    tags = []
    techniques = []
    
    parts = tags_and_techniques.split()
    for part in parts:
        if part.startswith('tags:'):
            tags = part.split(':', 1)[1].split(',')
        elif part.startswith('techniques:'):
            techniques = part.split(':', 1)[1].split(',')
    
    challenge_id = challenge_graph.add_challenge(
        name=name,
        category=category,
        tags=tags,
        techniques=techniques,
        difficulty=difficulty
    )
    
    await ctx.send(
        f"✅ Added **{name}** to challenge graph!\n"
        f"🆔 ID: `{challenge_id}`\n"
        f"📂 Category: {category} | Difficulty: {difficulty}\n"
        f"🏷️ Tags: {', '.join(tags)}\n"
        f"🔧 Techniques: {', '.join(techniques)}"
    )


@bot.command(name="recommend-challenges")
async def recommend_challenges_cmd(ctx, *solved_challenges: str):
    """Get ML-powered challenge recommendations based on what you've solved.
    
    Usage: !recommend-challenges "Challenge 1" "Challenge 2"
    """
    if not solved_challenges:
        await ctx.send("❌ Please provide at least one solved challenge name.")
        return
    
    recommendations = challenge_graph.recommend_next_challenges(
        list(solved_challenges),
        difficulty_preference=None
    )
    
    if recommendations:
        embed = discord.Embed(
            title="🎯 Recommended Challenges For You",
            description=f"Based on: {', '.join(solved_challenges)}",
            color=discord.Color.green()
        )
        
        for i, (challenge, score, reason) in enumerate(recommendations[:5], 1):
            embed.add_field(
                name=f"{i}. {challenge.name} (Score: {score:.1f})",
                value=f"**Category:** {challenge.category} | **Difficulty:** {challenge.difficulty}\n**Why:** {reason}",
                inline=False
            )
        
        await ctx.send(embed=embed)
    else:
        await ctx.send("❌ No recommendations found. Add more challenges to the graph!")


@bot.command(name="ml-stats")
async def ml_stats_cmd(ctx):
    """Show machine learning system statistics (ICML-inspired features)."""
    # Get adaptive engine stats
    strategy_stats = adaptive_engine.get_strategy_stats()
    
    # Get few-shot learner stats
    meta_insights = few_shot_learner.get_meta_insights()
    
    # Get graph stats
    graph_stats = challenge_graph.get_stats()
    
    embed = discord.Embed(
        title="🤖 ML System Stats (ICML-Inspired)",
        description="Adaptive learning, few-shot meta-learning, and graph neural networks",
        color=discord.Color.purple()
    )
    
    # Adaptive Response Engine
    best_strategy = strategy_stats['recommended_strategy']
    embed.add_field(
        name="📊 Adaptive Response Engine",
        value=f"**Best Strategy:** {best_strategy}\n" + 
              '\n'.join([
                  f"• {name}: {stats['success_rate']:.1%} success ({stats['total_uses']} uses)"
                  for name, stats in strategy_stats.items() 
                  if name != 'recommended_strategy'
              ]),
        inline=False
    )
    
    # Few-Shot Meta-Learning
    embed.add_field(
        name="🧠 Few-Shot Meta-Learning",
        value=f"**Users Profiled:** {meta_insights['total_users']}\n" +
              f"**Avg Examples/User:** {meta_insights['avg_examples_per_user']:.1f}\n" +
              f"**Style Distribution:** {', '.join(f'{k}:{v}' for k, v in meta_insights['style_distribution'].items())}",
        inline=False
    )
    
    # Knowledge Graph
    embed.add_field(
        name="🕸️ Challenge Knowledge Graph",
        value=f"**Challenges:** {graph_stats['total_challenges']}\n" +
              f"**Connections:** {graph_stats['total_edges']}\n" +
              f"**Avg Degree:** {graph_stats['avg_degree']:.1f}\n" +
              f"**Categories:** {', '.join(f'{k}({v})' for k, v in graph_stats['categories'].items())}",
        inline=False
    )
    
    embed.set_footer(text="Powered by Thompson Sampling, Meta-Learning (MAML), and GNN concepts")
    
    await ctx.send(embed=embed)


@dataclass
class RunConfig:
    max_retries: int = 12
    base_backoff: float = 1.0
    max_backoff: float = 300.0


async def start_bot(token: str, stop_event: asyncio.Event, cfg: RunConfig) -> int:
    """Start the bot, with exponential backoff on failure and graceful shutdown support.

    Returns the last exit code (0 on clean shutdown).
    """
    attempt = 0
    while not stop_event.is_set():
        try:
            logger.info("starting_bot", extra={"attempt": attempt})
            # Use the coroutine-based API so we can control shutdown
            await bot.start(token)
            logger.info("bot_exit_clean")
            return 0
        except asyncio.CancelledError:
            logger.info("bot_cancelled")
            break
        except Exception:
            attempt += 1
            logger.exception("bot_crashed", extra={"attempt": attempt})
            if attempt >= cfg.max_retries:
                logger.error("max_retries_exceeded", extra={"attempts": attempt})
                return 2
            backoff = min(cfg.base_backoff * (2 ** (attempt - 1)), cfg.max_backoff)
            jitter = backoff * 0.1
            delay = backoff + (jitter * (2 * (os.urandom(1)[0] / 255.0) - 1))
            logger.info("restarting_after_backoff", extra={"delay": delay})
            try:
                await asyncio.wait_for(stop_event.wait(), timeout=delay)
            except asyncio.TimeoutError:
                continue
    return 0


def _install_signal_handlers(
    loop: asyncio.AbstractEventLoop, stop_event: asyncio.Event
):
    def _signal_handler(signame):
        logger.info("received_signal", extra={"signal": signame})
        stop_event.set()

    for signame in ("SIGINT", "SIGTERM"):
        try:
            loop.add_signal_handler(
                getattr(signal, signame), lambda s=signame: _signal_handler(s)
            )
        except NotImplementedError:
            # add_signal_handler may not be implemented on Windows event loop
            signal.signal(
                getattr(signal, signame),
                lambda sig, frame, s=signame: _signal_handler(s),
            )


async def main() -> int:
    cfg = RunConfig()
    stop_event = asyncio.Event()
    loop = asyncio.get_running_loop()
    _install_signal_handlers(loop, stop_event)

    exit_code = await start_bot(TOKEN, stop_event, cfg)
    try:
        await bot.close()
    except Exception:
        logger.exception("error_closing_bot")
    return exit_code


if __name__ == "__main__":
    # Run the async main loop. Using asyncio.run gives us a clean event loop lifecycle.
    try:
        code = asyncio.run(main())
        sys.exit(code)
    except KeyboardInterrupt:
        logger.info("keyboard_interrupt_exit")
        sys.exit(0)
