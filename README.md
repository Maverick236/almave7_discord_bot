# Simple Discord Bot (Python)

This repository contains a small Discord bot scaffold written in Python using discord.py.

Files created
- `bot.py` — main bot script. Loads `DISCORD_TOKEN` from environment and provides `!ping` and `!echo` commands.
- `requirements.txt` — dependencies.
- `.env.example` — example environment file.

Quick start

1. Copy `.env.example` to `.env` and put your bot token there:

   DISCORD_TOKEN=your_token_here

2. Create a virtual environment and install dependencies (PowerShell):

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1; python -m pip install -r requirements.txt
```

3. Run the bot (while the venv is activated):

```powershell
python bot.py
```

Owner protection (optional)
 - The repository supports an optional owner-lock that prevents others from running the project.
 - Generate a secure owner key and store it privately (do NOT commit the key):
    ```powershell
    python .\scripts\generate_owner_key.py
    ```
 - The script writes a SHA-256 fingerprint into `.owner_fingerprint` in the repo.
 - Keep the generated `OWNER_KEY` secret and make it available to your account when running the bot:
    - Store in your PowerShell profile file `~/.almave7_owner_key` (one-line file) or set an environment variable:
       ```powershell
       setx OWNER_KEY "<the-key>"
       ```
 - When `.owner_fingerprint` exists, `bot.py` will refuse to run unless the provided `OWNER_KEY` matches the fingerprint.
 - This keeps the secret off the repository while allowing you (the owner) to run the project locally.

Alternative: secure `.env` helper

If you prefer to paste the token into a hidden prompt (recommended to avoid accidental terminal history), run the bundled helper:

```powershell
python create_env.py
```

This will create (or overwrite) `.env` after prompting you for the token; it will not echo the token to the terminal.

Notes
- The bot uses a simple prefix `!` for commands. Add your own commands or convert to slash (app) commands if you prefer.
- Keep your token secret. Do not commit a `.env` with the real token.

OBS Integration
-----------------

This bot provides an `!obs <message>` command that will send text to an OBS text source
using the companion `obs-websocket-kw-args` writer. To control who can use the command,
the bot supports several permission methods:

- `OBS_OWNER_ID` (env): set this to a Discord user ID to allow that user to use `!obs`.
- `OBS_ALLOWED_ROLE` (env, default `OBS Controller`): a role name; users with this role
   can use `!obs`.
- Server admins or users with the `Manage Server` permission are also allowed.

Examples (in your `.env`):

```
DISCORD_TOKEN=your_token_here
OBS_OWNER_ID=123456789012345678
OBS_ALLOWED_ROLE=OBS Controller
```

If you keep the `obs-websocket-kw-args` repo next to this project in the workspace, the
bot will automatically import the local writer. Otherwise install the writer as a package
or configure the OBS writer in a deployable way.

Commands & Usage
---------------

Core commands added in this project:

- `!obs <message>` — Send `<message>` to the configured OBS text source. Permission required (see below).
- `!set-obs-role <role name>` — (Server admins) Persist the per-guild role name allowed to use `!obs`.
- `!show-obs-role` — Show the configured per-guild OBS role (falls back to `OBS_ALLOWED_ROLE`).
- `!clear-obs-role` — (Server admins) Clear the per-guild OBS role and revert to env/default.

Permission rules for `!obs` (in precedence order):

1. If `OBS_OWNER_ID` (env) equals the invoking user's ID => allowed.
2. If the user has server `Administrator` or `Manage Server` permission => allowed.
3. If a guild-specific role is set via `!set-obs-role` and the user has that role => allowed.
4. Otherwise, if the user has the role name in env `OBS_ALLOWED_ROLE` (default `OBS Controller`) => allowed.

Running locally (quick)
-----------------------

1. Copy `.env.example` to `.env` and set `DISCORD_TOKEN` and optionally `OBS_OWNER_ID` / `OBS_ALLOWED_ROLE`.

2. Create a venv and install test deps:

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install pytest pytest-asyncio
```

3. Run the bot (after activating venv):

```bash
python bot.py
```

Running tests
-------------

Run the unit tests added for OBS integration:

```bash
. .venv/bin/activate
python -m pytest tests -q
```

Notes
-----
- The bot auto-imports the local `obs-websocket-kw-args/src` when present in the workspace root.
- For deployment, prefer Docker or a process manager and ensure the `.env` contains secure tokens.
