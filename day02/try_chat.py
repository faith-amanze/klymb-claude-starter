import sys; sys.path.insert(0, ".")
from common import get_client, text_of

client = get_client()
SYSTEM = "You are Acme Health's friendly helpdesk assistant. Keep answers under 80 words."
history = []

while True:
    question = input("You: ")
    if question == "quit":
        break
    history.append({"role": "user", "content": question})

    with client.messages.stream(model="claude-haiku-5-5", max_tokens=500,
                               system=SYSTEM, messages=history) as stream:
        print("Bot: ", end="")
        for text in stream.text_stream:
            print(text, end="", flush=True)
        final = stream.get_final_message()
    print()

    history.append({"role": "assistant", "content": text_of(final)})