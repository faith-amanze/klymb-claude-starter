"""Day 5 task (part 1): read receipt photos into a CSV with a total.

Run:
    python day05/receipts.py
Results are saved to out/receipts.csv
"""
import base64
import csv
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pydantic import BaseModel

from common import ROOT, get_client
from config import MODEL


class Receipt(BaseModel):
    date: str | None          # as YYYY-MM-DD
    provider: str | None
    amount: float | None      # amount paid, in dollars


def read_receipt(path, model=MODEL, client=None):
    """Return a Receipt for one image file, and the usage."""
    client = client or get_client()
    image = base64.b64encode(Path(path).read_bytes()).decode()
    reply = client.messages.parse(
        model=model,
        max_tokens=1000,
        messages=[{
            "role": "user",
            "content": [
                {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": image}},
                {"type": "text", "text": "Read this receipt. Use null for anything you can't read."},
            ],
        }],
        output_format=Receipt,
    )
    return reply.parsed_output, reply.usage


def main():
    client = get_client()
    (ROOT / "out").mkdir(exist_ok=True)
    rows, total = [], 0.0
    for path in sorted((ROOT / "data" / "receipts").glob("*.jpg")):
        receipt, _ = read_receipt(path, client=client)
        rows.append({"file": path.name, **receipt.model_dump()})
        total += receipt.amount or 0
        print(path.name, receipt.date, receipt.provider, receipt.amount)
    with open(ROOT / "out" / "receipts.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["file", "date", "provider", "amount"])
        writer.writeheader()
        writer.writerows(rows)
    print(f"\nTotal: ${total:.2f}   Saved to out/receipts.csv")


if __name__ == "__main__":
    main()