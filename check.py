"""Klymb course checker. Run from the course folder:

    python check.py day0      (or day1, day2 ... day10)

It prints PASS or FAIL for each item, with a hint when something fails.
Most checks make a few real calls to Claude, so each run costs a fraction of a cent.
"""
import csv
import importlib
import json
import os
import re
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

GREEN, RED, RESET = "\033[92m", "\033[91m", "\033[0m"
if os.name == "nt" and not os.environ.get("WT_SESSION"):
    GREEN = RED = RESET = ""            # plain output on old Windows terminals

results = []


def report(name, ok, hint=""):
    results.append(ok)
    tag = f"{GREEN}PASS{RESET}" if ok else f"{RED}FAIL{RESET}"
    print(f"  {tag}  {name}" + ("" if ok or not hint else f"\n        -> {hint}"))


def run(name, fn, hint=""):
    """Run one check. Any error counts as a FAIL and shows a short reason."""
    try:
        ok = bool(fn())
        report(name, ok, hint)
    except NotImplementedError as e:
        report(name, False, f"{e} - fill in that TODO, then run the check again.")
    except SystemExit as e:
        report(name, False, str(e))
    except Exception as e:  # noqa: BLE001
        last = traceback.extract_tb(e.__traceback__)[-1]
        where = f"{Path(last.filename).name} line {last.lineno}"
        report(name, False, f"{type(e).__name__}: {e} ({where})")


def todos_done(rel_path):
    text = (ROOT / rel_path).read_text(encoding="utf-8")
    return "NotImplementedError(\"Finish TODO" not in text and "replace this line" not in text


def rows(rel_path):
    path = ROOT / rel_path
    if not path.exists():
        return []
    return list(csv.DictReader(open(path, encoding="utf-8")))


def client():
    from common import get_client
    return get_client()


class FakeUsage:
    def __init__(self, i, o):
        self.input_tokens, self.output_tokens = i, o
        self.cache_creation_input_tokens = self.cache_read_input_tokens = 0


# ------------------------------------------------------------------ Day 0
def day0():
    run("Python 3.11 or newer", lambda: sys.version_info >= (3, 11),
        "Install Python 3.11+ and create your .venv with it.")
    for lib in ["anthropic", "dotenv", "pydantic", "streamlit"]:
        run(f"library installed: {lib}", lambda lib=lib: importlib.import_module(lib),
            "Activate .venv, then run: pip install -r requirements.txt")
    from common import is_practice_mode
    if is_practice_mode():
        print("  INFO  No API key found, so you're in PRACTICE mode (free, offline simulator).")
        print("        That's fine for Days 1-7. To use real Claude later, add your key to .env (see Day 0).\n")
    else:
        def key_ok():
            from dotenv import dotenv_values
            key = (dotenv_values(ROOT / ".env").get("ANTHROPIC_API_KEY") or "").strip()
            return key.startswith("sk-ant-")
        run("API key in .env looks right", key_ok,
            "Paste your key after ANTHROPIC_API_KEY= with no spaces or quotes. Keys start with sk-ant-")

    def ping():
        from common import text_of
        r = client().messages.create(model="claude-haiku-5-5", max_tokens=50,
                                     messages=[{"role": "user", "content": "Reply with OK"}])
        return r.stop_reason is not None
    run("a test call works", ping,
        "401 = wrong key. 'credit balance' = add credit in the Console. Otherwise check your internet.")


# ------------------------------------------------------------------ Day 1
def no_secrets():
    for p in ROOT.rglob("*"):
        if (p.is_file() and p.name != ".env" and ".venv" not in p.parts
                and p.suffix in {".py", ".md", ".txt", ".csv", ".json"}):
            if re.search(r"sk-ant-[A-Za-z0-9_-]{10,}", p.read_text(encoding="utf-8", errors="ignore")):
                print(f"        found a key in {p.relative_to(ROOT)}")
                return False
    return True


def day1():
    run("TODOs finished in day01/ask.py", lambda: todos_done("day01/ask.py"))
    from config import PRICES
    from day01.ask import ask, cost
    p = PRICES["claude-haiku-5-5"]
    expected = (1000 * p["input"] + 2000 * p["output"]) / 1_000_000
    run("cost() is correct", lambda: abs(cost(FakeUsage(1000, 2000)) - expected) < 1e-9,
        "cost = (input_tokens x input price + output_tokens x output price) / 1,000,000")
    run("ask() gets an answer from Claude",
        lambda: "PONG" in ask("Reply with exactly the word PONG")[0].upper())
    run("no API key written in any file", no_secrets,
        "Remove the key from that file. It must only be in .env")


# ------------------------------------------------------------------ Day 2
def day2():
    run("TODOs finished in day02/chatbot.py", lambda: todos_done("day02/chatbot.py"))
    from day02 import chatbot
    run("system prompt written (role, tone, rules)",
        lambda: "TODO" not in chatbot.SYSTEM and len(chatbot.SYSTEM) >= 80,
        "Write at least a few lines: who the bot is, its tone, and 3 rules.")

    def memory():
        c, history = client(), []
        chatbot.chat_turn(c, history, "Hi, my name is Priya.")
        answer, _ = chatbot.chat_turn(c, history, "What is my name? Reply with just the name.")
        return "priya" in answer.lower() and len(history) == 4
    run("remembers earlier turns", memory,
        "Add BOTH the user message and Claude's reply to history, and send history every time.")


# ------------------------------------------------------------------ Day 3
def day3():
    run("TODOs finished in day03/classify.py", lambda: todos_done("day03/classify.py"))
    best = ROOT / "prompts" / "classify_best.txt"
    run("prompts/classify_best.txt exists", best.exists,
        "Copy prompts/classify_first.txt to prompts/classify_best.txt and improve it.")
    if not best.exists():
        return
    text = best.read_text(encoding="utf-8")
    run("classify_best.txt is your own improved version",
        lambda: text.strip() != (ROOT / "prompts" / "classify_first.txt").read_text(encoding="utf-8").strip(),
        "Improve classify_best.txt: add a rule or an example for the tickets that FAIL.")
    run("prompt uses <ticket> tags and examples",
        lambda: "<ticket>{ticket}</ticket>" in text and "<examples>" in text)
    from day03.classify import score
    print("\n  Scoring your prompt on the practice tickets...")
    run("16/20 or better on data/tickets.csv",
        lambda: score("prompts/classify_best.txt", "data/tickets.csv") >= 16,
        "Look at the FAIL lines. Add an example or a clearer rule for those cases.")
    print("\n  Scoring your prompt on 10 new tickets it has never seen...")
    run("8/10 or better on data/tickets_check.csv",
        lambda: score("prompts/classify_best.txt", "data/tickets_check.csv") >= 8,
        "Your prompt may be too tuned to the practice tickets. Make the rules more general.")


# ------------------------------------------------------------------ Day 4
def day4():
    run("TODOs finished in day04/extract.py", lambda: todos_done("day04/extract.py"))
    run("out/inquiries.csv has 10 rows",
        lambda: len(rows("out/inquiries.csv")) == 10, "Run: python day04/extract.py")
    from day04.extract import extract

    def accuracy():
        c, right = client(), 0
        for r in rows("data/emails_answers.csv"):
            inq, _ = extract((ROOT / "data" / "emails" / r["file"]).read_text(encoding="utf-8"), client=c)
            ok = (inq.claim_id or "") == r["claim_id"] and inq.urgent == (r["urgent"] == "yes")
            right += ok
            print(f"        {'ok ' if ok else 'MISS'} {r['file']}: claim_id={inq.claim_id} urgent={inq.urgent}")
        return right >= 8
    run("8/10 or better: claim ID and urgency correct", accuracy,
        "Make the prompt say what 'urgent' means, and to use null when there is no claim ID.")
    run("errors are caught (try/except)",
        lambda: "except" in (ROOT / "day04" / "extract.py").read_text(encoding="utf-8"),
        "Wrap the extract call in main() in try/except anthropic.APIError.")


# ------------------------------------------------------------------ Day 5
def day5():
    run("TODOs finished in day05/receipts.py", lambda: todos_done("day05/receipts.py"))
    run("TODOs finished in day05/ask_pdf.py", lambda: todos_done("day05/ask_pdf.py"))
    run("out/receipts.csv has 5 rows", lambda: len(rows("out/receipts.csv")) == 5,
        "Run: python day05/receipts.py")
    from day05.ask_pdf import ask_pdf
    from day05.receipts import read_receipt
    from common import same_text

    def receipts_ok():
        c, right = client(), 0
        for r in rows("data/receipts_answers.csv"):
            rec, _ = read_receipt(ROOT / "data" / "receipts" / r["file"], client=c)
            ok = rec.amount is not None and abs(rec.amount - float(r["amount"])) < 0.01
            right += ok
            print(f"        {'ok ' if ok else 'MISS'} {r['file']}: {rec.amount} (expected {r['amount']})")
        return right >= 4
    run("4/5 or better receipt amounts correct", receipts_ok)

    def pdf_ok():
        c, right = client(), 0
        for r in rows("data/pdf_answers.csv"):
            ans, _ = ask_pdf(r["question"], client=c)
            ok = same_text(ans, r["must_contain"]) and r["page"] in ans
            right += ok
            print(f"        {'ok ' if ok else 'MISS'} {r['question']}")
        return right >= 4
    run("4/5 or better PDF answers correct with the page number", pdf_ok,
        "Make sure your question asks Claude to give the page number.")


# ------------------------------------------------------------------ Day 6
def day6():
    run("TODOs finished in day06/policy_bot.py", lambda: todos_done("day06/policy_bot.py"))
    from day06.policy_bot import answer_from_policies
    from common import same_text

    def answers_ok():
        c, right, tricks = client(), 0, 0
        for r in rows("data/policy_answers.csv"):
            ans, _ = answer_from_policies(r["question"], client=c)
            if r["must_contain"] == "DONT_KNOW":
                ok = same_text(ans, "don't know")
                tricks += ok
            else:
                ok = same_text(ans, r["must_contain"]) and same_text(ans, r["source"])
            right += ok
            print(f"        {'ok ' if ok else 'MISS'} {r['question']}")
        return right >= 7 and tricks == 2
    run("7/8 or better with sources, and 'I don't know' for both trick questions", answers_ok,
        "Check your rules: answer only from the documents, name the source, else say I don't know.")

    def cache_ok():
        c = client()
        answer_from_policies("What is the late fee?", client=c)
        _, usage = answer_from_policies("What is the late fee?", client=c)
        return (getattr(usage, "cache_read_input_tokens", 0) or 0) > 0
    run("prompt caching works (second call reads from the cache)", cache_ok,
        'Add "cache_control": {"type": "ephemeral"} to the DOCS block in your system list.')


# ------------------------------------------------------------------ Day 7
def day7():
    run("TODOs finished in day07/helpdesk_tools.py", lambda: todos_done("day07/helpdesk_tools.py"))
    from day07 import helpdesk_tools as h
    run("create_ticket tool is described",
        lambda: any(t["name"] == "create_ticket" for t in h.TOOLS),
        "Add a second entry to TOOLS named create_ticket with member_id, category and summary.")
    no = lambda ticket: False   # noqa: E731
    yes = lambda ticket: True   # noqa: E731
    c = None

    def lookup():
        nonlocal c
        c = client()
        return "review" in h.run_with_tools("Where is my claim CLM-1001?", approve=no, client=c).lower()
    run("looks up claim CLM-1001 (status: In review)", lookup)
    run("handles a claim that doesn't exist without crashing",
        lambda: len(h.run_with_tools("Can you check claim CLM-9999 for me?", approve=no, client=c)) > 0)

    def count():
        return len(json.loads(h.TICKETS_FILE.read_text())) if h.TICKETS_FILE.exists() else 0
    msg = "I'm member M-204. My ID card never arrived. Please raise a ticket."

    def denied():
        before = count()
        h.run_with_tools(msg, approve=no, client=c)
        return count() == before
    run("no ticket is created when the human says no", denied,
        "In run_tool, only call create_ticket when approve(tool_input) is True.")

    def approved():
        before = count()
        h.run_with_tools(msg, approve=yes, client=c)
        return count() == before + 1
    run("a ticket is created when the human says yes", approved)


# ------------------------------------------------------------------ Day 8
def day8():
    run("TODOs finished in day08/run_tests.py", lambda: todos_done("day08/run_tests.py"))
    run("data/tests.csv has 20 or more tests", lambda: len(rows("data/tests.csv")) >= 20,
        "Add your own tests to data/tests.csv (kind, question, expected).")
    results_md = (ROOT / "day08" / "results.md").read_text(encoding="utf-8")
    run("day08/results.md filled in for both models",
        lambda: "TODO" not in results_md and "haiku" in results_md.lower() and "sonnet" in results_md.lower(),
        "Fill in the table with your real numbers and write your choice.")
    from day08.run_tests import run_tests
    print("\n  Running your tests on Haiku...")

    def pass_rate():
        passed, total, _, _ = run_tests()
        return passed / total >= 0.8
    run("80% or more of your tests pass on Haiku", pass_rate,
        "Look at the FAIL lines: fix the prompt, or fix a test whose expected text is too strict.")


# ------------------------------------------------------------------ Day 9
def day9():
    md = ROOT / "CLAUDE.md"
    run("CLAUDE.md exists in the course folder", md.exists, "In Claude Code, run /init.")
    run("CLAUDE.md has at least 3 rules",
        lambda: md.exists() and len([l for l in md.read_text(encoding="utf-8").splitlines()
                                     if l.strip().startswith(("-", "*"))]) >= 3,
        "Add your rules as a bulleted list (lines starting with -).")
    run("app.py exists in the course folder", (ROOT / "app.py").exists,
        "Ask Claude Code to create app.py, or copy day09/app_fallback.py to app.py.")
    run("day09/review.md filled in",
        lambda: "TODO" not in (ROOT / "day09" / "review.md").read_text(encoding="utf-8"))


# ------------------------------------------------------------------ Day 10
def day10():
    run("TODOs finished in day10/helpdesk.py", lambda: todos_done("day10/helpdesk.py"))
    from day10.helpdesk import handle, route_name
    c = None
    samples = [
        ("What is the copay for a specialist visit?", "policies"),
        ("Where is my claim CLM-1001?", "tools"),
        ("I'm member M-204. My ID card never arrived. Please raise a ticket.", "tools"),
        ("Does Acme cover dental implants?", "policies"),
    ]

    def routing():
        nonlocal c
        c = client()
        ok = True
        for msg, want in samples:
            got = route_name(msg, client=c)
            print(f"        {'ok ' if got == want else 'MISS'} {msg[:50]} -> {got}")
            ok &= got == want
        return ok
    run("all 4 sample messages take the right path", routing,
        "Check your Day 3 prompt and the routing in handle().")
    run("full bot answers a claim question",
        lambda: "review" in handle("Where is my claim CLM-1001?", approve=lambda t: False, client=c).lower())
    from day08.run_tests import run_tests
    print("\n  Running your Day 8 tests against the bot...")
    run("80% or more of your tests pass", lambda: (lambda r: r[0] / r[1] >= 0.8)(run_tests()))
    run("no API key written in any file", no_secrets)


DAYS = {f"day{i}": f for i, f in enumerate([day0, day1, day2, day3, day4, day5, day6,
                                            day7, day8, day9, day10])}

if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1].lower() not in DAYS:
        sys.exit("Usage: python check.py day0   (day0 to day10)")
    day = sys.argv[1].lower()
    from common import is_practice_mode
    mode = "PRACTICE (offline simulator, free)" if is_practice_mode() else "LIVE (real Claude)"
    print(f"\nChecking {day}...   Mode: {mode}\n")
    DAYS[day]()
    passed = sum(results)
    print(f"\n{day}: {passed}/{len(results)} checks passed.")
    if results and passed == len(results):
        print(f"{GREEN}All done. Well done!{RESET}")
    else:
        print("Fix the FAIL items above and run the check again.")
