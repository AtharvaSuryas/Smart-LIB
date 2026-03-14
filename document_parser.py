"""
document_parser.py
Extracts text and metadata from documents using PyPDF2 and Tesseract OCR.
"""

import os
import mimetypes
from pathlib import Path

try:
    import PyPDF2
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

try:
    from PIL import Image
    import pytesseract
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False

from rich.console import Console

console = Console()


def extract_text(file_path: str) -> dict:
    """
    Extract text and metadata from a file.
    Returns a dict with keys: text, extension, mime_type, size_kb, page_count
    """
    path = Path(file_path)
    if not path.exists():
        return _empty_result(file_path)

    mime_type, _ = mimetypes.guess_type(file_path)
    size_kb = round(path.stat().st_size / 1024, 2)
    ext = path.suffix.lower()

    result = {
        "text": "",
        "extension": ext,
        "mime_type": mime_type or "unknown",
        "size_kb": size_kb,
        "page_count": 1,
        "filename": path.name,
    }

    try:
        if ext == ".pdf" and PDF_AVAILABLE:
            result.update(_parse_pdf(file_path))
        elif ext in (".png", ".jpg", ".jpeg", ".tiff", ".bmp", ".webp") and OCR_AVAILABLE:
            result.update(_parse_image(file_path))
        elif ext in (".txt", ".md", ".csv", ".log", ".json", ".xml", ".html", ".py", ".js", ".ts"):
            result.update(_parse_text_file(file_path))
        else:
            result["text"] = f"[Binary or unsupported file type: {ext}]"
    except Exception as e:
        console.print(f"[yellow]⚠ Parser warning for {path.name}: {e}[/yellow]")
        result["text"] = f"[Parse error: {e}]"

    return result


def _parse_pdf(file_path: str) -> dict:
    """Extract text from PDF using PyPDF2."""
    text_parts = []
    page_count = 0
    with open(file_path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        page_count = len(reader.pages)
        for page in reader.pages:
            extracted = page.extract_text()
            if extracted:
                text_parts.append(extracted.strip())
    return {
        "text": "\n".join(text_parts)[:4000],  # cap to avoid huge prompts
        "page_count": page_count,
    }


def _parse_image(file_path: str) -> dict:
    """Extract text from image using Tesseract OCR."""
    img = Image.open(file_path)
    text = pytesseract.image_to_string(img)
    return {"text": text.strip()[:4000]}


def _parse_text_file(file_path: str) -> dict:
    """Read plain text files directly."""
    with open(file_path, "r", encoding="utf-8", errors="replace") as f:
        content = f.read(4000)
    return {"text": content}


def _empty_result(file_path: str) -> dict:
    path = Path(file_path)
    return {
        "text": "",
        "extension": path.suffix.lower(),
        "mime_type": "unknown",
        "size_kb": 0,
        "page_count": 0,
        "filename": path.name,
    }
