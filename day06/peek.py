"""Day 6 helper: see, step by step, how the policy bot works.
Ready-made: you don't need to edit this file.

Run from the course folder:
    python day06/peek.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import ROOT, full_cost, get_client
from day06.policy_bot import DOCS, RULES, answer_from_policies


def pause(msg="Press Enter to continue..."):
    input(f"\n{msg}")


files = sorted((ROOT / "data" / "policies").glob("*.txt"))
print("=" * 64)
print("STEP 1. The documents")
print("=" * 64)
print(f"There are {len(files)} policy files in data/policies/:")
for f in files:
    print("   -", f.name)
print("\n(The same policies, nicely formatted for reading, are in data/Acme_Policy_Handbook.pdf)")
pause()

print("=" * 64)
print("STEP 2. How the bot packs them for Claude")
print("=" * 64)
print("load_docs() wraps each file in <doc> tags with its name. Here are the first 600 characters:\n")
print(DOCS[:600] + "\n   ... (and so on for every file)")
print(f"\nAll documents together: about {len(DOCS) // 4} tokens.")
pause()

print("=" * 64)
print("STEP 3. The rules (part 1 of the system prompt)")
print("=" * 64)
print(RULES)
print("\nThe system prompt = these RULES + all the DOCS. Claude reads both before every question.")
pause()

client = get_client()
question = "How many days do I have to appeal a denied claim?"
print("=" * 64)
print("STEP 4. Ask a question that IS in the documents")
print("=" * 64)
print("Q:", question)
answer, usage = answer_from_policies(question, client=client)
print("A:", answer)
print("\nCheck it yourself: open data/policies/appeals.txt and find the number of days.")
pause()

question = "Does Acme cover dental implants?"
print("=" * 64)
print("STEP 5. Ask a question that is NOT in the documents")
print("=" * 64)
print("Q:", question)
answer, usage = answer_from_policies(question, client=client)
print("A:", answer)
print("\nNo policy mentions dental implants, so a good bot says it doesn't know instead of guessing.")
pause()

print("=" * 64)
print("STEP 6. What each call costs (look at the token counts)")
print("=" * 64)
for i in (1, 2):
    _, usage = answer_from_policies("What is the late fee?", client=client)
    cached = getattr(usage, "cache_read_input_tokens", 0) or 0
    print(f"Call {i}: input tokens {usage.input_tokens:>5}   cache-read tokens {cached:>5}   "
          f"cost ${full_cost(usage):.6f}")
print("\nIf cache-read tokens are 0 on call 2, caching isn't switched on yet. That's your task today!")
