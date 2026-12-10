"""Day 3 task: sort support tickets into categories, and score your prompt.

Run:
    python day03/classify.py                                   (scores prompts/classify_first.txt)
    python day03/classify.py prompts/classify_best.txt         (scores your improved prompt)
"""
import csv
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import ROOT, get_client, text_of
from config import MODEL

CATEGORIES = ["CLAIMS", "BENEFITS", "BILLING", "ID_CARD", "OTHER"]


def classify(ticket, prompt_file="prompts/classify_best.txt", model=MODEL, client=None):
    """Return the category Claude picks for one ticket, and the usage."""
    client = client or get_client()
    template = (ROOT / prompt_file).read_text(encoding="utf-8")
    # TODO 1: put the ticket into the template with template.format(ticket=ticket),
    #             send it to Claude (max_tokens=1000), and set `answer` to text_of(reply)
    prompt = template.format(ticket=ticket)
    reply = client.messages.create(
        model=model,
        max_tokens=1000,
        messages=[
            {"role": "user", "content": prompt},
        ],
    )
    answer = text_of(reply)
    label = answer.strip().upper()
    # Keep only a valid category, in case Claude added extra words.
    for c in CATEGORIES:
        if c in label:
            return c, reply.usage
    return label, reply.usage


def score(prompt_file, data_file="data/tickets.csv", model=MODEL):
    """Classify every ticket in data_file, print PASS/FAIL for each, return the number correct."""
    client = get_client()
    rows = list(csv.DictReader(open(ROOT / data_file, encoding="utf-8")))
    correct = 0
    for row in rows:
        label, _ = classify(row["ticket"], prompt_file, model, client)
        ok = label == row["label"]
        correct += ok
        print("PASS" if ok else "FAIL", f"{label:<9} expected {row['label']:<9}", row["ticket"][:55])
    print(f"\nScore: {correct}/{len(rows)}")
    return correct


if __name__ == "__main__":
    prompt_file = sys.argv[1] if len(sys.argv) > 1 else "prompts/classify_first.txt"
    print("Scoring", prompt_file, "\n")
    score(prompt_file)