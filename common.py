"""Shared helpers used by every day. You don't need to edit this file."""
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent          # the course folder
load_dotenv(ROOT / ".env")                       # loads ANTHROPIC_API_KEY from .env

from config import MODEL, PRICES  # noqa: E402


_banner_shown = False


def is_practice_mode():
    """True when there is no API key in .env: the course then runs on the offline practice client."""
    return not os.getenv("ANTHROPIC_API_KEY", "").strip()


def get_client():
    """Return a Claude client.

    - API key in .env  -> the real Claude (LIVE mode).
    - No API key       -> Klymb's free offline practice client (PRACTICE mode).
    Your code works the same way with both.
    """
    global _banner_shown
    if is_practice_mode():
        from klymb_practice import PracticeClient
        if not _banner_shown:
            print("[Practice mode: answers come from Klymb's offline simulator, not real Claude. "
                  "Add an API key to .env to switch to real Claude.]\n")
            _banner_shown = True
        return PracticeClient()
    try:
        from anthropic import Anthropic
    except ImportError:
        sys.exit("The anthropic library is not installed. Activate your .venv and run: "
                 "pip install -r requirements.txt")
    return Anthropic(max_retries=3)


def text_of(reply):
    """Join the text blocks of a reply. Skips thinking and tool blocks."""
    return "".join(b.text for b in reply.content if b.type == "text").strip()


def full_cost(usage, model=MODEL):
    """Cost of one call in dollars, including prompt-cache tokens (used from Day 6)."""
    p = PRICES[model]
    return (
        usage.input_tokens * p["input"]
        + usage.output_tokens * p["output"]
        + (getattr(usage, "cache_creation_input_tokens", 0) or 0) * p["cache_write"]
        + (getattr(usage, "cache_read_input_tokens", 0) or 0) * p["cache_read"]
    ) / 1_000_000


def same_text(a, b):
    """Case-insensitive 'does a contain b', treating curly quotes as straight ones."""
    def norm(s):
        return (s or "").lower().replace("’", "'").replace("‘", "'")
    return norm(b) in norm(a)
