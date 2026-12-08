"""Day 2 task: a terminal chatbot with a role, memory and live (streaming) answers.

Fill in each TODO, then run:
    python day02/chatbot.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import get_client, text_of
from config import MODEL
from day01.ask import cost

DEFAULT_SYSTEM = """You are Acme Health's benefits support assistant.
Tone: Calm, concise, and professional.
Rules:
1. Never give medical advice, diagnoses, or treatment recommendations.
2. Only answer questions about health insurance coverage, claims, deductibles, copays, premiums, and ID cards.
3. Keep every response under 80 words.
4. If a user asks for clinical guidance, tell them to contact a licensed doctor or call nurse triage."""

AUDITOR_SYSTEM = """You are Acme Health's strict claims auditor.
Tone: Direct, analytical, and uncompromising on policy compliance.
Rules:
1. Never give medical advice, diagnoses, or treatment recommendations.
2. Focus strictly on claim eligibility, documentation, coding accuracy, and coverage rules.
3. Keep every response under 80 words.
4. If a user asks for clinical guidance, tell them to contact a licensed doctor or call nurse triage."""

# TODO 1: write your system prompt: a role, a tone and at least 3 rules.
SYSTEM = DEFAULT_SYSTEM


def chat_turn(client, history, user_text, model=MODEL):
    """Add the user's message to history, stream Claude's reply, add the reply to history.
    Return the reply text and the usage."""
    history.append({"role": "user", "content": user_text})
    with client.messages.stream(
        model=model,
        max_tokens=500,
        system=SYSTEM,
        messages=history,
    ) as stream:
        print("Bot: ", end="")
        for piece in stream.text_stream:
            print(piece, end="", flush=True)
        final = stream.get_final_message()
    print()
    text = text_of(final)
    history.append({"role": "assistant", "content": text})
    return text, final.usage


def main():
    global SYSTEM
    client = get_client()
    history = []
    total = 0.0
    print("Acme Helpdesk Bot. Type /persona to switch roles, /reset to start over, /cost to see the cost, quit to exit.")
    while True:
        user_text = input("You: ").strip()
        if not user_text:
            continue
        if user_text == "quit":
            break
        if user_text == "/persona":
            if SYSTEM == AUDITOR_SYSTEM:
                SYSTEM = DEFAULT_SYSTEM
                print("Switched persona to: Benefits Support Assistant.")
            else:
                SYSTEM = AUDITOR_SYSTEM
                print("Switched persona to: Strict Claims Auditor.")
            continue
        if user_text == "/reset":
            history.clear()
            print("Chat cleared.")
            continue
        if user_text == "/cost":
            print(f"Total so far: ${total:.6f}")
            continue
        text, usage = chat_turn(client, history, user_text)
        total += cost(usage)


if __name__ == "__main__":
    main()