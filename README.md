# PDF Vision Translator

A local web app to:
1. **Split** large scanned PDFs into manageable page batches (e.g. 5 pages per batch).
2. **OCR + Translate** each batch using the **Gemini Vision API** (`google-genai` SDK with `gemini-4-hydrogen`, `gemini-4-neon`, or `gemini-3.5-flash-lite`) with automatic checkpointing and pause/resume.
3. **Convert to PDF** using Headless Chrome with proper Unicode/Telugu complex-script shaping (`Noto Serif Telugu` / `Kohinoor Telugu`).

## Run the App

```bash
cd /Users/uday/.gemini/antigravity/scratch/pdf-vision-translator
export GEMINI_API_KEY="your-api-key"   # or enter it in the web UI
uv run uvicorn app:app --host 127.0.0.1 --port 8000
```

Then open **http://127.0.0.1:8000** in your browser.
