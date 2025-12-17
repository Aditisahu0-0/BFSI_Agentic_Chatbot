
import os
from google import genai
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

model_name = "gemini-flash-lite-latest"

try:
    print(f"Testing {model_name}...")
    response = client.models.generate_content(
        model=model_name,
        contents="Hello"
    )
    print(f"SUCCESS: {model_name}")
    print(response.text)
except Exception as e:
    print(f"FAILED {model_name}: {e}")
