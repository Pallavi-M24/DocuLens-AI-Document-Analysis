import google.generativeai as genai
from app.config import GEMINI_API_KEY

print("API Key:", GEMINI_API_KEY[:10] + "..." if GEMINI_API_KEY else "None")
genai.configure(api_key=GEMINI_API_KEY)

try:
    print("Listing models...")
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(f"Model Name: {m.name}, Display: {m.display_name}")
except Exception as e:
    print("Failed to list models:", e)
