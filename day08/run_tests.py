"""Day 8 task: test your bot on many questions and compare two models.

Run:
    python day08/run_tests.py                       (tests on Haiku)
    python day08/run_tests.py claude-sonnet-5-5     (tests on Sonnet)
"""
import csv
import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import ROOT, full_cost, get_client, same_text
from config import MODEL
from day03.classify import classify
from day06.policy_bot import answer_from_policies


def ask_bot(kind, question, model, client):
    """Send a test to the right part of the bot. Return the answer and the usage."""
    if kind == "ticket":
        return classify(question, model=model, client=client)
    return answer_from_policies(question, model=model, client=client)


def run_tests(model=MODEL, data_file="data/tests.csv"):
    """Run every test. Return (passed, total, cost_in_dollars, seconds)."""
    client = get_client()
    rows = list(csv.DictReader(open(ROOT / data_file, encoding="utf-8")))
    passed, cost = 0, 0.0
    start = time.time()
    for row in rows:
        answer, usage = ask_bot(row["kind"], row["question"], model, client)
        # TODO 1: add this call's cost to `cost` using full_cost(usage, model),
        #             and set ok = same_text(answer, row["expected"])
        ok = False  # replace this line
        passed += ok
        print("PASS" if ok else "FAIL", row["question"][:60])
    seconds = time.time() - start
    print(f"\n{model}: {passed}/{len(rows)} passed, cost ${cost:.4f}, {seconds:.1f} seconds")
    return passed, len(rows), cost, seconds


if __name__ == "__main__":
    run_tests(sys.argv[1] if len(sys.argv) > 1 else MODEL)
