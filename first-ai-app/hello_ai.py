from openai import OpenAI
from dotenv import load_dotenv
from tools import get_date_time
import os

load_dotenv()

client = OpenAI(api_key=os.getenv("API_KEY"), base_url=os.getenv("BASE_URL"))
model = os.getenv("MODEL")

print(f"🤖 Chatting with {model}. Type your question below.")
print("Ask another question after each answer, or type 'exit' to quit.\n")

system_prompt = input("🛠️ System prompt (leave blank for default): ").strip()
if not system_prompt:
    system_prompt = "You are a helpful assistant."

print(f"\nSystem prompt set: {system_prompt}\n")

messages = [{"role": "system", "content": system_prompt}]

while True:
    question = input("💬 Q: ").strip()

    if question.lower() in {"exit", "quit"}:
        print("👋 Goodbye!")
        break

    if not question:
        continue

    messages.append({"role": "user", "content": question})

    if "time" in question.lower():
        print("🔧 Calling get_date_time tool...")
        result = f"The current date and time is {get_date_time()}."
        messages.append({"role": "assistant", "content": result})
        print(f"\n✨ Answer:\n{result}\n")
        continue

    response = client.chat.completions.create(
        model=model,
        messages=messages
    )

    result = response.choices[0].message.content or "(No response returned.)"
    messages.append({"role": "assistant", "content": result})
    print(f"\n✨ Answer from {model}:\n{result}\n")