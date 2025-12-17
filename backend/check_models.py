
import os
from google import genai
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    print("No API Key found!")
    exit(1)

client = genai.Client(api_key=api_key)

print("Listing available models:")
try:
    # new SDK might use different path, let's try standard way or help
    # client.models.list() returns an iterator
    pager = client.models.list()
    for model in pager:
        print(f"- {model.name}")
except Exception as e:
    print(f"Error listing models: {e}")
