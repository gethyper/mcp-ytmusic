"""Auth setup and YTMusic client factory."""

import json
from pathlib import Path

from ytmusicapi import YTMusic, setup

CONFIG_DIR = Path.home() / ".config" / "ytmusic-mcp"
BROWSER_JSON = CONFIG_DIR / "browser.json"


def ensure_config_dir() -> Path:
    """Create config directory if it doesn't exist."""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    return CONFIG_DIR


def is_authenticated() -> bool:
    """Check if browser auth file exists."""
    return BROWSER_JSON.exists()


def get_client() -> YTMusic:
    """Create an authenticated YTMusic client."""
    if not is_authenticated():
        raise RuntimeError(
            f"Not authenticated. Run 'ytmusic-mcp auth' first.\n"
            f"Expected auth file: {BROWSER_JSON}"
        )
    return YTMusic(str(BROWSER_JSON))


def setup_auth(headers_raw: str | None = None) -> Path:
    """Run browser auth setup.

    If headers_raw is provided, uses them directly.
    Otherwise prompts the user interactively.
    """
    ensure_config_dir()
    setup(filepath=str(BROWSER_JSON), headers_raw=headers_raw)
    return BROWSER_JSON


def auth_status() -> dict:
    """Return auth status info."""
    info = {
        "config_dir": str(CONFIG_DIR),
        "auth_file": str(BROWSER_JSON),
        "authenticated": is_authenticated(),
    }
    if is_authenticated():
        try:
            yt = get_client()
            # Try a simple operation to verify the auth works
            account = yt.get_account_info()
            info["account_name"] = account.get("accountName", "unknown")
            info["channel_handle"] = account.get("channelHandle", "unknown")
            info["valid"] = True
        except Exception as e:
            info["valid"] = False
            info["error"] = str(e)
    return info
