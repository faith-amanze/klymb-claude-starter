"""Day 7 task: a bot that uses tools to look up claims and open tickets (with your approval).

Run:
    python day07/helpdesk_tools.py
"""
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import ROOT, get_client, text_of
from config import MODEL

CLAIMS = json.loads((ROOT / "data" / "claims.json").read_text(encoding="utf-8"))
TICKETS_FILE = ROOT / "out" / "tickets_created.json"

SYSTEM = ("You are Acme Health's helpdesk assistant. Use the tools to look up claims and open tickets. "
          "Never guess a claim ID or member ID: if you need one and the member hasn't given it, ask for it. "
          "Keep answers short and friendly.")


# ----------  Python functions ----------

def get_claim_status(claim_id):
    """Look up one claim in the claims 'system' (a JSON file)."""
    claim = CLAIMS.get(claim_id.strip().upper())
    if claim is None:
        return {"error": f"Claim {claim_id} not found"}
    return {"claim_id": claim_id, **claim}


def create_ticket(member_id, category, summary):
    """Save a new support ticket. Only call this after a human has approved it."""
    TICKETS_FILE.parent.mkdir(exist_ok=True)
    tickets = json.loads(TICKETS_FILE.read_text()) if TICKETS_FILE.exists() else []
    ticket = {"ticket_id": f"T-{501 + len(tickets)}", "member_id": member_id,
              "category": category, "summary": summary}
    tickets.append(ticket)
    TICKETS_FILE.write_text(json.dumps(tickets, indent=2))
    return ticket


def ask_yes_no(ticket):
    """Show the ticket Claude wants to create and ask the human to approve it."""
    print("\nClaude wants to create this ticket:")
    print(json.dumps(ticket, indent=2))
    return input("Create this ticket? (y/n) ").strip().lower() == "y"


# ---------- Tool descriptions for Claude ----------

TOOLS = [
    {
        "name": "get_claim_status",
        "description": "Look up a claim by its ID, like CLM-1001. Use when the member asks about a claim.",
        "input_schema": {
            "type": "object",
            "properties": {"claim_id": {"type": "string", "description": "Claim ID, like CLM-1001"}},
            "required": ["claim_id"],
        },
    },
    {
        "name": "create_ticket",
        "description": "Open a support ticket when the member asks to raise or open a ticket.",
        "input_schema": {
            "type": "object",
            "properties": {
                "member_id": {
                    "type": "string",
                    "description": "The member's ID, such as M-204.",
                },
                "category": {
                    "type": "string",
                    "description": "The ticket category, such as billing, claims, or account.",
                },
                "summary": {
                    "type": "string",
                    "description": "A short summary of the member's issue.",
                },
            },
            "required": ["member_id", "category", "summary"],
        },
    },
]


def run_tool(name, tool_input, approve):
    """Run the tool Claude asked for and return the result as a dict."""
    if name == "get_claim_status":
        return get_claim_status(**tool_input)
    if name == "create_ticket":
        if approve(tool_input):
            return create_ticket(**tool_input)
        return {"result": "The member did not approve. No ticket was created."}
    return {"error": f"Unknown tool {name}"}


def run_with_tools(message, approve=ask_yes_no, model=MODEL, client=None, max_turns=6):
    """Answer one member message, letting Claude use tools. Return the final answer text."""
    client = client or get_client()
    messages = [{"role": "user", "content": message}]
    for _ in range(max_turns):                       # a safety limit on the number of loops
        reply = client.messages.create(model=model, max_tokens=1000, system=SYSTEM,
                                       tools=TOOLS, messages=messages)
        messages.append({"role": "assistant", "content": reply.content})
        if reply.stop_reason != "tool_use":
            return text_of(reply)                    # Claude has its final answer
        results = []
        for block in reply.content:
            if block.type == "tool_use":
                output = run_tool(block.name, block.input, approve)
                results.append({"type": "tool_result", "tool_use_id": block.id,
                                "content": json.dumps(output)})
        messages.append({"role": "user", "content": results})
    return "Sorry, I couldn't finish that. Please contact member services on 1-800-555-0199."


def main():
    print("Acme Helpdesk (with tools). Type quit to exit.")
    client = get_client()
    while True:
        message = input("\nYou: ").strip()
        if message == "quit":
            break
        if message:
            print("Bot:", run_with_tools(message, client=client))


if __name__ == "__main__":
    main()