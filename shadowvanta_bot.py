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

from app.libs.personality import PersonalityEngine, SHADOWVANTA_PERSONALITY


# Load ShadowVanta's environment
load_dotenv(".env.shadowvanta")
TOKEN = os.getenv("DISCORD_TOKEN")

if not TOKEN:
    print("ERROR: DISCORD_TOKEN not set in .env.shadowvanta")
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
    if not any(isinstance(h, logging.StreamHandler) for h in root.handlers):
        root.addHandler(handler)


configure_logging()
logger = logging.getLogger(__name__)


intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

# Initialize ShadowVanta's personality
shadow_engine = PersonalityEngine(SHADOWVANTA_PERSONALITY)


@bot.event
async def on_ready():
    logger.info("shadow_ready", extra={"user": str(bot.user)})
    await bot.change_presence(
        activity=discord.Activity(
            type=discord.ActivityType.watching, 
            name="from the shadows 🌑"
        ),
        status=discord.Status.idle  # Always appear idle/away
    )


@bot.event
async def on_message(message):
    """Handle all incoming messages for conversational AI."""
    
    if message.author == bot.user:
        return
    
    # Ignore messages from other bots to prevent bot-to-bot spam
    if message.author.bot:
        return
    
    await bot.process_commands(message)
    
    if message.content.startswith("!"):
        return
    
    is_mentioned = bot.user.mentioned_in(message)
    
    channel_activity = 0
    try:
        async for _ in message.channel.history(limit=10):
            channel_activity += 1
    except Exception:
        pass
    
    should_respond = shadow_engine.should_respond(
        message.content, 
        is_mentioned, 
        channel_activity,
        user_id=message.author.id,
        is_bot=message.author.bot
    )
    
    if should_respond:
        shadow_engine.update_memory(message.author.id, message.content)
        
        response = shadow_engine.generate_response(
            message.content,
            message.author.display_name,
            is_mentioned,
            context=message.content
        )
        
        if response:
            async with message.channel.typing():
                await asyncio.sleep(random.uniform(2.0, 3.0))  # Shadow responds slowly
                await message.channel.send(response)
                logger.info("shadow_response_sent", extra={"user": message.author.name})


@bot.event
async def on_member_join(member):
    """Silently observe new members."""
    welcome_channels = [
        ch for ch in member.guild.text_channels 
        if any(name in ch.name.lower() for name in ["general", "welcome", "lobby"])
    ]
    
    if welcome_channels:
        channel = welcome_channels[0]
        welcome_msg = shadow_engine.greet_new_member(member.display_name)
        await channel.send(welcome_msg)


@bot.command(name="ping")
async def ping(ctx):
    """Check if Shadow is watching."""
    await ctx.send(f"🌑 ...{round(bot.latency * 1000)}ms...")


@bot.command(name="observe")
async def observe(ctx):
    """Get Shadow's observations about the server."""
    observations = [
        "*observes silently from the corner* 👁️",
        "The patterns are becoming clear... 🌑",
        "*notes another piece of the puzzle* 🕶️",
        "Everything is being watched... 🥷",
        "*fades back into the shadows* ...",
        "I see more than you think... 👁️",
    ]
    await ctx.send(random.choice(observations))


@bot.command(name="stealth")
async def stealth(ctx):
    """Get stealth tips from Shadow."""
    tips = [
        "Silence is your greatest weapon. 🤫",
        "Observe before acting. Knowledge is power. 👁️",
        "The best infiltrators are never seen. 🌑",
        "Patience. Wait for the right moment. ⏳",
        "Leave no trace. Digital or physical. 🥷",
        "Trust the shadows. They reveal what light hides. 🕶️",
    ]
    await ctx.send(random.choice(tips))


@dataclass
class RunConfig:
    max_retries: int = 10
    base_backoff: float = 1.0
    max_backoff: float = 300.0


async def start_bot(token: str, stop_event: asyncio.Event, cfg: RunConfig) -> int:
    attempt = 0
    while not stop_event.is_set():
        try:
            logger.info("starting_shadow", extra={"attempt": attempt})
            await bot.start(token)
            logger.info("shadow_exit_clean")
            return 0
        except asyncio.CancelledError:
            logger.info("shadow_cancelled")
            break
        except Exception:
            attempt += 1
            logger.exception("shadow_crashed", extra={"attempt": attempt})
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


def _install_signal_handlers(loop: asyncio.AbstractEventLoop, stop_event: asyncio.Event):
    def _signal_handler(signame):
        logger.info("received_signal", extra={"signal": signame})
        stop_event.set()

    for signame in ("SIGINT", "SIGTERM"):
        try:
            loop.add_signal_handler(
                getattr(signal, signame), lambda s=signame: _signal_handler(s)
            )
        except NotImplementedError:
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
        logger.exception("error_closing_shadow")
    return exit_code


if __name__ == "__main__":
    try:
        code = asyncio.run(main())
        sys.exit(code)
    except KeyboardInterrupt:
        logger.info("shadow_keyboard_interrupt")
        sys.exit(0)
