"""Day 10 capstone: the full Acme Helpdesk Bot.

Run in the terminal:
    python day10/helpdesk.py
Or as a web app:
    streamlit run day10/app.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import get_client
from day03.classify import classify
from day06.policy_bot import answer_from_policies
from day07.helpdesk_tools import ask_yes_no, run_with_tools


def handle(message, approve=ask_yes_no, client=None):
    """Decide what to do with one member message and return the bot's answer."""
    client = client or get_client()
    category, _ = classify(message, client=client)                 # Day 3
    # TODO 1: route the message:
    #     - CLAIMS and ID_CARD  -> return run_with_tools(message, approve=approve, client=client)   (Day 7)
    #     - everything else     -> answer, _ = answer_from_policies(message, client=client); return answer  (Day 6)
    raise NotImplementedError("Finish TODO 1")


def route_name(message, client=None):
    """Which path a message takes (used by check.py)."""
    category, _ = classify(message, client=client)
    return "tools" if category in ("CLAIMS", "ID_CARD") else "policies"


if __name__ == "__main__":
    print("Acme Helpdesk Bot (capstone). Type quit to exit.")
    client = get_client()
    while True:
        message = input("\nYou: ").strip()
        if message == "quit":
            break
        if message:
            print("Bot:", handle(message, client=client))
