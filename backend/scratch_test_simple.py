import os
import json
from dotenv import load_dotenv
import google.generativeai as genai
from pydantic import BaseModel, Field

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
print("Configuring api...")
genai.configure(api_key=api_key)

class SimpleModel(BaseModel):
    category: str
    summary: str

print("Initializing model...")
model = genai.GenerativeModel("gemini-3.5-flash")

print("Calling generate_content...")
try:
    response = model.generate_content(
        "Analyze this: Patient John Doe was seen on 2026-08-01.",
        generation_config={
            "response_mime_type": "application/json",
            "response_schema": SimpleModel,
            "max_output_tokens": 1000,
            "temperature": 0.2
        }
    )
    print("Success! Response text:")
    print(response.text)
except Exception as e:
    print(f"Error occurred: {e}")
