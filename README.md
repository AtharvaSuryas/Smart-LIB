# 📚 Smart Digital Librarian

> A fully autonomous, privacy-first AI agent that watches a folder and semantically organizes your files — powered by local LLMs via Ollama. No cloud. No subscriptions. No data leaves your machine.

---

## ✨ Features

- **Real-time file watching** — detects files the moment they land in your inbox folder
- **Content extraction** — reads PDFs (PyPDF2), OCRs images (Tesseract), and parses plain text
- **Local AI classification** — uses any Ollama model (llama3, mistral, phi3, etc.) to decide category, subcategory, and a descriptive filename
- **Automatic organization** — moves and renames files into a clean `library/Category/Subcategory/name.ext` structure
- **Offline-first** — zero cloud calls; all inference runs on your hardware
- **Dry-run mode** — preview what the agent *would* do without touching any files

---

## 🗂 Project Structure

```
Smart-Digital-Librarian/
├── src/
│   ├── main.py            # Entry point & CLI
│   ├── monitor.py         # Watchdog filesystem event listener
│   ├── ai_brain.py        # Ollama LLM classification engine
│   ├── document_parser.py # PDF, OCR, and text extraction
│   └── file_handler.py    # File moving & renaming logic
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 🚀 Quick Start

### 1. Prerequisites

- Python 3.9+
- [Ollama](https://ollama.com) installed and running
- (Optional) Tesseract OCR for image files

```bash
# Install Tesseract (macOS)
brew install tesseract

# Install Tesseract (Ubuntu/Debian)
sudo apt install tesseract-ocr

# Pull a model into Ollama
ollama pull llama3
```

### 2. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 3. Start Ollama

```bash
ollama serve
```

### 4. Run the Librarian

```bash
# Basic usage — watches ./inbox, organizes into ./library
python src/main.py

# Custom folders + model
python src/main.py --watch ~/Downloads --library ~/Library --model mistral

# Dry run (preview only, no files moved)
python src/main.py --dry-run
```

### 5. Drop files in!

Copy any file into your `inbox/` folder. The agent will:
1. **Detect** it automatically
2. **Extract** its content (text, OCR, metadata)
3. **Ask the LLM** to classify and name it
4. **Move it** to `library/Category/Subcategory/descriptive_name.ext`

---

## ⚙️ CLI Options

| Flag | Default | Description |
|------|---------|-------------|
| `--watch` | `./inbox` | Folder to monitor |
| `--library` | `./library` | Output root folder |
| `--model` | `llama3` | Ollama model name |
| `--dry-run` | off | Preview mode, no moves |
| `--min-size` | `1.0` | Minimum file size in KB |

---

## 🧠 How It Works

```
[New file in inbox]
        ↓
  document_parser.py  →  extracts text + metadata
        ↓
    ai_brain.py       →  sends to local Ollama LLM → returns JSON classification
        ↓
   file_handler.py    →  moves + renames into library/Category/Subcategory/
```

The LLM returns structured JSON:
```json
{
  "category": "Research",
  "subcategory": "Papers",
  "suggested_name": "transformer_attention_mechanisms_2024",
  "confidence": 0.91,
  "reasoning": "Academic paper on neural network architectures."
}
```

---

## 🔒 Privacy

All processing is local. No data is sent to any external API. The only network traffic is to `localhost:11434` (Ollama).

---

## 📄 License

MIT License. Use freely, modify openly.
