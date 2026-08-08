import fitz  # PyMuPDF
import os
from pathlib import Path
from typing import List, Tuple, Optional
from PIL import Image
import io

class DocumentProcessor:
    @staticmethod
    def extract_text_from_pdf(file_path: str) -> Tuple[str, bool]:
        """
        Attempts to extract selectable text from a PDF.
        Returns:
            Tuple[str, bool]: The extracted text, and a boolean indicating if it is scanned (text is empty or too sparse).
        """
        text_content = []
        try:
            doc = fitz.open(file_path)
            for page in doc:
                text_content.append(page.get_text())
            doc.close()
        except Exception as e:
            raise ValueError(f"Failed to parse PDF file: {str(e)}")

        full_text = "\n".join(text_content).strip()
        
        # If text is extremely short or empty, it's likely scanned/image-only
        is_scanned = len(full_text) < 100
        return full_text, is_scanned

    @staticmethod
    def render_pdf_to_images(file_path: str) -> List[Tuple[bytes, str]]:
        """
        Renders all pages of a PDF to PNG image bytes for OCR or multimodal analysis.
        Returns:
            List[Tuple[bytes, str]]: A list of (image_bytes, mime_type) for each page.
        """
        images = []
        try:
            doc = fitz.open(file_path)
            for i in range(len(doc)):
                page = doc.load_page(i)
                # Render page to a pixmap (default resolution is 72 dpi, matrix zooms it to 150 dpi for OCR accuracy)
                zoom = 2.0  # zoom factor
                mat = fitz.Matrix(zoom, zoom)
                pix = page.get_pixmap(matrix=mat)
                
                # Convert to PNG bytes
                png_bytes = pix.tobytes("png")
                images.append((png_bytes, "image/png"))
            doc.close()
        except Exception as e:
            raise ValueError(f"Failed to render PDF to images: {str(e)}")
        return images

    @staticmethod
    def validate_file(file_path: str, filename: str) -> str:
        """
        Validates file extension and size.
        Returns the clean extension (pdf, png, jpg, jpeg).
        """
        ext = filename.split(".")[-1].lower()
        if ext not in ["pdf", "png", "jpg", "jpeg"]:
            raise ValueError(f"Unsupported file format: {ext}. Only PDF, PNG, JPG, and JPEG are supported.")
        
        # Check size (e.g. limit to 15MB)
        size_bytes = os.path.getsize(file_path)
        if size_bytes > 15 * 1024 * 1024:
            raise ValueError("File size exceeds the 15MB limit.")
            
        return ext
