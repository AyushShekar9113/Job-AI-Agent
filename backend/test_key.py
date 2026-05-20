
import os
from groq import Groq

# Manually load the key from what we saw, but stripping quotes just in case python-dotenv isn't doing it right (though it should)
# Or better, just use the string we saw.
api_key = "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"

# Test 1: As is (assuming it might be valid)
print(f"Testing key: {api_key[:10]}...")

try:
    client = Groq(api_key=api_key)
    chat_completion = client.chat.completions.create(
        messages=[
            {
                "role": "user",
                "content": "Hello",
            }
        ],
        model="llama3-8b-8192",
    )
    print("Success! Key is valid.")
except Exception as e:
    print(f"Error: {e}")
