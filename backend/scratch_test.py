import os
import json
from dotenv import load_dotenv
import google.generativeai as genai
from pydantic import BaseModel, Field
from typing import List, Optional

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if api_key:
    genai.configure(api_key=api_key)

class KeyValue(BaseModel):
    key: str
    value: str

class ImportantDate(BaseModel):
    date: str
    description: str

class ActionItem(BaseModel):
    action_text: str
    deadline: Optional[str]

class DocumentAnalysisSchema(BaseModel):
    category: str
    summary: str
    key_information: List[KeyValue]
    important_dates: List[ImportantDate]
    action_items: List[ActionItem]
    category_specific_insights: List[KeyValue]

model = genai.GenerativeModel("gemini-3.5-flash")

try:
    response = model.generate_content(
        "Analyze this sample medical document: Patient John Doe was seen on 2026-08-01 by Dr. Smith. Return JSON.",
        generation_config={
            "response_mime_type": "application/json",
            "response_schema": DocumentAnalysisSchema,
            "max_output_tokens": 2048,
            "temperature": 0.2
        }
    )
    print("Status: Success")
    print(response.text)
    
except Exception as e:
    print(f"Error: {e}")
