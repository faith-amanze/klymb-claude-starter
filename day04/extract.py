"""Day 4 task: turn messy member emails into clean data (a CSV file).

Run:
    python day04/extract.py
Results are saved to out/inquiries.csv
"""
import csv
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import anthropic
from pydantic import BaseModel

from common import ROOT, get_client
from config import MODEL


class Inquiry(BaseModel):
    member_name: str | None     # None if the email doesn't say
    claim_id: str | None        # like CLM-1001, or None if there isn't one
    category: str               # CLAIMS, BENEFITS, BILLING, ID_CARD or OTHER
    urgent: bool                # True if care is blocked today or something is due within 48 hours
    summary: str                # one short sentence
    phone_number: str | None = None


def extract(email_text, model=MODEL, client=None):
    """Return an Inquiry object for one email, and the usage."""
    client = client or get_client()
    reply = client.messages.parse(
        model=model,
        max_tokens=1000,
        messages=[
            {
                "role": "user",
                "content": f"Extract the details. Use null for anything not stated.\n<email>{email_text}</email>",
            }
        ],
        output_format=Inquiry,
    )
    return reply.parsed_output, reply.usage


def main():
    client = get_client()
    out_dir = ROOT / "out"
    out_dir.mkdir(exist_ok=True)
    rows = []
    for path in sorted((ROOT / "data" / "emails").glob("*.txt")):
        try:
            inquiry, _ = extract(path.read_text(encoding="utf-8"), client=client)
            rows.append({"file": path.name, **inquiry.model_dump()})
            print("OK", path.name, inquiry.claim_id, inquiry.urgent)
        except anthropic.APIError as e:
            print(f"FAILED: {path.name}: {e}")
    with open(out_dir / "inquiries.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["file", *Inquiry.model_fields])
        writer.writeheader()
        writer.writerows(rows)
    print(f"\nSaved {len(rows)} rows to out/inquiries.csv")


if __name__ == "__main__":
    main()