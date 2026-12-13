"""Day 5 task (part 2): answer questions about a PDF, with page numbers.

Run:
    python day05/ask_pdf.py
"""
import base64
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import ROOT, get_client, text_of
from config import MODEL

PDF_PATH = ROOT / "data" / "acme_benefits.pdf"


def ask_pdf(question, model=MODEL, client=None):
    """Answer one question from the benefits PDF. Return the answer text and the usage."""
    client = client or get_client()
    pdf = base64.b64encode(PDF_PATH.read_bytes()).decode()
    reply = client.messages.create(
        model=model,
        max_tokens=500,
        messages=[{
            "role": "user",
            "content": [
                {"type": "document", "source": {"type": "base64", "media_type": "application/pdf", "data": pdf}},
                {"type": "text", "text": question + " Answer in one sentence and give the page number."},
            ],
        }],
    )
    return text_of(reply), reply.usage


def main():
    client = get_client()
    questions = (ROOT / "data" / "pdf_questions.txt").read_text(encoding="utf-8").splitlines()
    for q in questions:
        if q.strip():
            answer, usage = ask_pdf(q, client=client)
            print(f"Q: {q}\nA: {answer}\n   (input tokens: {usage.input_tokens})\n")


if __name__ == "__main__":
    main()