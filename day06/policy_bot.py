"""Day 6 task: a bot that answers only from Acme's policy documents, with prompt caching.

Run:
    python day06/policy_bot.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import ROOT, full_cost, get_client, text_of
from config import MODEL

RULES = ("You are Acme Health's helpdesk assistant. Answer only from the documents below. "
         "End every answer with 'Source: <document name>'. "
         "If the answer is not in the documents, reply exactly: I don't know. "
         "Please contact member services on 1-800-555-0199.")


def load_docs():
    """Read every policy file and wrap each one in <doc name="..."> tags."""
    parts = []
    for p in sorted((ROOT / "data" / "policies").glob("*.txt")):
        parts.append(f'<doc name="{p.name}">\n{p.read_text(encoding="utf-8")}\n</doc>')
    return "\n".join(parts)


DOCS = load_docs()


def answer_from_policies(question, model=MODEL, client=None, use_cache=True):
    """Answer one question from the policies. Return the answer text and the usage."""
    client = client or get_client()
    # TODO 1: build `system` as a LIST of two text blocks:
    #     1) {"type": "text", "text": RULES}
    #     2) {"type": "text", "text": DOCS, "cache_control": {"type": "ephemeral"}}
    #     (if use_cache is False, leave out the cache_control part)
    system = RULES + "\n\n" + DOCS  # works, but no caching yet: replace with the two-block list
    reply = client.messages.create(
        model=model,
        max_tokens=500,
        system=system,
        messages=[{"role": "user", "content": question}],
    )
    return text_of(reply), reply.usage


def main():
    client = get_client()
    questions = (ROOT / "data" / "policy_questions.txt").read_text(encoding="utf-8").splitlines()
    for use_cache in (False, True):
        total = 0.0
        print(f"\n===== Caching {'ON' if use_cache else 'OFF'} =====\n")
        for q in questions:
            if not q.strip():
                continue
            answer, usage = answer_from_policies(q, client=client, use_cache=use_cache)
            total += full_cost(usage)
            cached = getattr(usage, "cache_read_input_tokens", 0) or 0
            print(f"Q: {q}\nA: {answer}\n   cache-read tokens: {cached}  cost: ${full_cost(usage):.6f}\n")
        print(f"Total cost with caching {'ON' if use_cache else 'OFF'}: ${total:.6f}")


if __name__ == "__main__":
    main()
