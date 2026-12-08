import sys; sys.path.insert(0, ".")        # lets Python find the course files
from common import get_client, text_of

client = get_client()   # real Claude if .env has a key, otherwise practice mode

reply = client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=20,
    messages=[{"role": "user", "content": "Explain a health insurance deductible in 2 sentences."}],
)

print(text_of(reply))   # the answer: the text blocks of the reply
print("Stopped because:", reply.stop_reason)
print("Tokens in/out:", reply.usage.input_tokens, reply.usage.output_tokens)