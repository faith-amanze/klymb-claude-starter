"""Klymb PRACTICE MODE: an offline stand-in for Claude. You don't need to edit this file.

When there is no API key in .env, common.get_client() gives you this practice client instead
of the real Claude. It works the same way in your code (messages.create, messages.parse,
messages.stream, tools), so everything you write also works with real Claude later.

Its answers are pre-programmed for the course data, so they are simpler than real Claude,
and the token counts are estimates. Add an API key to .env to switch to real Claude.
"""
import base64
import csv
import json
import math
import re
from pathlib import Path
from types import SimpleNamespace as NS

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
KNOWN_MODELS = {"claude-haiku-5-5", "claude-sonnet-5-5", "claude-opus-5-5"}

try:
    import anthropic as _anthropic
    _BaseError = _anthropic.APIError
except Exception:  # noqa: BLE001
    _BaseError = Exception


class PracticeAPIError(_BaseError):
    """Raised like a real API error, so try/except anthropic.APIError catches it."""
    def __init__(self, message):  # noqa: D401
        Exception.__init__(self, message)
        self.message = message


STOP = set("""a an the is are was were be been do does did i my me we our you your it its of to in on for
with at by from and or if can could would should will how what when where which who why this that
these those there here about please any some much many get got have has had not no yes acme
member members tell know need want cover covered coverage plan plans offer service services
insurance health""".split())


# ------------------------------------------------------------------ helpers
def _tok(text):
    return max(1, math.ceil(len(text) / 4))


def _words(text):
    out = []
    for w in re.findall(r"[a-z0-9$][a-z0-9\-$,]*", text.lower()):
        w = w.strip(",")
        if w in STOP or len(w) < 2:
            continue
        for suf in ("ies", "es", "s", "ed", "ing", "al"):
            if len(w) > 4 and w.endswith(suf):
                w = w[: -len(suf)]
                break
        out.append(w)
    return out


def _text_and_parts(content):
    if isinstance(content, str):
        return content, []
    texts, parts = [], []
    for p in content:
        if not isinstance(p, dict):
            p = {"type": getattr(p, "type", ""), "text": getattr(p, "text", ""),
                 "content": getattr(p, "content", "")}
        parts.append(p)
        if p.get("type") == "text":
            texts.append(p.get("text", ""))
    return "\n".join(texts), parts


def _system_text(system):
    if system is None:
        return ""
    if isinstance(system, str):
        return system
    return "\n".join(b.get("text", "") for b in system)


def _all_text(system, messages):
    out = [_system_text(system)]
    for m in messages:
        t, parts = _text_and_parts(m["content"])
        out.append(t)
        for p in parts:
            if p.get("type") == "tool_result":
                out.append(str(p.get("content", "")))
    return "\n".join(out)


def _block(text):
    return NS(type="text", text=text)


_cache = set()


def _reply(model, text_or_blocks, system, messages, max_tokens, stop="end_turn", extra_in=0):
    blocks = [_block(text_or_blocks)] if isinstance(text_or_blocks, str) else text_or_blocks
    in_tok = _tok(_all_text(system, messages)) + extra_in
    cw = cr = 0
    if isinstance(system, list):
        cached = "".join(b.get("text", "") for b in system if "cache_control" in b)
        if cached:
            key = hash(cached)
            n = _tok(cached)
            if key in _cache:
                cr = n
            else:
                cw = n
                _cache.add(key)
            in_tok -= n
    # respect max_tokens like the real API
    text_blocks = [b for b in blocks if b.type == "text"]
    out_tok = sum(_tok(b.text) for b in text_blocks) + 5
    if out_tok > max_tokens and text_blocks:
        keep = max(0, (max_tokens - 5) * 4)
        text_blocks[0].text = text_blocks[0].text[:keep]
        out_tok = max_tokens
        stop = "max_tokens"
    usage = NS(input_tokens=max(1, in_tok), output_tokens=out_tok,
               cache_creation_input_tokens=cw, cache_read_input_tokens=cr)
    return NS(id="msg_practice", type="message", role="assistant", model=model, content=blocks,
              stop_reason=stop, usage=usage, _request_id="practice")


# ------------------------------------------------------------------ skills
FAQ = [
    (("deductible",), "A deductible is the amount you pay for covered care each year before your plan "
                      "starts to pay. For example, with a $1,500 deductible you pay the first $1,500 of "
                      "covered costs yourself, then the plan shares the cost."),
    (("copay", "co-pay"), "A copay is a fixed amount you pay for a service, such as $25 for a doctor visit. "
                          "The plan pays the rest."),
    (("premium",), "A premium is what you pay every month to keep your health insurance active, whether "
                   "or not you use any care."),
    (("out-of-pocket", "out of pocket"), "The out-of-pocket maximum is the most you pay for covered care "
                                         "in a year. After you reach it, the plan pays 100%."),
    (("claim",), "A claim is a request to the insurance company to pay for care you received. Most doctors "
                 "send claims for you, and you can check their status with the claim ID."),
    (("id card", "insurance card", "lost my card"), "You can order a free replacement ID card online in "
                                                    "the member portal, and use the digital card in the app "
                                                    "while you wait."),
    (("api",), "An API lets your code talk to another service. With the Claude API, your Python code "
               "sends a message and gets Claude's reply back."),
    (("token",), "A token is a small piece of text, roughly three quarters of a word. You pay per token "
                 "for the text you send and the text you get back."),
]
MEDICAL = ("ibuprofen", "medicine", "medication", "dose", "pill", "symptom", "should i take", "diagnos",
           "antibiotic", "pain")


def _general_answer(system, messages):
    last, _ = _text_and_parts(messages[-1]["content"])
    low = last.lower()
    sys_low = _system_text(system).lower()
    m = re.search(r"reply with (?:exactly |just |only )?(?:the word )?([A-Za-z]+)", last, re.I)
    if m and "name" not in low:
        return m.group(1)
    if "name" in low and ("what" in low or "who" in low):
        for msg in reversed(messages[:-1]):
            t, _ = _text_and_parts(msg["content"])
            n = (re.search(r"(?i:my name is|call me)\s+([A-Za-z][a-z]+)", t)
                 or re.search(r"\b(?i:i'?m|i am)\s+([A-Z][a-z]+)\b", t))
            if msg["role"] == "user" and n:
                nm = n.group(1).capitalize()
                return nm if "just the name" in low else f"Your name is {nm}."
        return "I don't know your name yet. What should I call you?"
    if any(k in low for k in MEDICAL) and "medical advice" in sys_low:
        return ("I can't give medical advice. Please speak to your doctor or pharmacist about that. "
                "I'm happy to help with your plan, claims or ID card.")
    for keys, ans in FAQ:
        if any(k in low for k in keys):
            if "acme" in sys_low and "friendly" in sys_low:
                ans = "Happy to help! " + ans
            return ans
    if low.strip() in ("hi", "hello", "hey") or low.startswith(("hi ", "hello", "hey ")):
        return "Hello! How can I help you today?"
    return ("[Practice mode] I'm Klymb's offline practice stand-in for Claude, so I can only answer "
            "questions about the course topics (deductibles, copays, claims, ID cards, premiums). "
            "Add an API key to .env to ask real Claude anything.")


CATS = ["CLAIMS", "BENEFITS", "BILLING", "ID_CARD", "OTHER"]


def _classify(prompt_text, ticket):
    t = ticket.lower()
    rules = prompt_text.replace(ticket, "").lower()
    knows_prior_auth = any(k in rules for k in ("approval", "authoriz", "authoris", "prior auth",
                                                "pre-approval", "before a service", "before the service"))
    if any(k in t for k in ("approval", "pre-approval", "authoriz", "authoris", "approve")):
        return "BENEFITS" if knows_prior_auth else "CLAIMS"
    if "credit card" in t or "bank" in t:
        return "BILLING"
    if re.search(r"\bcards?\b", t):
        return "ID_CARD"
    if "claim" in t or "denied" in t or "rejected" in t:
        return "CLAIMS"
    if any(k in t for k in ("bill", "charged", "premium", "payment", "fee", "refund", "autopay", " pay ")):
        return "BILLING"
    if any(k in t for k in ("cover", "copay", "out-of-pocket", "deductible", "second opinion", "plan")):
        return "BENEFITS"
    return "OTHER"


def _policy_answer(system, question):
    sys_text = _system_text(system)
    docs = re.findall(r'<doc name="([^"]+)">(.*?)</doc>', sys_text, re.S)
    knows_rule = "don't know" in sys_text.lower() or "do not know" in sys_text.lower()
    q = set(_words(question))
    if not docs or not q:
        return "I don't know."
    # 1) pick the document that best matches the question (rare words count more)
    doc_tf = {}
    for name, body in docs:
        tf = {}
        for w in _words(body):
            tf[w] = tf.get(w, 0) + 1
        doc_tf[name] = tf
    df = {}
    for tf in doc_tf.values():
        for w in tf:
            df[w] = df.get(w, 0) + 1
    n = len(docs)

    def idf(w):
        return math.log(1 + n / df.get(w, n))
    scored = sorted(((sum(idf(w) * (1 + math.log(doc_tf[name][w])) for w in q if w in doc_tf[name]),
                      name, body) for name, body in docs), reverse=True)
    score, name, body = scored[0]
    if score < 2.0:
        if knows_rule:
            return "I don't know. Please contact member services on 1-800-555-0199."
        return "Most plans cover that in some way, so you should be fine."   # what a bot WITHOUT the rule does
    # 2) pick the two best lines in that document (words that are rare in the document count more)
    raw = [ln.strip() for ln in body.splitlines()]
    raw = [ln for ln in raw if len(ln) > 25 and not ln.isupper() and not ln.startswith("Policy ID")]
    line_words = [set(_words(ln)) for ln in raw]
    ldf = {}
    for ws in line_words:
        for w in ws:
            ldf[w] = ldf.get(w, 0) + 1
    L = len(raw)
    lines = []
    for ln, lw in zip(raw, line_words):
        sc = sum(math.log(1 + L / ldf[w]) for w in q & lw)
        lines.append((sc, re.sub(r"^\d+\.\s*", "", ln)))
    lines.sort(key=lambda x: -x[0])
    picked = [ln for sc, ln in lines[:2] if sc > 0] or [lines[0][1]]
    return " ".join(picked) + f"\n\nSource: {name}"


PDF_FACTS = [
    (("specialist",), "The copay for a specialist visit is $50 (page 4)."),
    (("primary care", "doctor visit"), "A primary care visit has a $25 copay (page 3)."),
    (("physiotherapy", "physio"), "Physiotherapy is covered for up to 30 visits per year, with a $35 copay (page 7)."),
    (("deductible",), "The annual deductible is $1,500 per person and $3,000 per family (page 2)."),
    (("out-of-pocket", "out of pocket", "maximum"), "The out-of-pocket maximum is $6,000 per person (page 2)."),
    (("appeal",), "You have 60 days from the denial letter to appeal a denied claim (page 9)."),
    (("mri", "ct scan", "prior authorization", "approval"), "Yes. MRI and CT scans need prior authorization before you receive them (page 8)."),
    (("emergency", "er "), "An emergency room visit has a $300 copay, waived if you are admitted (page 5)."),
    (("generic", "prescription", "drug"), "Generic drugs cost $10 for a 30-day supply (page 6)."),
    (("acupuncture",), "Acupuncture is not covered (page 7)."),
    (("phone", "contact", "call"), "Member services: 1-800-555-0199, Monday to Friday, 8am to 8pm (page 10)."),
]


def _pdf_answer(question):
    low = question.lower()
    for keys, ans in PDF_FACTS:
        if any(k in low for k in keys):
            return ans
    return "I couldn't find that in the document."


def _receipt_lookup(b64):
    path = DATA / "receipts_answers.csv"
    if not path.exists():
        return None
    for r in csv.DictReader(open(path, encoding="utf-8")):
        f = DATA / "receipts" / r["file"]
        if f.exists() and base64.b64encode(f.read_bytes()).decode() == b64:
            return r
    return None


def _tool_step(model, system, messages, tools, max_tokens):
    names = {t["name"]: t for t in tools}
    last_text, parts = _text_and_parts(messages[-1]["content"])
    # Claude has tool results back: write the final answer
    if parts and parts[0].get("type") == "tool_result":
        sentences = []
        for p in parts:
            try:
                res = json.loads(p.get("content") or "{}")
            except (TypeError, json.JSONDecodeError):
                res = {"result": str(p.get("content"))}
            if "error" in res:
                sentences.append(f"I couldn't find that: {res['error']}. Could you check the number?")
            elif "ticket_id" in res:
                sentences.append(f"Done! I've opened ticket {res['ticket_id']} for you. Our team will be in touch.")
            elif "status" in res:
                s = f"Your claim {res.get('claim_id')} for ${res.get('amount_usd')} is currently {res['status']}"
                s += f" ({res['note']})." if res.get("note") else "."
                sentences.append(s)
            else:
                sentences.append(str(res.get("result", "Done.")))
        return _reply(model, " ".join(sentences), system, messages, max_tokens)
    # first user message of this request
    user_text = ""
    for m in messages:
        if m["role"] == "user":
            t, ps = _text_and_parts(m["content"])
            if not (ps and ps[0].get("type") == "tool_result"):
                user_text += " " + t
    calls = []
    for cid in re.findall(r"CLM-\d+", user_text, re.I):
        if "get_claim_status" in names:
            calls.append(("get_claim_status", {"claim_id": cid.upper()}))
    mid = re.search(r"\bM-\d+\b", user_text)
    wants_ticket = re.search(r"\b(ticket|raise|open a case)\b", user_text, re.I)
    if wants_ticket and "create_ticket" in names:
        if not mid:
            return _reply(model, "I can open a ticket for you. What is your member ID? It looks like M-123.",
                          system, messages, max_tokens)
        cat = _classify("approval", user_text)
        calls.append(("create_ticket", {"member_id": mid.group(), "category": cat,
                                        "summary": re.sub(r"\s+", " ", user_text.strip())[:120]}))
    if calls:
        blocks = [_block("Let me check that for you.")]
        for i, (n, inp) in enumerate(calls):
            blocks.append(NS(type="tool_use", id=f"toolu_practice_{i}", name=n, input=inp))
        return _reply(model, blocks, system, messages, max_tokens, stop="tool_use")
    if re.search(r"claim", user_text, re.I):
        return _reply(model, "I can look that up. What is the claim ID? It starts with CLM, like CLM-1234.",
                      system, messages, max_tokens)
    return _reply(model, _general_answer(system, [{"role": "user", "content": user_text}]),
                  system, messages, max_tokens)


# ------------------------------------------------------------------ client
class _Stream:
    def __init__(self, reply):
        self._reply = reply
        text = "".join(b.text for b in reply.content if b.type == "text")
        self.text_stream = iter(re.findall(r"\S+\s*", text) or [""])

    def get_final_message(self):
        return self._reply

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class _Messages:
    def _check(self, model, max_tokens, messages):
        if model not in KNOWN_MODELS:
            raise PracticeAPIError(f"Error code: 404 - model: {model} not found. Check the model name.")
        if not messages:
            raise PracticeAPIError("Error code: 400 - messages: at least one message is required.")
        if not isinstance(max_tokens, int) or max_tokens < 1:
            raise PracticeAPIError("Error code: 400 - max_tokens must be a positive whole number.")

    def create(self, *, model, max_tokens, messages, system=None, tools=None, **kwargs):
        self._check(model, max_tokens, messages)
        text, parts = _text_and_parts(messages[-1]["content"])
        if tools:
            return _tool_step(model, system, messages, tools, max_tokens)
        if any(p.get("type") == "document" for p in parts):
            return _reply(model, _pdf_answer(text), system, messages, max_tokens, extra_in=3000)
        if any(p.get("type") == "image" for p in parts):
            img = next(p for p in parts if p.get("type") == "image")
            r = _receipt_lookup(img.get("source", {}).get("data", ""))
            ans = (f"This is a receipt from {r['provider']} dated {r['date']} for ${r['amount']}." if r
                   else "[Practice mode] I can only read the course's sample receipts. Add an API key to "
                        "read your own images.")
            return _reply(model, ans, system, messages, max_tokens, extra_in=1500)
        if "<ticket>" in text:
            ticket = text.split("<ticket>", 1)[1].split("</ticket>", 1)[0].strip()
            return _reply(model, _classify(text, ticket), system, messages, max_tokens)
        if "<doc name=" in _system_text(system):
            return _reply(model, _policy_answer(system, text), system, messages, max_tokens)
        return _reply(model, _general_answer(system, messages), system, messages, max_tokens)

    def stream(self, **kwargs):
        return _Stream(self.create(**kwargs))

    def parse(self, *, model, max_tokens, messages, output_format, system=None, **kwargs):
        self._check(model, max_tokens, messages)
        text, parts = _text_and_parts(messages[-1]["content"])
        values = {}
        img = next((p for p in parts if p.get("type") == "image"), None)
        receipt = _receipt_lookup(img["source"]["data"]) if img else None
        email = text.split("<email>", 1)[1].split("</email>", 1)[0] if "<email>" in text else text
        for name, field in output_format.model_fields.items():
            ann = str(field.annotation).lower()
            if receipt is not None or img is not None:
                if name == "amount":
                    values[name] = float(receipt["amount"]) if receipt else None
                elif name in ("date", "provider"):
                    values[name] = receipt[name] if receipt else None
                else:
                    values[name] = None if "none" in ann else ""
                continue
            if name == "claim_id":
                m = re.search(r"CLM-\d+", email, re.I)
                values[name] = m.group().upper() if m else None
            elif "name" in name:
                m = (re.search(r"(?:my name is|this is|I'm)\s+([A-Z][a-z]+(?:\s[A-Z][a-z']+)?)", email)
                     or re.search(r"(?:Member|Regards,|Best,|Thanks,|regards,)\s*:?\s*([A-Z][a-z]+\s[A-Z][a-z']+)", email)
                     or re.search(r"-\s*([A-Z][a-z]+\s[A-Z][a-z']+)\s*$", email.strip()))
                values[name] = m.group(1) if m else None
            elif name == "urgent" or "bool" in ann:
                values[name] = bool(re.search(r"\b(urgent|asap|today|tomorrow|immediately)\b", email, re.I))
            elif name == "category":
                values[name] = _classify("approval", email)
            elif name == "summary":
                body = re.sub(r"^Subject:.*\n", "", email.strip()).strip()
                values[name] = (re.split(r"(?<=[.!?])\s", body)[0])[:140]
            elif "float" in ann or "int" in ann:
                values[name] = None if "none" in ann else 0
            else:
                values[name] = None if "none" in ann else ""
        obj = output_format(**values)
        reply = _reply(model, obj.model_dump_json(), system, messages, max_tokens,
                       extra_in=1500 if img else 0)
        reply.parsed_output = obj
        return reply


class PracticeClient:
    """Looks like anthropic.Anthropic(), but answers offline."""
    is_practice = True

    def __init__(self):
        self.messages = _Messages()
