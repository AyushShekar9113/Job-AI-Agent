import os
from groq import Groq

# Config
KEY = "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"
MODEL = "llama-3.1-8b-instant"

print(f"Testing Groq API with model: {MODEL}")
print(f"Key prefix: {KEY[:8]}")

try:
    client = Groq(api_key=KEY)
    chat_completion = client.chat.completions.create(
        messages=[{"role": "user", "content": "Hi"}],
        model=MODEL,
    )
    print("SUCCESS: API Call worked!")
    print(chat_completion.choices[0].message.content)
except Exception as e:
    print("\nFAILURE")
    print(e)
