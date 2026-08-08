import json
import logging
from typing import List, Tuple, Dict, Any, Optional
import google.generativeai as genai
from pydantic import BaseModel
from app.config import GEMINI_API_KEY

logger = logging.getLogger(__name__)

class KeyValue(BaseModel):
    key: str
    value: str

class ImportantDate(BaseModel):
    date: str
    description: str

class ActionItemSchema(BaseModel):
    action_text: str
    deadline: Optional[str]

class DocumentAnalysisSchema(BaseModel):
    category: str
    summary: str
    key_information: List[KeyValue]
    important_dates: List[ImportantDate]
    action_items: List[ActionItemSchema]
    category_specific_insights: List[KeyValue]

def repair_truncated_json(s: str) -> str:
    """
    Attempts to repair a truncated JSON string by closing open quotes, brackets, and braces.
    If parsing still fails, it tries to truncate up to the last complete element (e.g. before the last comma)
    and then re-closes the JSON.
    """
    s = s.strip()
    if not s:
        return "{}"
    
    # Try direct repair first
    repaired = _close_json_brackets(s)
    try:
        json.loads(repaired)
        return repaired
    except json.JSONDecodeError:
        pass
    
    # If direct repair fails, we try to truncate from the end of the original string
    # back to the last separator, and then try closing again.
    original_len = len(s)
    for i in range(original_len - 1, 0, -1):
        char = s[i]
        if char in (',', '{', '['):
            candidate = s[:i].strip()
            repaired = _close_json_brackets(candidate)
            try:
                json.loads(repaired)
                return repaired
            except json.JSONDecodeError:
                continue
                
    return "{}"

def _close_json_brackets(s: str) -> str:
    in_string = False
    escaped = False
    clean_chars = []
    
    for char in s:
        if in_string:
            if escaped:
                escaped = False
            elif char == '\\':
                escaped = True
            elif char == '"':
                in_string = False
        else:
            if char == '"':
                in_string = True
        clean_chars.append(char)
    
    if in_string:
        if escaped and clean_chars and clean_chars[-1] == '\\':
            clean_chars.pop()
        clean_chars.append('"')
    
    reconstructed = "".join(clean_chars)
    
    stack = []
    in_string = False
    escaped = False
    
    i = 0
    while i < len(reconstructed):
        char = reconstructed[i]
        if in_string:
            if escaped:
                escaped = False
            elif char == '\\':
                escaped = True
            elif char == '"':
                in_string = False
        else:
            if char == '"':
                in_string = True
            elif char == '{':
                stack.append('{')
            elif char == '[':
                stack.append('[')
            elif char == '}':
                if stack and stack[-1] == '{':
                    stack.pop()
            elif char == ']':
                if stack and stack[-1] == '[':
                    stack.pop()
        i += 1
        
    temp = reconstructed.strip()
    while temp and temp[-1] in (',', ':', '{', '['):
        if temp[-1] in ('{', '['):
            if stack:
                stack.pop()
        temp = temp[:-1].strip()
    
    closing = []
    for sym in reversed(stack):
        if sym == '{':
            closing.append('}')
        elif sym == '[':
            closing.append(']')
            
    return temp + "".join(closing)

class GeminiService:
    def __init__(self):
        self.api_key = GEMINI_API_KEY
        if self.api_key:
            genai.configure(api_key=self.api_key)
        else:
            logger.warning("GEMINI_API_KEY is not configured. AI services will fail.")

    def is_configured(self) -> bool:
        return bool(self.api_key)

    def extract_text_via_ocr(self, images: List[Tuple[bytes, str]]) -> str:
        """
        Runs OCR on a list of images (image_bytes, mime_type) using Gemini Multimodal.
        """
        if not self.is_configured():
            raise ValueError("Gemini API key is missing. Please set GEMINI_API_KEY in the environment.")

        model = genai.GenerativeModel("gemini-3.5-flash")
        extracted_pages = []

        for i, (img_bytes, mime_type) in enumerate(images):
            try:
                contents = [
                    f"You are an expert document OCR engine. Extract all readable text from this document image page {i+1} exactly as it appears. Preserve layout, columns, tables, headers, and spacing where possible. Do not add any commentary, greeting, or explanations. Only return the extracted text.",
                    {"mime_type": mime_type, "data": img_bytes}
                ]
                response = model.generate_content(contents)
                extracted_pages.append(response.text.strip())
            except Exception as e:
                logger.error(f"Error during OCR of page {i+1}: {e}")
                extracted_pages.append(f"[Error: Failed to perform OCR on page {i+1}]")

        return "\n\n--- Page Break ---\n\n".join(extracted_pages)

    def analyze_document(
        self, 
        text: Optional[str] = None, 
        images: Optional[List[Tuple[bytes, str]]] = None
    ) -> Dict[str, Any]:
        """
        Analyzes a document using Gemini.
        Can accept raw text, rendered images, or both.
        Returns a structured dictionary matching the analysis schema.
        """
        if not self.is_configured():
            raise ValueError("Gemini API key is missing. Please set GEMINI_API_KEY in the environment.")

        model = genai.GenerativeModel("gemini-3.5-flash")
        
        contents = []
        if text:
            contents.append(f"Here is the text extracted from the document:\n\n{text}")
        
        if images:
            contents.append("Here are the visual pages of the document:")
            for img_bytes, mime_type in images:
                contents.append({"mime_type": mime_type, "data": img_bytes})

        prompt = """Analyze the provided document (text and/or page images) and extract the following:
1. category: One of 'Medical', 'Education', 'Banking/Finance', 'Insurance', 'Rental/Legal', 'Government/Official', or 'General/Other'.
2. summary: A plain-language summary of the document.
3. key_information: Key facts/data fields.
4. important_dates: Important deadlines or relevant dates (date and description).
5. action_items: Actionable checklist items (action_text and deadline).
6. category_specific_insights: Industry/type-specific details (e.g. patients/doctors/tests for Medical; institutions/deadlines/documents for Education; account info/fees for Banking; policy/coverage/premiums for Insurance; parties/duration/rent/obligations for Rental/Legal; application/fees/documents for Government; custom details for General)."""
        
        contents.append(prompt)

        max_attempts = 2
        last_error = None

        for attempt in range(max_attempts):
            try:
                response = model.generate_content(
                    contents,
                    generation_config={
                        "response_mime_type": "application/json",
                        "response_schema": DocumentAnalysisSchema,
                        "max_output_tokens": 2048,
                        "temperature": 0.2
                    }
                )

                raw = response.text.strip()
                logger.info(f"Gemini API response received on attempt {attempt + 1}.")

                # Extract JSON substring if wrapped in markdown formatting
                start = raw.find("{")
                end = raw.rfind("}")
                if start != -1 and end != -1:
                    raw = raw[start:end+1]

                # Parse JSON, attempting repair if it is truncated or invalid
                try:
                    data = json.loads(raw)
                except json.JSONDecodeError as decode_err:
                    logger.warning(f"Failed to parse JSON on attempt {attempt + 1}: {decode_err}. Attempting repair.")
                    repaired = repair_truncated_json(raw)
                    data = json.loads(repaired)

                # Post-process list-based schema fields to dictionary format for backwards compatibility
                formatted_data = {
                    "category": data.get("category", "General/Other"),
                    "summary": data.get("summary", ""),
                    "key_information": {},
                    "important_dates": [],
                    "action_items": [],
                    "category_specific_insights": {}
                }

                # Map key_information List[KeyValue] to Dict[str, str]
                key_info = data.get("key_information")
                if isinstance(key_info, list):
                    for item in key_info:
                        if isinstance(item, dict) and "key" in item:
                            formatted_data["key_information"][item["key"]] = item.get("value", "")
                elif isinstance(key_info, dict):
                    formatted_data["key_information"] = key_info

                # Map category_specific_insights List[KeyValue] to Dict[str, str]
                insights = data.get("category_specific_insights")
                if isinstance(insights, list):
                    for item in insights:
                        if isinstance(item, dict) and "key" in item:
                            formatted_data["category_specific_insights"][item["key"]] = item.get("value", "")
                elif isinstance(insights, dict):
                    formatted_data["category_specific_insights"] = insights

                # Map important_dates
                imp_dates = data.get("important_dates")
                if isinstance(imp_dates, list):
                    for item in imp_dates:
                        if isinstance(item, dict):
                            formatted_data["important_dates"].append({
                                "date": item.get("date", ""),
                                "description": item.get("description", "")
                            })

                # Map action_items
                act_items = data.get("action_items")
                if isinstance(act_items, list):
                    for item in act_items:
                        if isinstance(item, dict):
                            formatted_data["action_items"].append({
                                "action_text": item.get("action_text", ""),
                                "deadline": item.get("deadline")
                            })

                return formatted_data

            except Exception as e:
                logger.error(f"Attempt {attempt + 1} to analyze document failed: {e}")
                last_error = e

        # If we exhausted all attempts, raise a useful exception that the caller can catch
        raise ValueError(f"AI document analysis failed after {max_attempts} attempts. Last error: {last_error}")
    
    def chat_with_document(
        self, 
        document_text: str, 
        chat_history: List[Tuple[str, str]], 
        question: str
    ) -> str:
        """
        Uses RAG to answer a question based on the document text.
        chat_history is a list of tuples: (role, message)
        """
        if not self.is_configured():
            raise ValueError("Gemini API key is missing. Please set GEMINI_API_KEY in the environment.")

        model = genai.GenerativeModel("gemini-3.5-flash")
        
        # Build chat history string
        history_str = ""
        for role, message in chat_history:
            history_str += f"{role.upper()}: {message}\n"

        prompt = f"""
You are an expert document assistant for DocuLens.
Answer the user's question about the uploaded document based ONLY on the provided document text.

CRITICAL RULES:
1. Answer the question using ONLY information explicitly stated in the document text.
2. If the answer cannot be found in the document, you MUST respond exactly:
   "I could not find this information in the uploaded document."
   Do NOT make up or guess any facts, and do NOT use external knowledge.
3. If the user asks general questions unrelated to the document, politely reply:
   "I can only assist you with questions related to the uploaded document."
4. Cite page numbers or sections from the document if mentioned.

Document Text:
\"\"\"
{document_text}
\"\"\"

Conversation History:
{history_str}

User's Question: {question}

Answer:
"""
        try:
            response = model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            logger.error(f"Gemini Chat API call failed: {e}")
            raise ValueError(f"Failed to generate response: {str(e)}")
