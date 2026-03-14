"""
ai_brain.py
Connects to a local Ollama LLM to make semantic classification decisions.
"""

import json
import requests
from rich.console import Console

console = Console()

OLLAMA_URL = "http://localhost:11434/api/generate"
DEFAULT_MODEL = "llama3"  # change to any model you have pulled, e.g. mistral, phi3


SYSTEM_PROMPT = """You are a smart file librarian. Given metadata and a text excerpt from a file,
you decide how to organize it. You must respond with ONLY a valid JSON object — no extra text.

Your JSON must have exactly these fields:
{
  "category": "<top-level folder name>",
  "subcategory": "<subfolder name>",
  "suggested_name": "<descriptive_snake_case_filename_without_extension>",
  "confidence": <float 0.0-1.0>,
  "reasoning": "<one sentence explanation>"
}

Category examples: Research, Finance, Personal, Work, Code, Media, Archives, Legal, Health, Education
Subcategory examples: Papers, Invoices, Reports, Contracts, Photos, Datasets, Notes, Scripts
Keep suggested_name concise, lowercase, with underscores. Do NOT include file extension.
"""


def classify_file(file_meta: dict, model: str = DEFAULT_MODEL) -> dict:
    """
    Send file metadata + extracted text to local Ollama LLM.
    Returns a dict with category, subcategory, suggested_name, confidence, reasoning.
    """
    user_prompt = _build_prompt(file_meta)

    payload = {
        "model": model,
        "prompt": user_prompt,
        "system": SYSTEM_PROMPT,
        "stream": False,
        "options": {
            "temperature": 0.2,
            "num_predict": 300,
        },
    }

    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=60)
        response.raise_for_status()
        raw = response.json().get("response", "")
        return _parse_response(raw)
    except requests.exceptions.ConnectionError:
        console.print("[red]✗ Ollama not running. Start it with: ollama serve[/red]")
        return _fallback_classification(file_meta)
    except Exception as e:
        console.print(f"[red]✗ AI Brain error: {e}[/red]")
        return _fallback_classification(file_meta)


def _build_prompt(meta: dict) -> str:
    text_snippet = (meta.get("text") or "")[:1500]
    return f"""File information:
- Filename: {meta.get('filename', 'unknown')}
- Extension: {meta.get('extension', 'unknown')}
- MIME type: {meta.get('mime_type', 'unknown')}
- Size: {meta.get('size_kb', 0)} KB
- Pages: {meta.get('page_count', 1)}

Text excerpt:
\"\"\"
{text_snippet if text_snippet else '[No readable text extracted]'}
\"\"\"

Classify this file and respond with the JSON object only."""


def _parse_response(raw: str) -> dict:
    """Extract JSON from LLM response."""
    raw = raw.strip()
    # Find JSON block if wrapped in markdown
    if "```" in raw:
        start = raw.find("{")
        end = raw.rfind("}") + 1
        raw = raw[start:end]
    try:
        data = json.loads(raw)
        # Validate required keys
        for key in ("category", "subcategory", "suggested_name", "confidence", "reasoning"):
            if key not in data:
                raise ValueError(f"Missing key: {key}")
        return data
    except Exception:
        # Try to extract a JSON object even from messy output
        start = raw.find("{")
        end = raw.rfind("}") + 1
        if start != -1 and end > start:
            try:
                return json.loads(raw[start:end])
            except Exception:
                pass
        return _fallback_classification({})


def _fallback_classification(meta: dict) -> dict:
    """Rule-based fallback when LLM is unavailable."""
    ext = (meta.get("extension") or "").lower()
    ext_map = {
        ".pdf": ("Documents", "PDFs"),
        ".docx": ("Documents", "Word"),
        ".xlsx": ("Documents", "Spreadsheets"),
        ".pptx": ("Documents", "Presentations"),
        ".jpg": ("Media", "Images"),
        ".jpeg": ("Media", "Images"),
        ".png": ("Media", "Images"),
        ".mp4": ("Media", "Videos"),
        ".mp3": ("Media", "Audio"),
        ".py": ("Code", "Python"),
        ".js": ("Code", "JavaScript"),
        ".txt": ("Documents", "Text"),
        ".csv": ("Data", "CSV"),
        ".zip": ("Archives", "Compressed"),
    }
    category, subcategory = ext_map.get(ext, ("Unsorted", "Misc"))
    name = Path(meta.get("filename", "file")).stem if meta.get("filename") else "file"
    return {
        "category": category,
        "subcategory": subcategory,
        "suggested_name": name.lower().replace(" ", "_"),
        "confidence": 0.4,
        "reasoning": f"Fallback: classified by extension ({ext}). Ollama may be offline.",
    }


# Avoid circular import — import Path here only for fallback
from pathlib import Path
