import base64
import html
import json
import os
import shutil
import subprocess
import time
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Optional

import markdown
from google import genai
from pypdf import PdfReader, PdfWriter


CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
    "/usr/bin/google-chrome",
    shutil.which("google-chrome") or "",
    shutil.which("chromium") or "",
]


def find_chrome() -> Optional[str]:
    for path in CHROME_CANDIDATES:
        if path and os.path.isfile(path):
            return path
    return None


def inspect_pdf(pdf_path: Path) -> dict:
    reader = PdfReader(str(pdf_path))
    return {
        "filename": pdf_path.name,
        "path": str(pdf_path.resolve()),
        "total_pages": len(reader.pages),
        "size_mb": round(pdf_path.stat().st_size / (1024 * 1024), 2),
    }


def split_pdf_into_chunks(
    pdf_path: Path,
    chunks_dir: Path,
    start_page: int,
    end_page: int,
    batch_size: int,
) -> list[dict]:
    chunks_dir.mkdir(parents=True, exist_ok=True)
    reader = PdfReader(str(pdf_path))
    total = len(reader.pages)
    start_idx = max(0, start_page - 1)
    end_idx = min(total, end_page)

    chunks = []
    batch_num = 1
    for i in range(start_idx, end_idx, batch_size):
        chunk_end = min(i + batch_size, end_idx)
        p_start = i + 1
        p_end = chunk_end
        chunk_file = chunks_dir / f"chunk_{batch_num:04d}_p{p_start}-{p_end}.pdf"

        if not chunk_file.exists():
            writer = PdfWriter()
            for page_idx in range(i, chunk_end):
                writer.add_page(reader.pages[page_idx])
            with open(chunk_file, "wb") as f:
                writer.write(f)

        chunks.append(
            {
                "batch_num": batch_num,
                "start_page": p_start,
                "end_page": p_end,
                "chunk_path": str(chunk_file),
            }
        )
        batch_num += 1

    return chunks


def build_translation_prompt(
    target_language: str,
    translation_style: str,
    start_page: int,
    end_page: int,
    custom_instructions: str = "",
) -> str:
    extra = f"\nAdditional instructions: {custom_instructions.strip()}" if custom_instructions.strip() else ""

    if translation_style == "same_language_ocr":
        return (
            f"You are an expert OCR specialist.\n"
            f"Read every scanned page in this PDF (original book pages {start_page} to {end_page}) carefully.\n"
            f"Transcribe ALL text accurately in its ORIGINAL language and script. Do NOT translate.\n\n"
            f"Rules:\n"
            f"1. Do NOT summarize, skip, or omit any paragraph, verse, or footnote.\n"
            f"2. Preserve document structure using clean Markdown: `#` / `##` / `###` for chapters and headings, "
            f"blank lines between paragraphs, and `---` between major sections.\n"
            f"3. Mark the start of each scanned page with a subtle marker like `<!-- Page N -->`.\n"
            f"4. Output ONLY the transcribed text with no conversational preamble or closing remarks."
            f"{extra}"
        )

    style_instructions = {
        "preserve_verses": (
            f"If the pages contain Sanskrit/Devanagari shlokas or verses along with commentary, "
            f"transliterate each Sanskrit verse accurately into {target_language} script (inside a blockquote `>`), "
            f"followed immediately by its clear, natural {target_language} translation. "
            f"Translate all prose, headings, and commentary into fluent {target_language}."
        ),
        "direct": (
            f"Translate all text (headings, verses, prose, and footnotes) directly into clear, "
            f"natural, literary {target_language}."
        ),
        "bilingual": (
            f"Keep the original transcribed text for each section/verse, followed by its complete "
            f"{target_language} translation."
        ),
    }

    style_text = style_instructions.get(translation_style, style_instructions["direct"])

    return (
        f"You are an expert scholar, OCR specialist, and translator.\n"
        f"Read every scanned page in this PDF (original book pages {start_page} to {end_page}) carefully.\n"
        f"Perform accurate OCR and translate the complete content into {target_language}.\n\n"
        f"Rules:\n"
        f"1. Do NOT summarize, skip, or omit any paragraph, verse, or footnote.\n"
        f"2. {style_text}\n"
        f"3. Preserve document structure using clean Markdown: `#` / `##` / `###` for chapters and headings, "
        f"blank lines between paragraphs, and `---` between major sections.\n"
        f"4. Mark the start of each scanned page with a subtle marker like `<!-- Page N -->`.\n"
        f"5. Output ONLY the translated Markdown content with no conversational preamble or closing remarks."
        f"{extra}"
    )


def _make_genai_client(api_key: Optional[str] = None) -> genai.Client:
    opts = {"timeout": 120_000}  # 120s timeout so a single batch can never hang forever
    return genai.Client(api_key=api_key, http_options=opts) if api_key else genai.Client(http_options=opts)


def ocr_and_translate_chunk(
    chunk_path: Path,
    model: str,
    prompt: str,
    api_key: Optional[str] = None,
    max_retries: int = 3,
) -> str:
    client = _make_genai_client(api_key)
    pdf_bytes = chunk_path.read_bytes()
    pdf_b64 = base64.b64encode(pdf_bytes).decode("utf-8")
    use_flex = os.environ.get("USE_GEMINI_FLEX", "").strip().lower() == "true"

    last_err = None
    for attempt in range(1, max_retries + 1):
        try:
            kwargs = {
                "model": model,
                "input": [
                    {
                        "type": "document",
                        "data": pdf_b64,
                        "mime_type": "application/pdf",
                    },
                    {"type": "text", "text": prompt},
                ],
                "generation_config": {"thinking_level": "minimal"},
                "store": False,
            }
            if use_flex and attempt < max_retries:
                kwargs["service_tier"] = "flex"

            interaction = client.interactions.create(**kwargs)
            text = interaction.output_text or ""
            if text.strip():
                return text.strip()
            raise RuntimeError("Model returned empty text.")
        except Exception as exc:
            last_err = exc
            if attempt < max_retries:
                time.sleep(2 * attempt)
            else:
                raise RuntimeError(f"Gemini API failed after {max_retries} attempts: {last_err}") from last_err

    raise RuntimeError(f"Gemini API failed: {last_err}")


def ocr_image(
    image_bytes: bytes,
    mime_type: str,
    mode: str = "extract",
    target_language: str = "Telugu",
    model: str = "gemini-4-hydrogen",
    custom_instructions: str = "",
    api_key: Optional[str] = None,
    max_retries: int = 3,
) -> str:
    client = genai.Client(api_key=api_key) if api_key else genai.Client()
    img_b64 = base64.b64encode(image_bytes).decode("utf-8")

    extra = f"\nAdditional instructions: {custom_instructions.strip()}" if custom_instructions.strip() else ""
    if mode == "translate":
        prompt = (
            f"You are an expert OCR specialist and translator.\n"
            f"Read all text in this image carefully and translate it completely into {target_language}.\n"
            f"Preserve paragraphs, headings, and verse structure cleanly. "
            f"Output ONLY the translated text with no preamble.{extra}"
        )
    else:
        prompt = (
            f"You are an expert OCR specialist.\n"
            f"Transcribe ALL text visible in this image accurately in its original script and language.\n"
            f"Preserve paragraphs, line breaks, headings, and verse structure cleanly. "
            f"Do NOT translate or summarize. Output ONLY the transcribed text with no preamble.{extra}"
        )

    last_err = None
    for attempt in range(1, max_retries + 1):
        try:
            interaction = client.interactions.create(
                model=model,
                input=[
                    {
                        "type": "image",
                        "data": img_b64,
                        "mime_type": mime_type,
                    },
                    {"type": "text", "text": prompt},
                ],
                store=False,
            )
            text = interaction.output_text or ""
            if text.strip():
                return text.strip()
            raise RuntimeError("Model returned empty text.")
        except Exception as exc:
            last_err = exc
            if attempt < max_retries:
                time.sleep(2 * attempt)
            else:
                raise RuntimeError(f"Gemini API failed after {max_retries} attempts: {last_err}") from last_err

    raise RuntimeError(f"Gemini API failed: {last_err}")


LANGUAGE_FONT_MAP = {
    "Telugu": ("Noto+Serif+Telugu:wght@400;600;700", '"Noto Serif Telugu", "Kohinoor Telugu", "Telugu Sangam MN", serif', "te", "ltr"),
    "Hindi": ("Noto+Serif+Devanagari:wght@400;600;700", '"Noto Serif Devanagari", "Kohinoor Devanagari", serif', "hi", "ltr"),
    "Sanskrit": ("Noto+Serif+Devanagari:wght@400;600;700", '"Noto Serif Devanagari", "Kohinoor Devanagari", serif', "sa", "ltr"),
    "Marathi": ("Noto+Serif+Devanagari:wght@400;600;700", '"Noto Serif Devanagari", "Kohinoor Devanagari", serif', "mr", "ltr"),
    "Nepali": ("Noto+Serif+Devanagari:wght@400;600;700", '"Noto Serif Devanagari", "Kohinoor Devanagari", serif', "ne", "ltr"),
    "Konkani": ("Noto+Serif+Devanagari:wght@400;600;700", '"Noto Serif Devanagari", "Kohinoor Devanagari", serif', "kok", "ltr"),
    "Maithili": ("Noto+Serif+Devanagari:wght@400;600;700", '"Noto Serif Devanagari", "Kohinoor Devanagari", serif', "mai", "ltr"),
    "Dogri": ("Noto+Serif+Devanagari:wght@400;600;700", '"Noto Serif Devanagari", "Kohinoor Devanagari", serif', "doi", "ltr"),
    "Bodo": ("Noto+Serif+Devanagari:wght@400;600;700", '"Noto Serif Devanagari", "Kohinoor Devanagari", serif', "brx", "ltr"),
    "Tamil": ("Noto+Serif+Tamil:wght@400;600;700", '"Noto Serif Tamil", "Tamil Sangam MN", serif', "ta", "ltr"),
    "Kannada": ("Noto+Serif+Kannada:wght@400;600;700", '"Noto Serif Kannada", "Kannada Sangam MN", serif', "kn", "ltr"),
    "Malayalam": ("Noto+Serif+Malayalam:wght@400;600;700", '"Noto Serif Malayalam", "Malayalam Sangam MN", serif', "ml", "ltr"),
    "Bengali": ("Noto+Serif+Bengali:wght@400;600;700", '"Noto Serif Bengali", "Kohinoor Bangla", serif', "bn", "ltr"),
    "Assamese": ("Noto+Serif+Bengali:wght@400;600;700", '"Noto Serif Bengali", "Kohinoor Bangla", serif', "as", "ltr"),
    "Manipuri": ("Noto+Serif+Bengali:wght@400;600;700", '"Noto Serif Bengali", "Kohinoor Bangla", serif', "mni", "ltr"),
    "Gujarati": ("Noto+Serif+Gujarati:wght@400;600;700", '"Noto Serif Gujarati", "Kohinoor Gujarati", serif', "gu", "ltr"),
    "Punjabi": ("Noto+Serif+Gurmukhi:wght@400;600;700", '"Noto Serif Gurmukhi", "Gurmukhi MN", serif', "pa", "ltr"),
    "Odia": ("Noto+Serif+Oriya:wght@400;600;700", '"Noto Serif Oriya", "Oriya Sangam MN", serif', "or", "ltr"),
    "Urdu": ("Noto+Nastaliq+Urdu:wght@400;600;700", '"Noto Nastaliq Urdu", "Geeza Pro", serif', "ur", "rtl"),
    "Kashmiri": ("Noto+Nastaliq+Urdu:wght@400;600;700", '"Noto Nastaliq Urdu", "Geeza Pro", serif', "ks", "rtl"),
    "Sindhi": ("Noto+Sans+Arabic:wght@400;600;700", '"Noto Sans Arabic", "Geeza Pro", sans-serif', "sd", "rtl"),
    "Santali": ("Noto+Sans+Ol+Chiki:wght@400;600;700", '"Noto Sans Ol Chiki", sans-serif', "sat", "ltr"),
    "English": ("Noto+Serif:wght@400;600;700", '"Noto Serif", Georgia, serif', "en", "ltr"),
    "Arabic": ("Noto+Sans+Arabic:wght@400;600;700", '"Noto Sans Arabic", "Geeza Pro", sans-serif', "ar", "rtl"),
    "Persian (Farsi)": ("Noto+Sans+Arabic:wght@400;600;700", '"Noto Sans Arabic", "Geeza Pro", sans-serif', "fa", "rtl"),
    "Hebrew": ("Noto+Sans+Hebrew:wght@400;600;700", '"Noto Sans Hebrew", sans-serif', "he", "rtl"),
    "Pashto": ("Noto+Sans+Arabic:wght@400;600;700", '"Noto Sans Arabic", sans-serif', "ps", "rtl"),
    "Chinese (Simplified)": ("Noto+Sans+SC:wght@400;600;700", '"Noto Sans CJK SC", "Noto Sans SC", sans-serif', "zh-CN", "ltr"),
    "Chinese (Traditional)": ("Noto+Sans+TC:wght@400;600;700", '"Noto Sans CJK TC", "Noto Sans TC", sans-serif', "zh-TW", "ltr"),
    "Japanese": ("Noto+Sans+JP:wght@400;600;700", '"Noto Sans CJK JP", "Noto Sans JP", sans-serif', "ja", "ltr"),
    "Korean": ("Noto+Sans+KR:wght@400;600;700", '"Noto Sans CJK KR", "Noto Sans KR", sans-serif', "ko", "ltr"),
    "Thai": ("Noto+Sans+Thai:wght@400;600;700", '"Noto Sans Thai", sans-serif', "th", "ltr"),
}


def _get_language_font_config(target_language: str) -> tuple[str, str, str, str]:
    if target_language in LANGUAGE_FONT_MAP:
        return LANGUAGE_FONT_MAP[target_language]
    low = target_language.lower()
    rtl_hints = ("arabic", "urdu", "persian", "farsi", "hebrew", "pashto", "sindhi", "kashmiri", "kurdish", "yiddish")
    if any(h in low for h in rtl_hints):
        return ("Noto+Sans+Arabic:wght@400;600;700", '"Noto Sans Arabic", "Noto Sans", sans-serif', "ar", "rtl")
    return ("Noto+Sans:wght@400;600;700", '"Noto Serif", "Noto Sans", "Noto Sans CJK SC", sans-serif', "en", "ltr")


def build_html_and_pdf(
    job_dir: Path,
    book_title: str,
    target_language: str,
    batches_dir: Path,
) -> dict:
    batch_files = sorted(batches_dir.glob("batch_*.md"))
    if not batch_files:
        raise ValueError("No translated batches found yet.")

    combined_md_parts = []
    for bf in batch_files:
        content = bf.read_text(encoding="utf-8").strip()
        if content:
            combined_md_parts.append(content)

    combined_md = "\n\n".join(combined_md_parts)
    md_path = job_dir / "translated.md"
    md_path.write_text(combined_md, encoding="utf-8")

    body_html = markdown.markdown(
        combined_md,
        extensions=["extra", "sane_lists", "nl2br"],
    )

    safe_title = html.escape(book_title)
    safe_lang = html.escape(target_language)
    font_query, font_family, lang_code, text_dir = _get_language_font_config(target_language)

    full_html = f"""<!DOCTYPE html>
<html lang="{lang_code}" dir="{text_dir}">
<head>
  <meta charset="UTF-8" />
  <title>{safe_title} ({safe_lang})</title>
  <style>
    @page {{
      size: A4;
      margin: 22mm 18mm 22mm 18mm;
    }}
    body {{
      font-family: {font_family};
      font-size: 12.5pt;
      line-height: 1.85;
      color: #1a1a1a;
      max-width: 100%;
      margin: 0;
      padding: 0;
    }}
    .title-page {{
      text-align: center;
      padding: 60mm 10mm 20mm 10mm;
      page-break-after: always;
    }}
    .title-page h1 {{
      font-size: 24pt;
      margin-bottom: 12pt;
      color: #111;
    }}
    .title-page p {{
      font-size: 13pt;
      color: #555;
    }}
    h1, h2, h3 {{
      color: #111;
      page-break-after: avoid;
      margin-top: 18pt;
      margin-bottom: 8pt;
    }}
    h1 {{ font-size: 18pt; border-bottom: 1px solid #ddd; padding-bottom: 4pt; }}
    h2 {{ font-size: 15pt; }}
    h3 {{ font-size: 13pt; }}
    p {{
      margin: 0 0 10pt 0;
      text-align: justify;
    }}
    blockquote {{
      margin: 12pt 16pt;
      padding: 8pt 14pt;
      border-left: 3pt solid #8b5cf6;
      background: #f8f7fc;
      font-weight: 600;
      page-break-inside: avoid;
    }}
    hr {{
      border: none;
      border-top: 1px solid #ddd;
      margin: 16pt 0;
    }}
  </style>
</head>
<body>
  <div class="title-page">
    <h1>{safe_title}</h1>
    <p>{safe_lang} Translation</p>
  </div>
  <main>
    {body_html}
  </main>
</body>
</html>
"""

    html_path = job_dir / "translated.html"
    pdf_path = job_dir / "translated.pdf"
    render_html_to_pdf_file(full_html, html_path, pdf_path)

    return {
        "md_path": str(md_path),
        "html_path": str(html_path),
        "pdf_path": str(pdf_path),
        "batches_included": len(batch_files),
    }


def build_docx_from_markdown(md_text: str, docx_path: Path, book_title: str) -> Path:
    from docx import Document

    doc = Document()
    doc.add_heading(book_title, level=0)

    for raw_line in md_text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("<!--"):
            continue
        if line.startswith("### "):
            doc.add_heading(line[4:].strip(), level=3)
        elif line.startswith("## "):
            doc.add_heading(line[3:].strip(), level=2)
        elif line.startswith("# "):
            doc.add_heading(line[2:].strip(), level=1)
        elif line.startswith("> "):
            p = doc.add_paragraph(line[2:].strip())
            p.paragraph_format.left_indent = 360000  # ~0.4 inch
        elif line == "---":
            doc.add_paragraph("────────────────────")
        else:
            doc.add_paragraph(line)

    doc.save(str(docx_path))
    return docx_path


def render_html_to_pdf_file(html_content: str, html_path: Path, pdf_path: Path) -> Path:
    html_path.write_text(html_content, encoding="utf-8")

    # Prefer WeasyPrint (Pango/HarfBuzz): ~10x faster, ~40MB RAM, zero Chromium /dev/shm crashes
    try:
        from weasyprint import HTML as WeasyHTML
        WeasyHTML(string=html_content, base_url=str(html_path.parent)).write_pdf(str(pdf_path))
        if pdf_path.exists():
            return pdf_path
    except ImportError:
        pass

    chrome = find_chrome()
    if not chrome:
        raise RuntimeError("Neither WeasyPrint nor Chrome/Chromium was found for PDF rendering.")
    cmd = [
        chrome,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--disable-dev-shm-usage",
        f"--print-to-pdf={pdf_path}",
        "--print-to-pdf-no-header",
        html_path.resolve().as_uri(),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    if result.returncode != 0 or not pdf_path.exists():
        raise RuntimeError(f"PDF rendering failed: {result.stderr or result.stdout}")
    return pdf_path


def extract_pdf_tables_to_csv(
    pdf_path: Path,
    model: str = "gemini-3.5-flash-lite",
    api_key: Optional[str] = None,
) -> str:
    client = genai.Client(api_key=api_key) if api_key else genai.Client()
    pdf_b64 = base64.b64encode(pdf_path.read_bytes()).decode("utf-8")
    prompt = (
        "You are an expert financial and document data extractor.\n"
        "Extract ALL tabular data (such as bank statement transactions, invoices, or tables) from this PDF.\n"
        "Output ONLY valid RFC-4180 CSV with a single clean header row and one row per transaction/record.\n"
        "Do NOT wrap in markdown code fences. Do NOT include any explanation or preamble."
    )
    interaction = client.interactions.create(
        model=model,
        input=[
            {"type": "document", "data": pdf_b64, "mime_type": "application/pdf"},
            {"type": "text", "text": prompt},
        ],
        store=False,
    )
    text = (interaction.output_text or "").strip()
    if text.startswith("```"):
        lines = text.splitlines()
        text = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:]).strip()
    if not text:
        raise RuntimeError("No tabular data could be extracted from the PDF.")
    return text


