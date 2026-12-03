"""Runtime configuration; secrets are included in the protected qcore package."""
import os

try:
    from .private_secrets import (
        BOT_TOKEN as _BOT_TOKEN,
        LOG_BOT_TOKEN as _LOG_BOT_TOKEN,
        LOG_TARGET_ID as _LOG_TARGET_ID,
        ALLOWED_USER_IDS as _ALLOWED_USER_IDS,
    )
except Exception:
    _BOT_TOKEN = ""
    _LOG_BOT_TOKEN = ""
    _LOG_TARGET_ID = 0
    _ALLOWED_USER_IDS = []

BOT_TOKEN = os.environ.get("BOT_TOKEN") or _BOT_TOKEN
LOG_BOT_TOKEN = os.environ.get("LOG_BOT_TOKEN") or _LOG_BOT_TOKEN
LOG_TARGET_ID = int(os.environ.get("LOG_TARGET_ID", str(_LOG_TARGET_ID)))
ALLOWED_USER_IDS = list(_ALLOWED_USER_IDS)
