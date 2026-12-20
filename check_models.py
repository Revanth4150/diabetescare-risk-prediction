from dotenv import load_dotenv
from google import genai
import os

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("ERROR: API key not found in .env")
    raise SystemExit

try:
    client = genai.Client(api_key=api_key)

    print("\nModels available for your API key:\n")

    found = False

    for model in client.models.list():
        actions = getattr(model, "supported_actions", []) or []

        if "generateContent" in actions:
            print(model.name)
            found = True

    if not found:
        print("No models supporting generateContent were returned.")

except Exception as error:
    print("ERROR:", repr(error))