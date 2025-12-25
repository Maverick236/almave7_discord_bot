"""
Generate a secure OWNER_KEY and write its SHA-256 fingerprint into
`.owner_fingerprint` in the project root. Keep the generated key secret.

Usage:
    python scripts/generate_owner_key.py

The script will print the OWNER_KEY. Save it in a secure place (e.g., a password
manager) or write it to your user key file (~/.almave7_owner_key) and export it
as an environment variable when running the bot:

    setx OWNER_KEY "<the-key>"  # Windows, or use $Env:OWNER_KEY in PowerShell session

Keep the OWNER_KEY private; do not commit it into the repository.
"""

import secrets
import hashlib
from pathlib import Path

KEY_BYTES = 32
PROJECT_ROOT = Path(__file__).resolve().parents[1]
FINGERPRINT_FILE = PROJECT_ROOT / ".owner_fingerprint"


def main() -> None:
    owner_key = secrets.token_urlsafe(KEY_BYTES)
    fingerprint = hashlib.sha256(owner_key.encode("utf-8")).hexdigest()
    # Write fingerprint to repo file (overwrites if present)
    FINGERPRINT_FILE.write_text(fingerprint)
    print("OWNER_KEY (keep this secret):\n")
    print(owner_key)
    print()
    print("Fingerprint written to: ", str(FINGERPRINT_FILE))
    print(
        "Store OWNER_KEY securely. Example: write to ~/.almave7_owner_key or "
        "set env var OWNER_KEY"
    )


if __name__ == "__main__":
    main()
