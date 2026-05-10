import asyncio
import os
from groq import AsyncGroq
from dotenv import load_dotenv

load_dotenv()

async def test_groq():
    api_key = os.getenv("GROQ_API_KEY")
    print(f"API Key found: {api_key[:10]}...")
    
    client = AsyncGroq(api_key=api_key)
    try:
        chat_completion = await client.chat.completions.create(
            messages=[
                {
                    "role": "user",
                    "content": "Say hello"
                }
            ],
            model="llama-3.3-70b-versatile",
        )
        print("✅ Groq Success!")
        print(chat_completion.choices[0].message.content)
    except Exception as e:
        print(f"❌ Groq Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_groq())
