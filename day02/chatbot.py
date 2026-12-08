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

# TODO 1: write your system prompt: a role, a tone and at least 3 rules.
SYSTEM = """TODO: replace this line with your system prompt."""


def chat_turn(client, history, user_text, model=MODEL):
    """Add the user's message to history, stream Claude's reply, add the reply to history.
    Return the reply text and the usage."""
    history.append({"role": "user", "content": user_text})
    # TODO 2: stream the reply (see "Build it with me"):
    #   - use client.messages.stream(model=model, max_tokens=500, system=SYSTEM, messages=history)
    #   - print each piece of stream.text_stream as it arrives (end="", flush=True)
    #   - after the loop: final = stream.get_final_message() and text = text_of(final)
    #   - add {"role": "assistant", "content": text} to history
    #   - return text, final.usage
    raise NotImplementedError("Finish TODO 2")


def main():
    client = get_client()
    history = []
    total = 0.0
    print("Acme Helpdesk Bot. Type /reset to start over, /cost to see the cost, quit to exit.")
    while True:
        user_text = input("You: ").strip()
        if not user_text:
            continue
        if user_text == "quit":
            break
        if user_text == "/reset":
            # TODO 3: clear the history, print "Chat cleared.", then `continue`
            continue  # replace this line with your code
        if user_text == "/cost":
            # TODO 4: print the total cost so far, e.g. f"Total so far: ${total:.6f}", then `continue`
            continue  # replace this line with your code
        text, usage = chat_turn(client, history, user_text)
        total += cost(usage)


if __name__ == "__main__":
    main()
