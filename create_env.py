"""Small helper to create a local `.env` securely by prompting for the token.

Run this script locally and paste your token when prompted. It writes `.env`
in the project root and will not print the token to the console after input.

Usage (PowerShell):
    python create_env.py

After creating `.env`, run `python bot.py` as usual.
"""

import getpass
from pathlib import Path

env_path = Path(__file__).parent / ".env"

if env_path.exists():
    ans = (
        input(f".env already exists at {env_path}. Overwrite? [y/N]: ").strip().lower()
    )
    if ans != "y":
        print("Aborting — .env left unchanged.")
        raise SystemExit(0)

try:
    # Use getpass to avoid echoing the token on the terminal
    token = getpass.getpass("Paste your DISCORD_TOKEN (input hidden): ")
except Exception as e:
    print("Error reading token:", e)
    raise

if not token:
    print("No token provided — aborting.")
    raise SystemExit(1)

content = f"DISCORD_TOKEN={token}\n"

env_path.write_text(content)
print(f"Wrote .env to {env_path} — keep this file private and add it to .gitignore.")
