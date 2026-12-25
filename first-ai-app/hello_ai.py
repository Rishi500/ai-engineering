from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(api_key=os.getenv("API_KEY"), base_url=os.getenv("BASE_URL"))
model = os.getenv("MODEL")

print(f"🤖 Chatting with {model}. Type your question below.")
question = input("💬 What would you like me to help you with? \nQ: ").strip()

if not question:
    raise SystemExit("Please enter a question.")

response = client.chat.completions.create(
    model=model,
    messages=[
        {"role": "user", "content": question}
    ]
)   

result = response.choices[0].message.content
print(f"\n✨ Answer from {model}:\n")
print(result)