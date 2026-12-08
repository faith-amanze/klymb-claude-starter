"""Day 4 helper: run your extract() on ONE email and see the result, field by field.
Ready-made: you don't need to edit this file.

Run from the course folder:
    python day04/try_one.py          (uses email 01)
    python day04/try_one.py 02       (uses email 02, and so on up to 10)
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import ROOT
from day04.extract import extract

number = sys.argv[1] if len(sys.argv) > 1 else "01"
path = ROOT / "data" / "emails" / f"{int(number):02d}.txt"
email = path.read_text(encoding="utf-8")

print("=" * 60)
print(f"STEP 1. The email ({path.name}):")
print("=" * 60)
print(email.strip())

inquiry, usage = extract(email)

print("\n" + "=" * 60)
print("STEP 2. What came back: a Python object (an 'Inquiry'), not text.")
print("=" * 60)
print(f"Type: {type(inquiry).__name__}\n")
for field, value in inquiry.model_dump().items():
    note = "   <- empty: the email doesn't say" if value is None else ""
    print(f"  inquiry.{field:<12} = {value!r}{note}")

print("\n" + "=" * 60)
print("STEP 3. Your code can now use each field directly, for example:")
print("=" * 60)
if inquiry.urgent:
    print("  if inquiry.urgent:  -> True, so this email would go to the urgent queue.")
else:
    print("  if inquiry.urgent:  -> False, so this email goes to the normal queue.")
print(f"\nTokens in/out: {usage.input_tokens}/{usage.output_tokens}")
