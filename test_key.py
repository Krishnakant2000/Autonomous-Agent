import os
from dotenv import load_dotenv
from google import genai

# 1. Force load the .env file
load_dotenv()

key = os.getenv("GEMINI_API_KEY")

if not key:
    print("❌ ERROR: Python cannot find 'GEMINI_API_KEY' in your environment!")
    print("Double-check that your .env file is in the same folder as this script.")
    exit()

print(f"🔍 Found Key starting with: {key[:8]}... and ending with: ...{key[-4:]}")

# 2. Test the connection to Google
try:
    print("⏳ Testing API connection...")
    client = genai.Client(api_key=key)
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents="Reply with the single word: SUCCESS"
    )
    print(f"✅ API connection works! Google replied: {response.text.strip()}")
except Exception as e:
    print(f"❌ API connection failed: {e}")