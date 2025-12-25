"""
Minimal stub of the stdlib `audioop` module to allow importing discord.py
on Python builds that lack the C extension (Windows store builds, etc.).

This stub only provides function names with safe fallbacks that raise
clear errors if voice/audio functionality is actually used. It is intended
as a temporary, local workaround for projects that don't use voice features.

If you need voice support, install a CPython distribution that includes
`audioop` (download from python.org) or build the extension for your
environment.
"""


def _not_available(*args, **kwargs):
    raise RuntimeError(
        "audioop module is not available in this Python build. Voice/audio "
        "features are disabled. Install an official CPython build or add a "
        "proper audioop implementation to enable audio features."
    )


# Common audioop functions used by libraries. They raise a clear error if
# called so the import succeeds but usage fails fast and clearly.
def mul(*args, **kwargs):
    return _not_available()


def rms(*args, **kwargs):
    return _not_available()


def add(*args, **kwargs):
    return _not_available()


def tomono(*args, **kwargs):
    return _not_available()


def lin2lin(*args, **kwargs):
    return _not_available()


def findfactor(*args, **kwargs):
    return _not_available()


def max(*args, **kwargs):
    # Provide a safe fallback name in case modules reference audioop.max
    return _not_available()
