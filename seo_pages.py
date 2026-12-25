"""Data-driven SSR SEO route registry for UltraSizePDF (ultrasizepdf.com).

Every public tool route gets:
- Unique <title> (50-60 chars)
- Unique <meta name="description"> (140-155 chars)
- Unique single <h1> and route-specific hero subtitle
- Pre-configured tool state (tab, language, style, top tool card, KB preset)
- 3 route-specific steps, pricing/specs or Indian exam KB table
- Optional Unicode before/after preview for Indic translator pages
- 5 route-specific FAQs (rendered visibly AND mirrored 1:1 in FAQPage JSON-LD)
- 5-6 related internal links
"""

from __future__ import annotations

import html
import json
from typing import Any

SITE_URL = "https://ultrasizepdf.com"
LASTMOD = "2026-12-24"
INDEXNOW_KEY = "ultrasizepdf9f4c2a8e7b1d6c3a9e5f0b2d4a8c1e7f"

# Reusable high-information-gain tables
TRANSLATOR_PRICING_TABLE = {
    "title": "Transparent Pay-Per-PDF Pricing & Output Specs",
    "headers": ["Quality Tier", "Minimum (Included Pages)", "Extra Page Rate", "Best For"],
    "rows": [
        ["Standard", "₹37 (up to 100 pages)", "₹0.37 / page", "Fast translation of large books & digital PDFs"],
        ["Balanced", "₹37 (up to 33 pages)", "₹1.12 / page", "Scanned books, multi-column layouts & complex fonts"],
        ["Pro / Scholar", "₹37 (up to 17 pages)", "₹2.17 / page", "Sanskrit verses, academic papers & dense scans"],
        ["Ultra Precision", "₹37 (up to 13 pages)", "₹2.84 / page", "Faded historical scans, legal & archival documents"],
    ],
}

EXAM_KB_TABLE = {
    "title": "Indian Exam & Government Portal Photo / PDF Size Limits",
    "headers": ["Portal / Exam", "Document Type", "Max File Size", "Recommended Dimensions"],
    "rows": [
        ["SSC (CGL / CHSL / GD)", "Passport Photo / Signature", "20 KB – 50 KB / 10 – 20 KB", "3.5 × 4.5 cm (200×230 px)"],
        ["UPSC (CSE / NDA / CDS)", "Photo & Signature / Photo ID PDF", "20 KB – 300 KB (JPG) / 300 KB (PDF)", "350×350 px to 1000×1000 px"],
        ["IBPS / SBI PO & Clerk", "Passport Photo / Signature / Thumb", "20 KB – 50 KB / 10 – 20 KB", "200×230 px / 140×60 px"],
        ["NTA NEET / JEE Main", "Passport Photo / Postcard / PDF", "10 KB – 200 KB / 50 – 300 KB", "4×6 inch / A4 PDF"],
        ["NSDL / UTIITSL PAN Card", "Photo / Signature / Supporting PDF", "20 KB – 50 KB / 300 KB (PDF)", "213×213 px (300 DPI)"],
        ["UIDAI Aadhaar Update", "Supporting Address / ID Proof PDF", "Under 2 MB (100–200 KB ideal)", "A4 Scan (150–200 DPI)"],
    ],
}

BANK_EXCEL_TABLE = {
    "title": "Bank Statement PDF to Excel (.xlsx / .csv) Specifications",
    "headers": ["Feature", "UltraSizePDF Support"],
    "rows": [
        ["Supported Indian & Global Banks", "SBI, HDFC, ICICI, Axis, Kotak, Canara, PNB, BOB, Union Bank & 200+ global banks"],
        ["Output Formats", "Clean Excel (.xlsx) & Tally / Zoho Books / QuickBooks-ready CSV (.csv)"],
        ["Extracted Columns", "Date, Value Date, Narration / Description, Ref / Cheque No., Debit, Credit, Balance"],
        ["Scanned & Multi-Page PDFs", "Vision-AI OCR handles scanned passbooks, multi-page statements & merged cells"],
        ["Password-Protected PDFs", "Unlock via Split/Print-to-PDF or upload decrypted statement — auto-deleted after export"],
        ["Pricing", "₹37 minimum (up to 100 pages on Standard) · ₹0.37/page after · No subscription"],
    ],
}

FREE_PDF_SPECS_TABLE = {
    "title": "Free Large PDF Tool Specifications",
    "headers": ["Specification", "Details"],
    "rows": [
        ["Cost", "100% Free — no signup, no watermark, no daily limit"],
        ["Large Book Support", "Handles 100 to 1,000+ page PDFs cleanly"],
        ["Privacy & Auto-Delete", "HTTPS encrypted transfer; temporary files purged immediately after download"],
        ["Supported Devices", "Works on Chrome, Safari, Edge, Android, iPhone, Windows & Mac"],
    ],
}

VIDEO_SPECS_TABLE = {
    "title": "Free PDF to Video & Offline Timeline Editor Specs",
    "headers": ["Feature", "Details"],
    "rows": [
        ["Cost & Watermark", "100% Free — runs locally in your browser with zero server rendering wait"],
        ["Aspect Ratios", "9:16 Vertical (Reels/Shorts/Status), 16:9 Landscape (YouTube), 1:1 Square"],
        ["Built-in Audio", "10 copyright-free synthesized background music tracks + custom MP3/WAV upload"],
        ["Timeline Editor", "Combine, trim (In/Out), resize & export up to 10 minutes — works offline"],
    ],
}


def _make_translator_page(
    path: str,
    title: str,
    description: str,
    h1: str,
    subtitle: str,
    breadcrumb: str,
    default_lang: str | None,
    source_lang: str,
    target_label: str,
    default_style: str = "direct",
    unicode_preview: tuple[str, str, str, str] | None = None,
    faqs: list[tuple[str, str]] | None = None,
    related: list[tuple[str, str]] | None = None,
) -> dict[str, Any]:
    default_faqs = faqs or [
        (
            f"Can UltraSizePDF translate scanned {source_lang} PDF books to {target_label}?",
            f"Yes. UltraSizePDF uses Vision-AI OCR to read scanned images, printed books, and digital {source_lang} PDFs (100 to 1,000+ pages) and translates them cleanly into {target_label} Unicode PDF, Word (.docx), and text.",
        ),
        (
            f"Why does Google Translate fail on large {source_lang} PDFs?",
            "Google Translate blocks PDFs over 10 MB or 300 pages and skips scanned image-only pages. UltraSizePDF splits large PDFs automatically, processes every page in parallel, and compiles a single formatted Unicode PDF.",
        ),
        (
            f"How much does it cost to translate a PDF to {target_label}?",
            "Standard tier starts at ₹37 (covers up to 100 pages) and ₹0.37 per page after 100 pages — with no monthly subscription. Higher accuracy tiers (Balanced, Pro/Scholar, Ultra Precision) also start at ₹37.",
        ),
        (
            f"Will {target_label} fonts and Unicode characters display properly?",
            f"Yes. We render output PDFs with Pango/HarfBuzz and full Noto Unicode fonts so {target_label} conjuncts, matras, and scripts never break into boxes or garbled text.",
        ),
        (
            "Are my uploaded PDFs kept private and deleted?",
            "Yes. All uploads use HTTPS encryption, are never used to train AI models, and temporary processing files are automatically purged after conversion.",
        ),
    ]
    return {
        "path": path,
        "title": title,
        "description": description,
        "h1": h1,
        "subtitle": subtitle,
        "breadcrumb": breadcrumb,
        "tab": "pdf",
        "default_lang": default_lang,
        "default_style": default_style,
        "tool_card": None,
        "preset_kb": None,
        "steps": [
            (f"1. Upload your {source_lang} PDF", "Drop any scanned book, handwritten notes, or digital PDF (even 500+ pages). Page count and exact price appear immediately."),
            (f"2. Confirm {target_label} & Quality Tier", f"Target language is pre-set to {target_label}. Choose Standard, Balanced, Pro/Scholar, or Ultra Precision and select your output mode."),
            ("3. Download Unicode PDF & Word", "AI OCR + translation runs in parallel batches. Download your clean Unicode PDF, Word (.docx), or plain text file."),
        ],
        "table": TRANSLATOR_PRICING_TABLE,
        "unicode_preview": unicode_preview,
        "faqs": default_faqs,
        "related": related or [
            ("/pdf-to-telugu", "PDF to Telugu Translator"),
            ("/pdf-to-hindi", "PDF to Hindi Translator"),
            ("/pdf-to-tamil", "PDF to Tamil Translator"),
            ("/translate-scanned-pdf", "Translate Scanned PDF"),
            ("/image-to-text", "Image to Text (OCR)"),
            ("/split-pdf", "Free Split Large PDF"),
        ],
    }


def _make_kb_image_page(
    path: str,
    kb: int,
    title: str,
    description: str,
    h1: str,
    subtitle: str,
    breadcrumb: str,
    use_cases: str,
) -> dict[str, Any]:
    return {
        "path": path,
        "title": title,
        "description": description,
        "h1": h1,
        "subtitle": subtitle,
        "breadcrumb": breadcrumb,
        "tab": "tools",
        "default_lang": "English",
        "default_style": "direct",
        "tool_card": "compress-image",
        "preset_kb": kb,
        "steps": [
            ("1. Upload Your Photo or Signature", "Select any JPG, PNG, or WebP photo from your phone or computer — no signup required."),
            (f"2. Target {kb} KB Pre-Selected", f"The exact {kb} KB target is already pre-filled (you can also type any custom KB or MB size)."),
            (f"3. Download Under {kb} KB Instantly", f"Click Compress & Download Image to get a crisp, portal-ready JPEG guaranteed under {kb} KB."),
        ],
        "table": EXAM_KB_TABLE,
        "unicode_preview": None,
        "faqs": [
            (
                f"How do I compress an image to exactly under {kb} KB?",
                f"Upload your JPG, PNG, or WebP file above. Target size is pre-set to {kb} KB — click 'Compress & Download Image' and UltraSizePDF iteratively optimizes quality and resolution to stay strictly under {kb} KB.",
            ),
            (
                f"Which Indian exams or portals require photos under {kb} KB?",
                f"A {kb} KB limit is commonly required for {use_cases}. Check the Indian Exam & Portal table above for exact KB and pixel requirements.",
            ),
            (
                f"Will my photo become blurry after compressing to {kb} KB?",
                "No. Our compressor uses binary-search JPEG optimization so it picks the highest possible visual clarity that still fits cleanly under your target KB size.",
            ),
            (
                "Is this image compressor 100% free and unlimited?",
                "Yes — compressing images to exact KB or MB on UltraSizePDF is completely free with no watermarks, no account signup, and no daily limit.",
            ),
            (
                "Are my passport photos and signatures deleted after compression?",
                "Yes. Images are processed in memory over HTTPS and never stored permanently on our servers.",
            ),
        ],
        "related": [
            ("/compress-image-to-20kb", "Compress Image to 20KB"),
            ("/compress-image-to-50kb", "Compress Image to 50KB"),
            ("/compress-image-to-100kb", "Compress Image to 100KB"),
            ("/compress-image-to-200kb", "Compress Image to 200KB"),
            ("/compress-pdf-to-200kb", "Compress PDF to 200KB"),
            ("/image-to-pdf", "Free Image to PDF"),
        ],
    }


def _make_bank_page(
    path: str,
    bank_name: str,
    short_code: str,
    title: str,
    description: str,
    h1: str,
    subtitle: str,
) -> dict[str, Any]:
    return {
        "path": path,
        "title": title,
        "description": description,
        "h1": h1,
        "subtitle": subtitle,
        "breadcrumb": f"{short_code} Statement to Excel",
        "tab": "ai",
        "default_lang": "English",
        "default_style": "direct",
        "tool_card": "bank-excel",
        "preset_kb": None,
        "steps": [
            (f"1. Upload Your {bank_name} PDF Statement", f"Upload your monthly or annual {bank_name} PDF statement (scanned or digital). If password-protected, print/save unlocked PDF first."),
            ("2. Choose Excel (.xlsx) or Tally CSV", "Pick Excel (.xlsx) for CA review or CSV (.csv) for direct import into Tally Prime, Zoho Books, or Excel."),
            ("3. Download Clean Structured Rows", "AI extracts Date, Narration, Reference No., Debit, Credit, and Running Balance into neat columns."),
        ],
        "table": BANK_EXCEL_TABLE,
        "unicode_preview": None,
        "faqs": [
            (
                f"Can UltraSizePDF convert scanned {bank_name} passbooks and PDF statements to Excel?",
                f"Yes. Our Vision-AI table extractor reads both digital e-statements and scanned {bank_name} statement PDFs, aligning multi-line narrations into single clean Excel rows.",
            ),
            (
                f"Is the exported {short_code} Excel/CSV file ready for Tally Prime and CA audits?",
                "Yes. Columns are cleanly separated into Date, Description/Narration, Ref/Cheque No., Withdrawal/Debit, Deposit/Credit, and Balance — ideal for Tally import, GST reconciliation, and ITR filing.",
            ),
            (
                f"What if my {bank_name} PDF statement is password-protected?",
                f"{bank_name} e-statements are often protected by your DOB, mobile number, or customer ID. Open the PDF in Chrome/Preview, choose Print → Save as PDF to remove the password, then upload here.",
            ),
            (
                f"How much does {short_code} bank statement to Excel conversion cost?",
                "Standard tier starts at ₹37 (covers up to 100 statement pages) and ₹0.37 per extra page — with no monthly subscription.",
            ),
            (
                "Is my financial bank statement data safe and private?",
                "Yes. All files are transferred over HTTPS, never stored permanently, never used for AI training, and auto-deleted after conversion.",
            ),
        ],
        "related": [
            ("/bank-statement-to-excel", "Bank Statement to Excel"),
            ("/pdf-to-excel", "PDF to Excel Converter"),
            ("/sbi-bank-statement-to-excel", "SBI Statement to Excel"),
            ("/hdfc-bank-statement-to-excel", "HDFC Statement to Excel"),
            ("/icici-bank-statement-to-excel", "ICICI Statement to Excel"),
            ("/axis-bank-statement-to-excel", "Axis Statement to Excel"),
        ],
    }


def _make_compress_pdf_kb_page(
    path: str,
    target_label: str,
    title: str,
    description: str,
    h1: str,
    subtitle: str,
) -> dict[str, Any]:
    return {
        "path": path,
        "title": title,
        "description": description,
        "h1": h1,
        "subtitle": subtitle,
        "breadcrumb": f"Compress PDF to {target_label}",
        "tab": "tools",
        "default_lang": "English",
        "default_style": "direct",
        "tool_card": "compress-pdf",
        "preset_kb": None,
        "steps": [
            ("1. Upload Your PDF Document", "Select your scanned mark sheet, ID proof, application form, or multi-page PDF — 100% free."),
            (f"2. Optimize Toward {target_label}", "Click Compress & Download PDF to strip duplicate objects and apply lossless PDF stream compression."),
            ("3. Upload to Portal Immediately", "Download your smaller PDF ready for government portals, email attachments, or WhatsApp."),
        ],
        "table": EXAM_KB_TABLE,
        "unicode_preview": None,
        "faqs": [
            (
                f"How do I reduce a PDF size to under {target_label} for free?",
                f"Upload your PDF in the Compress PDF box at the top of this page and click 'Compress & Download PDF'. If your scan is still above {target_label}, split unnecessary pages first or compress source images to exact KB and convert Image to PDF.",
            ),
            (
                f"Which portals require PDFs under {target_label}?",
                "UPSC, SSC, NSDL PAN, Passport Seva, EPFO, scholarship portals, and university admissions typically require PDF uploads between 100 KB, 200 KB, 300 KB, and 1 MB.",
            ),
            (
                "Does compressing a PDF ruin text readability?",
                "No. UltraSizePDF uses lossless content-stream compression so text remains sharp and legible for verification officers.",
            ),
            (
                "Is there any file count limit or watermark?",
                "No. All PDF utilities on UltraSizePDF are 100% free with zero watermarks and no signup.",
            ),
            (
                "Are my identity documents kept private?",
                "Yes. Files are processed over HTTPS and deleted automatically immediately after download.",
            ),
        ],
        "related": [
            ("/compress-pdf", "Compress Large PDF Free"),
            ("/compress-pdf-to-100kb", "Compress PDF to 100KB"),
            ("/compress-pdf-to-200kb", "Compress PDF to 200KB"),
            ("/compress-pdf-to-1mb", "Compress PDF to 1MB"),
            ("/compress-image-to-50kb", "Compress Image to 50KB"),
            ("/split-pdf", "Split PDF by Page Range"),
        ],
    }


SEO_PAGES: dict[str, dict[str, Any]] = {}


def _reg(page: dict[str, Any]) -> None:
    SEO_PAGES[page["path"]] = page


# ---------------------------------------------------------------------------
# 1. Homepage (/)
# ---------------------------------------------------------------------------
_reg(
    _make_translator_page(
        path="/",
        title="UltraSizePDF — Translate Large Scanned PDFs (100+ Languages)",
        description="Translate 100–1,000+ page scanned or digital PDF books into 100+ languages with clean Unicode PDF output. Includes OCR, Bank to Excel & free PDF tools.",
        h1="Translate Any Large PDF (Scanned or Digital)",
        subtitle="Convert any 100 to 1,000+ page PDF — scanned books, photos, or digital documents — into 100+ languages, starting at ₹37.",
        breadcrumb="Home",
        default_lang=None,  # Auto-detected from visitor country (English for India/US, local language elsewhere)
        source_lang="scanned or digital",
        target_label="100+ Languages",
        faqs=[
            (
                "Can UltraSizePDF translate 500+ page scanned PDF books?",
                "Yes. UltraSizePDF automatically splits large scanned or digital PDFs (100 to 1,000+ pages) into parallel batches, performs Vision-AI OCR and translation without skipping pages, and compiles a single formatted Unicode PDF.",
            ),
            (
                "Which languages are supported on UltraSizePDF?",
                "UltraSizePDF supports 100+ languages worldwide including English, Hindi, Telugu, Tamil, Kannada, Malayalam, Bengali, Marathi, Gujarati, Sanskrit, Spanish, French, German, Chinese, Japanese, Korean, Arabic, and Russian.",
            ),
            (
                "How much does it cost to translate a large PDF?",
                "Standard translation starts at ₹37 (covering up to 100 pages) and ₹0.37 per page after 100 pages — pay per file with no monthly subscription.",
            ),
            (
                "What payment methods are accepted in India and worldwide?",
                "In India, pay seamlessly via UPI, Cards, and NetBanking through PhonePe Payment Gateway. International visitors can pay with International Visa and Mastercard cards.",
            ),
            (
                "Are the Split, Merge, Compress Image & PDF to Video tools really free?",
                "Yes. All utilities under Free PDF Tools (Compress Image to exact KB/MB, Split, Merge, Compress PDF, Image↔PDF, PDF→JPG) and PDF to Video are 100% free with no signup.",
            ),
        ],
    )
)

# ---------------------------------------------------------------------------
# 2. Core Indic & Indian Language Translator Pages
# ---------------------------------------------------------------------------
_reg(
    _make_translator_page(
        path="/pdf-to-telugu",
        title="Translate Scanned PDF to Telugu Online — UltraSizePDF",
        description="Translate 100–1,000+ page scanned or digital PDF books to Telugu with clean Unicode PDF & Word output. Starts at ₹37 for 100 pages. No subscription.",
        h1="Translate Scanned & Large PDFs to Telugu",
        subtitle="Convert 100 to 1,000+ page English, Hindi, or Sanskrit PDF books into crystal-clear Telugu Unicode PDF & Word (.docx) starting at ₹37.",
        breadcrumb="PDF to Telugu",
        default_lang="Telugu",
        source_lang="English / Hindi / scanned",
        target_label="Telugu (తెలుగు)",
        unicode_preview=(
            "Original English / Scanned Page",
            "Chapter 1: Knowledge is the true wealth that grows when shared with others.",
            "Clean Telugu Unicode Output",
            "అధ్యాయం 1: ఇతరులతో పంచుకున్నప్పుడు పెరిగే నిజమైన సంపద జ్ఞానమే.",
        ),
        faqs=[
            (
                "PDF ni Telugu lo ela translate cheyali (How to translate a PDF to Telugu)?",
                "Upload your PDF above, keep Target Language set to Telugu, choose Standard or Balanced tier, and click Pay & Convert. UltraSizePDF reads even scanned image PDFs and exports a clean Telugu Unicode PDF and Word file.",
            ),
            (
                "Can UltraSizePDF translate 500+ page scanned English or Hindi books into Telugu?",
                "Yes. Unlike Google Translate (which blocks PDFs over 10 MB or scanned images), UltraSizePDF processes 100 to 1,000+ page scanned books in parallel batches without skipping pages.",
            ),
            (
                "Will Telugu guninthalu and vattulu (గుణింతాలు, ఒత్తులు) render cleanly in the PDF?",
                "Yes. We render every Telugu PDF using Pango/HarfBuzz and Noto Sans Telugu so all Telugu conjuncts, matras, and vattulu display perfectly on mobile, desktop, and print.",
            ),
            (
                "How much does PDF to Telugu translation cost?",
                "Standard tier is ₹37 minimum (covers up to 100 pages) and ₹0.37/page after 100 pages. Pay per book via UPI or cards — no monthly subscription.",
            ),
            (
                "Can I download the translated Telugu book in Word (.docx) format to edit?",
                "Yes. Every conversion includes downloadable Unicode PDF, editable Microsoft Word (.docx), plain text (.txt), and Markdown (.md).",
            ),
        ],
        related=[
            ("/hindi-pdf-to-telugu", "Hindi PDF to Telugu"),
            ("/sanskrit-pdf-to-telugu", "Sanskrit PDF to Telugu"),
            ("/english-pdf-to-telugu", "English PDF to Telugu"),
            ("/telugu-pdf-to-english", "Telugu PDF to English"),
            ("/pdf-to-hindi", "PDF to Hindi Translator"),
            ("/image-to-text", "Telugu Image to Text OCR"),
        ],
    )
)

_reg(
    _make_translator_page(
        path="/hindi-pdf-to-telugu",
        title="Hindi PDF to Telugu Translator Online — UltraSizePDF",
        description="Translate large scanned Hindi (Devanagari) PDF books into clean Telugu Unicode PDF & Word files. Handles 500+ pages starting at ₹37. Pay via UPI.",
        h1="Hindi PDF to Telugu Translator (Scanned & Digital)",
        subtitle="Convert large Hindi Devanagari books, spiritual texts, and scanned PDFs directly into natural Telugu Unicode PDF & Word (.docx) starting at ₹37.",
        breadcrumb="Hindi PDF to Telugu",
        default_lang="Telugu",
        source_lang="Hindi (Devanagari)",
        target_label="Telugu (తెలుగు)",
        unicode_preview=(
            "Original Hindi (Devanagari)",
            "अध्याय 1: विद्या ददाति विनयं — सच्चा ज्ञान मनुष्य को विनम्र बनाता है।",
            "Translated Telugu (తెలుగు)",
            "అధ్యాయం 1: విద్యా దదాతి వినయం — నిజమైన జ్ఞానం మనిషిని వినయవంతుడిని చేస్తుంది.",
        ),
        faqs=[
            (
                "Hindi PDF book ni Telugu loki direct ga translate cheyavacha?",
                "Yes! Upload your scanned or digital Hindi PDF above — Target Language is already set to Telugu. UltraSizePDF reads Devanagari text via Vision-AI OCR and translates directly into natural Telugu.",
            ),
            (
                "Does it work on old scanned Hindi spiritual or literary books?",
                "Yes. For faded or dense Devanagari scans, pick the Balanced or Pro / Scholar tier for high-accuracy OCR and literary Telugu translation.",
            ),
            (
                "Can it preserve original Hindi/Sanskrit shlokas along with Telugu meaning?",
                "Yes. Simply change Output Mode to 'Preserve verses in target script + translation' or 'Bilingual (Original text + Translation)'.",
            ),
            (
                "How long does a 200-page Hindi to Telugu PDF take?",
                "Thanks to 12× parallel batch processing, a 100–200 page PDF typically completes in just a few minutes and compiles into a single Telugu Unicode PDF.",
            ),
            (
                "What is the price for Hindi PDF to Telugu translation?",
                "Standard tier starts at ₹37 (up to 100 pages) and ₹0.37 per extra page — one-time payment via UPI/Cards with no subscription.",
            ),
        ],
        related=[
            ("/pdf-to-telugu", "PDF to Telugu Translator"),
            ("/sanskrit-pdf-to-telugu", "Sanskrit PDF to Telugu"),
            ("/pdf-to-hindi", "PDF to Hindi Translator"),
            ("/hindi-pdf-to-english", "Hindi PDF to English"),
            ("/bilingual-pdf-translator", "Bilingual PDF Translator"),
            ("/image-to-text", "Image to Text (OCR)"),
        ],
    )
)

_reg(
    _make_translator_page(
        path="/sanskrit-pdf-to-telugu",
        title="Sanskrit PDF to Telugu Translator (Shlokas) — UltraSizePDF",
        description="Translate scanned Sanskrit PDF books and shlokas into Telugu script with Telugu meaning. Preserves verses cleanly. Starts at ₹37 for up to 100 pages.",
        h1="Sanskrit PDF to Telugu Translator (Shlokas & Books)",
        subtitle="Transliterate Sanskrit shlokas into Telugu script and generate accurate Telugu meaning (తాత్పర్యం) from scanned or digital PDFs — starting at ₹37.",
        breadcrumb="Sanskrit PDF to Telugu",
        default_lang="Telugu",
        default_style="preserve_verses",
        source_lang="Sanskrit",
        target_label="Telugu (తెలుగు)",
        unicode_preview=(
            "Original Sanskrit (Devanagari)",
            "योगस्थः कुरु कर्माणि सङ्गं त्यक्त्वा धनञ्जय।",
            "Telugu Script + Meaning (తెలుగు తాత్పర్యం)",
            "యోగస్థః కురు కర్మాణి సంగం త్యక్త్వా ధనంజయ।\nతాత్పర్యం: ఓ అర్జునా! ఆసక్తిని విడిచిపెట్టి, యోగస్థితుడవై నీ కర్మలను ఆచరించుము.",
        ),
        faqs=[
            (
                "Sanskrit shlokas ni Telugu lipi (script) + arthamu tho translate chestunda?",
                "Yes! On this page, Output Mode is pre-selected to 'Preserve verses in target script + translation', so Sanskrit shlokas are rendered in Telugu script followed by clear Telugu meaning (తాత్పర్యం).",
            ),
            (
                "Which Quality Tier is best for Sanskrit Puranas, Vedas, or Stotras?",
                "For classical Sanskrit books with compound sandhi words or older Devanagari/Telugu scans, we recommend Pro / Scholar or Balanced tier for highest scholarly accuracy.",
            ),
            (
                "Can it handle 300–1,000 page scanned Sanskrit granthas?",
                "Yes. UltraSizePDF splits large scanned granthas into micro-batches, preserves chapter headings and verse numbering, and outputs a clean Unicode PDF + Word (.docx).",
            ),
            (
                "How much does Sanskrit PDF to Telugu translation cost?",
                "Every tier starts at a flat ₹37 minimum (Standard: 100 pages, Balanced: 33 pages, Pro / Scholar: 17 pages, Ultra Precision: 13 pages).",
            ),
            (
                "Can I also translate Sanskrit PDFs into English or Hindi?",
                "Yes — you can pick any of 100+ languages in the Target Language dropdown, or visit our dedicated Sanskrit to English and Sanskrit to Hindi pages.",
            ),
        ],
        related=[
            ("/pdf-to-telugu", "PDF to Telugu Translator"),
            ("/hindi-pdf-to-telugu", "Hindi PDF to Telugu"),
            ("/sanskrit-pdf-to-english", "Sanskrit PDF to English"),
            ("/sanskrit-pdf-to-hindi", "Sanskrit PDF to Hindi"),
            ("/bilingual-pdf-translator", "Bilingual PDF Translator"),
            ("/split-pdf", "Free Split Large PDF"),
        ],
    )
)

_reg(
    _make_translator_page(
        path="/pdf-to-hindi",
        title="Translate Scanned PDF to Hindi Online — UltraSizePDF",
        description="Translate 100–1,000+ page scanned or digital PDF books into Hindi with crisp Devanagari Unicode PDF & Word output. Starts at ₹37. No subscription.",
        h1="Translate Scanned & Large PDFs to Hindi",
        subtitle="Convert large English or regional scanned PDF books (100–1,000+ pages) into clean Hindi (हिन्दी) Devanagari Unicode PDF & Word (.docx) starting at ₹37.",
        breadcrumb="PDF to Hindi",
        default_lang="Hindi",
        source_lang="English / scanned",
        target_label="Hindi (हिन्दी)",
        unicode_preview=(
            "Original English / Scanned Page",
            "Chapter 1: Education empowers every citizen to build a stronger nation.",
            "Clean Hindi Devanagari Output",
            "अध्याय 1: शिक्षा प्रत्येक नागरिक को एक मजबूत राष्ट्र बनाने के लिए सशक्त बनाती है।",
        ),
        faqs=[
            (
                "PDF ko Hindi mein kaise translate karein (How to translate a PDF to Hindi)?",
                "Upload your scanned or digital PDF above, keep Target Language as Hindi, select your Quality Tier, and click Pay & Convert. You will get a clean Hindi Devanagari PDF and Word (.docx) file.",
            ),
            (
                "Kya scanned English book PDF (500+ pages) Hindi mein translate ho sakti hai?",
                "Yes! UltraSizePDF is built specifically for large scanned books (100 to 1,000+ pages) where Google Translate fails due to the 10 MB file limit.",
            ),
            (
                "Will Hindi matras (मात्राएँ) and half-letters render properly in the output PDF?",
                "Yes. We use HarfBuzz text shaping and Noto Sans Devanagari fonts so every Hindi conjunct and matra renders cleanly for reading and printing.",
            ),
            (
                "How much does PDF to Hindi translation cost?",
                "Standard tier costs ₹37 minimum (up to 100 pages) and ₹0.37 per page after 100 pages — pay per file via UPI, Cards, or NetBanking.",
            ),
            (
                "Can I get both English and Hindi side by side (Bilingual PDF)?",
                "Yes. Select 'Bilingual (Original text + Translation)' under Output Mode to keep original paragraphs alongside the Hindi translation.",
            ),
        ],
        related=[
            ("/english-pdf-to-hindi", "English PDF to Hindi"),
            ("/hindi-pdf-to-english", "Hindi PDF to English"),
            ("/sanskrit-pdf-to-hindi", "Sanskrit PDF to Hindi"),
            ("/pdf-to-marathi", "PDF to Marathi Translator"),
            ("/pdf-to-telugu", "PDF to Telugu Translator"),
            ("/image-to-text", "Hindi Image to Text OCR"),
        ],
    )
)

_reg(
    _make_translator_page(
        path="/pdf-to-tamil",
        title="Translate Scanned PDF to Tamil Online — UltraSizePDF",
        description="Translate 100–1,000+ page scanned or digital PDF books into Tamil with clean Unicode PDF & Word output. Starts at ₹37 for 100 pages. Pay via UPI.",
        h1="Translate Scanned & Large PDFs to Tamil",
        subtitle="Convert large scanned or digital PDF books into clean Tamil (தமிழ்) Unicode PDF & Word (.docx) without broken fonts — starting at ₹37.",
        breadcrumb="PDF to Tamil",
        default_lang="Tamil",
        source_lang="English / scanned",
        target_label="Tamil (தமிழ்)",
        unicode_preview=(
            "Original English / Scanned Page",
            "Chapter 1: Learning without thought is labor lost; wisdom grows through reflection.",
            "Clean Tamil Unicode Output",
            "அத்தியாயம் 1: சிந்தனையற்ற கல்வி பயனற்றது; ஆழ்ந்த சிந்தனையின் வழியே அறிவு வளர்கிறது.",
        ),
        faqs=[
            (
                "PDF-ஐ தமிழில் எவ்வாறு மொழிபெயர்ப்பது (How to translate PDF to Tamil)?",
                "Upload your PDF above, keep Target Language set to Tamil, pick Standard or Balanced quality, and click Pay & Convert to download a clean Tamil Unicode PDF and Word file.",
            ),
            (
                "Does UltraSizePDF work on scanned Tamil/English image PDFs?",
                "Yes. Vision-AI OCR reads scanned pages, textbooks, and notes up to 1,000+ pages without skipping content.",
            ),
            (
                "Will Tamil Unicode letters render properly without boxes?",
                "Yes. Our PDF engine uses Pango/HarfBuzz with Noto Sans Tamil so all Tamil uyir-mei characters render crisply.",
            ),
            (
                "How much does PDF to Tamil translation cost?",
                "Standard tier starts at ₹37 (covers up to 100 pages) and ₹0.37/page after 100 pages. No monthly subscription.",
            ),
            (
                "Can I translate Tamil PDFs into English too?",
                "Yes — switch Target Language to English or visit our Tamil PDF to English page.",
            ),
        ],
        related=[
            ("/tamil-pdf-to-english", "Tamil PDF to English"),
            ("/pdf-to-telugu", "PDF to Telugu Translator"),
            ("/pdf-to-malayalam", "PDF to Malayalam Translator"),
            ("/pdf-to-kannada", "PDF to Kannada Translator"),
            ("/translate-scanned-pdf", "Translate Scanned PDF"),
            ("/image-to-text", "Tamil Image to Text OCR"),
        ],
    )
)

_reg(
    _make_translator_page(
        path="/pdf-to-kannada",
        title="Translate Scanned PDF to Kannada Online — UltraSizePDF",
        description="Translate 100–1,000+ page scanned or digital PDF books to Kannada with clean Unicode PDF & Word output. Starts at ₹37 for 100 pages. No subscription.",
        h1="Translate Scanned & Large PDFs to Kannada",
        subtitle="Convert large scanned or digital PDF books into crisp Kannada (ಕನ್ನಡ) Unicode PDF & Word (.docx) starting at ₹37.",
        breadcrumb="PDF to Kannada",
        default_lang="Kannada",
        source_lang="English / scanned",
        target_label="Kannada (ಕನ್ನಡ)",
        unicode_preview=(
            "Original English / Scanned Page",
            "Chapter 1: True knowledge brings humility, clarity, and service to society.",
            "Clean Kannada Unicode Output",
            "ಅಧ್ಯಾಯ 1: ನಿಜವಾದ ಜ್ಞಾನವು ವಿನಯ, ಸ್ಪಷ್ಟತೆ ಮತ್ತು ಸಮಾಜ ಸೇವೆಯನ್ನು ತರುತ್ತದೆ.",
        ),
        faqs=[
            (
                "PDF ಅನ್ನು ಕನ್ನಡಕ್ಕೆ ಹೇಗೆ ಅನುವಾದಿಸುವುದು (How to translate PDF to Kannada)?",
                "Upload your PDF above with Target Language pre-set to Kannada, choose your tier, and download a formatted Kannada Unicode PDF and Word (.docx) file.",
            ),
            (
                "Does Kannada ottakshara (ಒತ್ತಕ್ಷರ) render accurately in the generated PDF?",
                "Yes. We use HarfBuzz complex script shaping with Noto Sans Kannada so every Kannada conjunct renders cleanly.",
            ),
            (
                "Can I translate 300+ page scanned books into Kannada?",
                "Yes. UltraSizePDF splits large books into parallel batches and compiles all pages into one clean Kannada PDF.",
            ),
            (
                "What is the price for PDF to Kannada translation?",
                "Standard tier starts at ₹37 (up to 100 pages) and ₹0.37/page after 100 pages — pay per file via UPI or cards.",
            ),
            (
                "Are my PDF files private?",
                "Yes. All uploads are HTTPS encrypted, never used for AI training, and auto-deleted after conversion.",
            ),
        ],
        related=[
            ("/pdf-to-telugu", "PDF to Telugu Translator"),
            ("/pdf-to-tamil", "PDF to Tamil Translator"),
            ("/pdf-to-malayalam", "PDF to Malayalam Translator"),
            ("/pdf-to-marathi", "PDF to Marathi Translator"),
            ("/translate-large-pdf", "Translate Large PDF"),
            ("/image-to-text", "Image to Text (OCR)"),
        ],
    )
)

_reg(
    _make_translator_page(
        path="/pdf-to-malayalam",
        title="Translate Scanned PDF to Malayalam Online — UltraSizePDF",
        description="Translate 100–1,000+ page scanned or digital PDF books to Malayalam with clean Unicode PDF & Word output. Starts at ₹37 for 100 pages. No signup.",
        h1="Translate Scanned & Large PDFs to Malayalam",
        subtitle="Convert large scanned or digital PDF books into clean Malayalam (മലയാളം) Unicode PDF & Word (.docx) starting at ₹37.",
        breadcrumb="PDF to Malayalam",
        default_lang="Malayalam",
        source_lang="English / scanned",
        target_label="Malayalam (മലയാളം)",
        unicode_preview=(
            "Original English / Scanned Page",
            "Chapter 1: Reading great books opens new worlds of wisdom and empathy.",
            "Clean Malayalam Unicode Output",
            "അധ്യായം 1: മഹത്തായ പുസ്തകങ്ങൾ വായിക്കുന്നത് അറിവിന്റെയും സഹാനുഭൂതിയുടെയും പുതിയ ലോകങ്ങൾ തുറക്കുന്നു.",
        ),
        related=[
            ("/pdf-to-tamil", "PDF to Tamil Translator"),
            ("/pdf-to-kannada", "PDF to Kannada Translator"),
            ("/pdf-to-telugu", "PDF to Telugu Translator"),
            ("/pdf-to-hindi", "PDF to Hindi Translator"),
            ("/translate-scanned-pdf", "Translate Scanned PDF"),
            ("/image-to-text", "Image to Text (OCR)"),
        ],
    )
)

_reg(
    _make_translator_page(
        path="/pdf-to-marathi",
        title="Translate Scanned PDF to Marathi Online — UltraSizePDF",
        description="Translate 100–1,000+ page scanned or digital PDF books into Marathi with clean Devanagari Unicode PDF & Word output. Starts at ₹37 for 100 pages.",
        h1="Translate Scanned & Large PDFs to Marathi",
        subtitle="Convert large scanned or digital PDF books into clean Marathi (मराठी) Devanagari Unicode PDF & Word (.docx) starting at ₹37.",
        breadcrumb="PDF to Marathi",
        default_lang="Marathi",
        source_lang="English / Hindi / scanned",
        target_label="Marathi (मराठी)",
        unicode_preview=(
            "Original English / Scanned Page",
            "Chapter 1: Hard work and discipline turn ordinary goals into great achievements.",
            "Clean Marathi Unicode Output",
            "प्रकरण १: कठोर परिश्रम आणि शिस्त सामान्य उद्दिष्टांना मोठ्या यशात रूपांतरित करतात.",
        ),
        related=[
            ("/pdf-to-hindi", "PDF to Hindi Translator"),
            ("/pdf-to-gujarati", "PDF to Gujarati Translator"),
            ("/pdf-to-kannada", "PDF to Kannada Translator"),
            ("/pdf-to-telugu", "PDF to Telugu Translator"),
            ("/translate-large-pdf", "Translate Large PDF"),
            ("/image-to-text", "Image to Text (OCR)"),
        ],
    )
)

_reg(
    _make_translator_page(
        path="/pdf-to-bengali",
        title="Translate Scanned PDF to Bengali Online — UltraSizePDF",
        description="Translate 100–1,000+ page scanned or digital PDF books into Bengali (বাংলা) with clean Unicode PDF & Word output. Starts at ₹37 for 100 pages.",
        h1="Translate Scanned & Large PDFs to Bengali",
        subtitle="Convert large scanned or digital PDF books into crisp Bengali (বাংলা) Unicode PDF & Word (.docx) starting at ₹37.",
        breadcrumb="PDF to Bengali",
        default_lang="Bengali",
        source_lang="English / Hindi / scanned",
        target_label="Bengali (বাংলা)",
        unicode_preview=(
            "Original English / Scanned Page",
            "Chapter 1: Knowledge illuminates the mind just as sunrise illuminates the earth.",
            "Clean Bengali Unicode Output",
            "অধ্যায় ১: সূর্যোদয় যেমন পৃথিবীকে আলোকিত করে, জ্ঞান তেমনি মনকে আলোকিত করে।",
        ),
        related=[
            ("/pdf-to-hindi", "PDF to Hindi Translator"),
            ("/pdf-to-marathi", "PDF to Marathi Translator"),
            ("/pdf-to-gujarati", "PDF to Gujarati Translator"),
            ("/pdf-to-telugu", "PDF to Telugu Translator"),
            ("/translate-scanned-pdf", "Translate Scanned PDF"),
            ("/image-to-text", "Image to Text (OCR)"),
        ],
    )
)

_reg(
    _make_translator_page(
        path="/pdf-to-gujarati",
        title="Translate Scanned PDF to Gujarati Online — UltraSizePDF",
        description="Translate 100–1,000+ page scanned or digital PDF books to Gujarati (ગુજરાતી) with clean Unicode PDF & Word output. Starts at ₹37 for 100 pages.",
        h1="Translate Scanned & Large PDFs to Gujarati",
        subtitle="Convert large scanned or digital PDF books into clean Gujarati (ગુજરાતી) Unicode PDF & Word (.docx) starting at ₹37.",
        breadcrumb="PDF to Gujarati",
        default_lang="Gujarati",
        source_lang="English / Hindi / scanned",
        target_label="Gujarati (ગુજરાતી)",
        unicode_preview=(
            "Original English / Scanned Page",
            "Chapter 1: Truth and perseverance are the strongest pillars of lifelong success.",
            "Clean Gujarati Unicode Output",
            "પ્રકરણ ૧: સત્ય અને ખંત જીવનભરની સફળતાના સૌથી મજબૂત આધારસ્તંભ છે.",
        ),
        related=[
            ("/pdf-to-hindi", "PDF to Hindi Translator"),
            ("/pdf-to-marathi", "PDF to Marathi Translator"),
            ("/pdf-to-bengali", "PDF to Bengali Translator"),
            ("/pdf-to-telugu", "PDF to Telugu Translator"),
            ("/translate-large-pdf", "Translate Large PDF"),
            ("/image-to-text", "Image to Text (OCR)"),
        ],
    )
)

# ---------------------------------------------------------------------------
# 3. High-Intent Global & Directional Translator Expansion Pages
# ---------------------------------------------------------------------------
_reg(
    _make_translator_page(
        path="/translate-large-pdf",
        title="Translate Large PDF Over 10MB (500+ Pages) — UltraSizePDF",
        description="Translate large PDFs over 10MB and 300–1,000+ pages where Google Translate fails. Supports 100+ languages with clean Unicode PDF & Word export.",
        h1="Translate Large PDFs Over 10MB (100–1,000+ Pages)",
        subtitle="No 10 MB limit and no 300-page cutoff — upload huge scanned or digital PDF books and translate every page into 100+ languages starting at ₹37.",
        breadcrumb="Translate Large PDF",
        default_lang=None,
        source_lang="large (10MB–500+ page)",
        target_label="100+ Languages",
        related=[
            ("/translate-scanned-pdf", "Translate Scanned PDF"),
            ("/bilingual-pdf-translator", "Bilingual PDF Translator"),
            ("/english-pdf-to-hindi", "English PDF to Hindi"),
            ("/english-pdf-to-telugu", "English PDF to Telugu"),
            ("/split-pdf", "Split Large PDF Free"),
            ("/compress-pdf", "Compress Large PDF Free"),
        ],
    )
)

_reg(
    _make_translator_page(
        path="/translate-scanned-pdf",
        title="Translate Scanned PDF Online (OCR + 100+ Languages)",
        description="Translate scanned image-only PDFs, photographed books, and handwritten notes using Vision-AI OCR into 100+ languages. Export clean PDF & Word.",
        h1="Translate Scanned PDF Online (Vision-AI OCR)",
        subtitle="Turn image-only scanned PDFs, photographed textbooks, and old books into searchable, translated Unicode PDFs & Word (.docx) in 100+ languages.",
        breadcrumb="Translate Scanned PDF",
        default_lang=None,
        source_lang="scanned image-only",
        target_label="100+ Languages",
        related=[
            ("/translate-large-pdf", "Translate Large PDF"),
            ("/bilingual-pdf-translator", "Bilingual PDF Translator"),
            ("/pdf-to-telugu", "PDF to Telugu"),
            ("/pdf-to-hindi", "PDF to Hindi"),
            ("/image-to-text", "Image to Text (OCR)"),
            ("/bank-statement-to-excel", "Bank Statement to Excel"),
        ],
    )
)

_reg(
    _make_translator_page(
        path="/bilingual-pdf-translator",
        title="Bilingual PDF Translator (Side-by-Side) — UltraSizePDF",
        description="Create side-by-side / paragraph-by-paragraph bilingual PDFs with original text and translation in 100+ languages. Ideal for books, law & study.",
        h1="Bilingual PDF Translator (Original + Translation)",
        subtitle="Keep every original paragraph paired with its translation in 100+ languages — ideal for language learners, legal documents, and classical books.",
        breadcrumb="Bilingual PDF Translator",
        default_lang=None,
        default_style="bilingual",
        source_lang="scanned or digital",
        target_label="Bilingual Output",
        related=[
            ("/translate-large-pdf", "Translate Large PDF"),
            ("/translate-scanned-pdf", "Translate Scanned PDF"),
            ("/sanskrit-pdf-to-telugu", "Sanskrit PDF to Telugu"),
            ("/sanskrit-pdf-to-english", "Sanskrit PDF to English"),
            ("/hindi-pdf-to-english", "Hindi PDF to English"),
            ("/english-pdf-to-hindi", "English PDF to Hindi"),
        ],
    )
)

_reg(
    _make_translator_page(
        path="/sanskrit-pdf-to-english",
        title="Sanskrit PDF to English Translator (Shlokas) — UltraSizePDF",
        description="Translate scanned Sanskrit PDF books, Vedas, and shlokas into accurate English with verse preservation. Handles 100–1,000+ pages starting at ₹37.",
        h1="Sanskrit PDF to English Translator",
        subtitle="Preserve Sanskrit verses and generate clear, scholarly English translations from scanned or digital Sanskrit PDFs — starting at ₹37.",
        breadcrumb="Sanskrit PDF to English",
        default_lang="English",
        default_style="preserve_verses",
        source_lang="Sanskrit",
        target_label="English",
        unicode_preview=(
            "Original Sanskrit (Devanagari)",
            "सत्यमेव जयते नानृतं सत्येन पन्था विततो देवयानः।",
            "English Translation",
            "Truth alone triumphs, never falsehood; through truth is the divine path laid out.",
        ),
        related=[
            ("/sanskrit-pdf-to-hindi", "Sanskrit PDF to Hindi"),
            ("/sanskrit-pdf-to-telugu", "Sanskrit PDF to Telugu"),
            ("/bilingual-pdf-translator", "Bilingual PDF Translator"),
            ("/hindi-pdf-to-english", "Hindi PDF to English"),
            ("/translate-scanned-pdf", "Translate Scanned PDF"),
            ("/image-to-text", "Sanskrit Image to Text OCR"),
        ],
    )
)

_reg(
    _make_translator_page(
        path="/sanskrit-pdf-to-hindi",
        title="Sanskrit PDF to Hindi Translator (Shlokas) — UltraSizePDF",
        description="Translate scanned Sanskrit PDF books and shlokas into simple Hindi meaning (हिन्दी भावार्थ). Preserves original shlokas cleanly. Starts at ₹37.",
        h1="Sanskrit PDF to Hindi Translator (श्लोक + हिन्दी अर्थ)",
        subtitle="Keep original Sanskrit shlokas intact and generate clear Hindi meaning (भावार्थ) from scanned or digital Sanskrit PDFs — starting at ₹37.",
        breadcrumb="Sanskrit PDF to Hindi",
        default_lang="Hindi",
        default_style="preserve_verses",
        source_lang="Sanskrit",
        target_label="Hindi (हिन्दी)",
        unicode_preview=(
            "Original Sanskrit",
            "कर्मण्येवाधिकारस्ते मा फलेषु कदाचन।",
            "Hindi Meaning (हिन्दी भावार्थ)",
            "कर्मण्येवाधिकारस्ते मा फलेषु कदाचन।\nअर्थ: तुम्हारा अधिकार केवल कर्म करने पर है, उसके फल की इच्छा पर कभी नहीं।",
        ),
        related=[
            ("/sanskrit-pdf-to-english", "Sanskrit PDF to English"),
            ("/sanskrit-pdf-to-telugu", "Sanskrit PDF to Telugu"),
            ("/pdf-to-hindi", "PDF to Hindi Translator"),
            ("/bilingual-pdf-translator", "Bilingual PDF Translator"),
            ("/translate-scanned-pdf", "Translate Scanned PDF"),
            ("/image-to-text", "Image to Text (OCR)"),
        ],
    )
)

_reg(
    _make_translator_page(
        path="/hindi-pdf-to-english",
        title="Hindi PDF to English Translator Online — UltraSizePDF",
        description="Translate scanned or digital Hindi (Devanagari) PDFs, govt orders, and books into clean English PDF & Word (.docx). Starts at ₹37 for 100 pages.",
        h1="Hindi PDF to English Translator (Scanned & Digital)",
        subtitle="Convert scanned Hindi books, official notices, legal papers, and digital PDFs into clean English PDF & Word (.docx) starting at ₹37.",
        breadcrumb="Hindi PDF to English",
        default_lang="English",
        source_lang="Hindi (Devanagari)",
        target_label="English",
        unicode_preview=(
            "Original Hindi PDF",
            "यह दस्तावेज़ सभी संबंधित विभागों के लिए तत्काल प्रभाव से लागू होगा।",
            "Translated English Output",
            "This document shall take effect immediately for all concerned departments.",
        ),
        related=[
            ("/english-pdf-to-hindi", "English PDF to Hindi"),
            ("/pdf-to-hindi", "PDF to Hindi Translator"),
            ("/hindi-pdf-to-telugu", "Hindi PDF to Telugu"),
            ("/sanskrit-pdf-to-english", "Sanskrit PDF to English"),
            ("/telugu-pdf-to-english", "Telugu PDF to English"),
            ("/tamil-pdf-to-english", "Tamil PDF to English"),
        ],
    )
)

_reg(
    _make_translator_page(
        path="/english-pdf-to-hindi",
        title="English PDF to Hindi Translator Online — UltraSizePDF",
        description="Translate large English textbooks, study notes, and scanned PDFs into crisp Hindi Devanagari PDF & Word files. Starts at ₹37 for up to 100 pages.",
        h1="English PDF to Hindi Translator (Books & Notes)",
        subtitle="Translate English textbooks, UPSC/exam notes, and 500+ page PDFs into clear Hindi Devanagari PDF & Word (.docx) starting at ₹37.",
        breadcrumb="English PDF to Hindi",
        default_lang="Hindi",
        source_lang="English",
        target_label="Hindi (हिन्दी)",
        unicode_preview=(
            "Original English PDF",
            "The Constitution of India guarantees fundamental rights to every citizen.",
            "Translated Hindi Output",
            "भारत का संविधान प्रत्येक नागरिक को मौलिक अधिकारों की गारंटी देता है।",
        ),
        related=[
            ("/pdf-to-hindi", "PDF to Hindi Translator"),
            ("/hindi-pdf-to-english", "Hindi PDF to English"),
            ("/english-pdf-to-telugu", "English PDF to Telugu"),
            ("/bilingual-pdf-translator", "Bilingual PDF Translator"),
            ("/translate-large-pdf", "Translate Large PDF"),
            ("/compress-image-to-50kb", "Compress Photo to 50KB"),
        ],
    )
)

_reg(
    _make_translator_page(
        path="/english-pdf-to-telugu",
        title="English PDF to Telugu Translator Online — UltraSizePDF",
        description="Translate English books, study material, and large scanned PDFs into clean Telugu Unicode PDF & Word (.docx). Starts at ₹37 for up to 100 pages.",
        h1="English PDF to Telugu Translator (Books & Study PDFs)",
        subtitle="Convert English textbooks, competitive exam notes, and 500+ page PDFs into natural Telugu Unicode PDF & Word (.docx) starting at ₹37.",
        breadcrumb="English PDF to Telugu",
        default_lang="Telugu",
        source_lang="English",
        target_label="Telugu (తెలుగు)",
        unicode_preview=(
            "Original English PDF",
            "Consistent daily practice is the secret to mastering any new skill.",
            "Translated Telugu Output",
            "నిరంతర రోజువారీ అభ్యాసమే ఏ కొత్త నైపుణ్యాన్నైనా సాధించడానికి రహస్యం.",
        ),
        related=[
            ("/pdf-to-telugu", "PDF to Telugu Translator"),
            ("/telugu-pdf-to-english", "Telugu PDF to English"),
            ("/hindi-pdf-to-telugu", "Hindi PDF to Telugu"),
            ("/sanskrit-pdf-to-telugu", "Sanskrit PDF to Telugu"),
            ("/english-pdf-to-hindi", "English PDF to Hindi"),
            ("/translate-large-pdf", "Translate Large PDF"),
        ],
    )
)

_reg(
    _make_translator_page(
        path="/telugu-pdf-to-english",
        title="Telugu PDF to English Translator Online — UltraSizePDF",
        description="Translate scanned or digital Telugu PDFs, land records, and books into clean English PDF & Word (.docx). Handles 100–1,000+ pages from ₹37.",
        h1="Telugu PDF to English Translator (Scanned & Digital)",
        subtitle="Convert scanned Telugu books, documents, and notices into accurate English PDF & Word (.docx) with Vision-AI OCR — starting at ₹37.",
        breadcrumb="Telugu PDF to English",
        default_lang="English",
        source_lang="Telugu (తెలుగు)",
        target_label="English",
        unicode_preview=(
            "Original Telugu PDF",
            "ఈ పుస్తకం ప్రాచీన తెలుగు సాహిత్యం మరియు చరిత్రను వివరిస్తుంది.",
            "Translated English Output",
            "This book explains ancient Telugu literature and history.",
        ),
        related=[
            ("/pdf-to-telugu", "PDF to Telugu Translator"),
            ("/english-pdf-to-telugu", "English PDF to Telugu"),
            ("/hindi-pdf-to-english", "Hindi PDF to English"),
            ("/tamil-pdf-to-english", "Tamil PDF to English"),
            ("/translate-scanned-pdf", "Translate Scanned PDF"),
            ("/image-to-text", "Telugu Image to Text OCR"),
        ],
    )
)

_reg(
    _make_translator_page(
        path="/tamil-pdf-to-english",
        title="Tamil PDF to English Translator Online — UltraSizePDF",
        description="Translate scanned or digital Tamil PDFs, official documents, and books into accurate English PDF & Word (.docx). Starts at ₹37 for 100 pages.",
        h1="Tamil PDF to English Translator (Scanned & Digital)",
        subtitle="Convert scanned Tamil documents, books, and PDFs into clean English PDF & Word (.docx) using Vision-AI OCR — starting at ₹37.",
        breadcrumb="Tamil PDF to English",
        default_lang="English",
        source_lang="Tamil (தமிழ்)",
        target_label="English",
        unicode_preview=(
            "Original Tamil PDF",
            "இந்த நூல் தமிழ் இலக்கியத்தின் பெருமையையும் வரலாற்றையும் எடுத்துரைக்கிறது.",
            "Translated English Output",
            "This work highlights the glory and history of Tamil literature.",
        ),
        related=[
            ("/pdf-to-tamil", "PDF to Tamil Translator"),
            ("/telugu-pdf-to-english", "Telugu PDF to English"),
            ("/hindi-pdf-to-english", "Hindi PDF to English"),
            ("/translate-scanned-pdf", "Translate Scanned PDF"),
            ("/bilingual-pdf-translator", "Bilingual PDF Translator"),
            ("/image-to-text", "Tamil Image to Text OCR"),
        ],
    )
)

# ---------------------------------------------------------------------------
# 4. Image to Text (OCR)
# ---------------------------------------------------------------------------
_reg(
    {
        "path": "/image-to-text",
        "title": "Image to Text (OCR) Online — 100+ Languages | UltraSizePDF",
        "description": "Extract or translate text from book photos, handwriting, and screenshots in 100+ languages. ₹4 minimum for up to 10 images. Instant copy & .txt.",
        "h1": "Image to Text (OCR) in 100+ Languages",
        "subtitle": "Extract or translate text from book pages, handwritten notes, and screenshots — ₹4 minimum (up to 10 images), ₹0.40/image after.",
        "breadcrumb": "Image to Text (OCR)",
        "tab": "img",
        "default_lang": None,
        "default_style": "direct",
        "tool_card": None,
        "preset_kb": None,
        "steps": [
            ("1. Upload 1 or More Photos", "Drop PNG, JPG, or WebP images of book pages, receipts, or handwritten notes."),
            ("2. Choose Extract or Translate", "Extract text in the same language or translate directly into any of 100+ languages."),
            ("3. Copy or Download .txt", "Copy the extracted Unicode text in one click or download as a clean .txt file."),
        ],
        "table": {
            "title": "Image to Text (OCR) Pricing & Specs",
            "headers": ["Quality Tier", "Minimum (Up to 10 Images)", "Extra Image Rate", "Best For"],
            "rows": [
                ["Standard", "₹4 (up to 10 images)", "₹0.40 / image", "Clear printed book pages & screenshots"],
                ["Balanced", "₹12 (up to 10 images)", "₹1.20 / image", "Indic scripts, tables & angled phone photos"],
                ["Pro / Scholar", "₹22 (up to 10 images)", "₹2.20 / image", "Handwriting, Sanskrit & complex layouts"],
                ["Ultra Precision", "₹29 (up to 10 images)", "₹2.90 / image", "Faded historical pages & archival photos"],
            ],
        },
        "unicode_preview": None,
        "faqs": [
            (
                "Can UltraSizePDF extract Hindi, Telugu, Tamil, and handwritten text from images?",
                "Yes. Our Vision-AI OCR accurately extracts printed and handwritten text across English, Hindi, Telugu, Tamil, Kannada, Malayalam, Bengali, Marathi, Arabic, Chinese, Japanese, and 100+ languages.",
            ),
            (
                "How much does Image to Text OCR cost?",
                "Standard tier starts at just ₹4 for up to 10 images (₹0.40 per image after 10). No subscription required.",
            ),
            (
                "Can I upload 20–50 book page photos and get a single Word (.docx) file?",
                "Yes! Switch to the AI Converters tab and use Batch Image to Text to combine 20–50 photos into one formatted Word (.docx) or .txt document.",
            ),
            (
                "Can it both OCR and translate an image in one step?",
                "Yes. Change Mode to 'Extract & Translate' and choose your Target Language from 100+ languages.",
            ),
            (
                "Are my uploaded photos stored on your servers?",
                "No. Uploaded images are processed over HTTPS solely for OCR and deleted automatically.",
            ),
        ],
        "related": [
            ("/translate-scanned-pdf", "Translate Scanned PDF"),
            ("/pdf-to-telugu", "PDF to Telugu"),
            ("/pdf-to-hindi", "PDF to Hindi"),
            ("/pdf-to-excel", "PDF to Excel"),
            ("/image-to-pdf", "Free Image to PDF"),
            ("/compress-image-to-50kb", "Compress Image to 50KB"),
        ],
    }
)

# ---------------------------------------------------------------------------
# 5. AI Converters: PDF to Excel & Bank Statement to Excel (+ 6 Bank Pages)
# ---------------------------------------------------------------------------
_reg(
    {
        "path": "/pdf-to-excel",
        "title": "PDF to Excel (.xlsx / .csv) AI Converter — UltraSizePDF",
        "description": "Convert scanned or digital PDF tables, invoices, and financial reports into clean Excel (.xlsx) or CSV spreadsheets using Vision-AI. From ₹37.",
        "h1": "PDF to Excel (.xlsx & .csv) AI Converter",
        "subtitle": "Extract complex tables, invoices, and scanned financial PDFs into clean, formula-ready Excel (.xlsx) or CSV spreadsheets — starting at ₹37.",
        "breadcrumb": "PDF to Excel",
        "tab": "ai",
        "default_lang": "English",
        "default_style": "direct",
        "tool_card": "bank-excel",
        "preset_kb": None,
        "steps": [
            ("1. Upload Any PDF With Tables", "Upload scanned or digital invoices, financial reports, price lists, or bank statements."),
            ("2. Select .xlsx or .csv & Tier", "Choose Excel (.xlsx) or CSV (.csv) and pick Standard or Balanced accuracy."),
            ("3. Download Clean Spreadsheet", "Receive neatly aligned rows and columns ready for Excel, Google Sheets, or Tally."),
        ],
        "table": BANK_EXCEL_TABLE,
        "unicode_preview": None,
        "faqs": [
            (
                "Can UltraSizePDF convert scanned PDF tables to Excel?",
                "Yes. Unlike basic PDF-to-Excel tools that fail on scanned documents, our Vision-AI reads scanned tables, borderless rows, and multi-page spreadsheets accurately.",
            ),
            (
                "Does it preserve numbers, dates, and column alignment?",
                "Yes. Every table row is mapped into structured columns so you can run SUM formulas, pivot tables, or import straight into accounting software.",
            ),
            (
                "Can I convert Indian bank statement PDFs into Tally-ready Excel/CSV?",
                "Yes — we support SBI, HDFC, ICICI, Axis, Kotak, Canara, and 200+ banks with clean Date, Narration, Debit, Credit, and Balance columns.",
            ),
            (
                "How much does PDF to Excel conversion cost?",
                "Standard tier starts at ₹37 (up to 100 pages) and ₹0.37/page after 100 pages. No monthly subscription.",
            ),
            (
                "Is my financial data kept private?",
                "Yes. Uploads are encrypted over HTTPS, never used for AI training, and auto-deleted after download.",
            ),
        ],
        "related": [
            ("/bank-statement-to-excel", "Bank Statement to Excel"),
            ("/sbi-bank-statement-to-excel", "SBI Statement to Excel"),
            ("/hdfc-bank-statement-to-excel", "HDFC Statement to Excel"),
            ("/icici-bank-statement-to-excel", "ICICI Statement to Excel"),
            ("/image-to-text", "Image to Text (OCR)"),
            ("/split-pdf", "Split PDF Free"),
        ],
    }
)

_reg(
    _make_bank_page(
        path="/bank-statement-to-excel",
        bank_name="Bank",
        short_code="Bank",
        title="Bank Statement PDF to Excel (Tally CSV) — UltraSizePDF",
        description="Convert scanned or digital bank statement PDFs (SBI, HDFC, ICICI, Axis) into clean Tally/CA-ready Excel (.xlsx) & CSV. Password PDF guide included.",
        h1="Bank Statement PDF to Excel (.xlsx & Tally CSV)",
        subtitle="Convert scanned or digital bank statements (SBI, HDFC, ICICI, Axis, Kotak & global banks) into CA & Tally-ready Excel (.xlsx) or CSV — starting at ₹37.",
    )
)

_reg(
    _make_bank_page(
        path="/sbi-bank-statement-to-excel",
        bank_name="SBI (State Bank of India)",
        short_code="SBI",
        title="SBI Bank Statement PDF to Excel (.xlsx / CSV) — UltraSizePDF",
        description="Convert SBI YONO or netbanking PDF bank statements & scanned passbooks into clean Tally/CA-ready Excel (.xlsx) & CSV spreadsheets. Starts at ₹37.",
        h1="SBI Bank Statement PDF to Excel (.xlsx & CSV)",
        subtitle="Convert State Bank of India (SBI) PDF statements and scanned passbooks into clean Date, Description, Debit, Credit & Balance Excel sheets.",
    )
)

_reg(
    _make_bank_page(
        path="/hdfc-bank-statement-to-excel",
        bank_name="HDFC Bank",
        short_code="HDFC",
        title="HDFC Bank Statement PDF to Excel (.xlsx) — UltraSizePDF",
        description="Convert HDFC Bank PDF statements (savings or current account) into clean CA & Tally-ready Excel (.xlsx) or CSV spreadsheets accurately. From ₹37.",
        h1="HDFC Bank Statement PDF to Excel (.xlsx & CSV)",
        subtitle="Turn HDFC Bank e-statements and scanned PDFs into structured Excel (.xlsx) and Tally-ready CSV with multi-line narrations neatly merged.",
    )
)

_reg(
    _make_bank_page(
        path="/icici-bank-statement-to-excel",
        bank_name="ICICI Bank",
        short_code="ICICI",
        title="ICICI Bank Statement PDF to Excel (.xlsx) — UltraSizePDF",
        description="Convert ICICI Bank PDF statements into clean Excel (.xlsx) & Tally CSV files. Supports scanned & multi-page statements cleanly. Starts at ₹37.",
        h1="ICICI Bank Statement PDF to Excel (.xlsx & CSV)",
        subtitle="Extract ICICI Bank transactions cleanly into CA & Tally-ready Excel (.xlsx) or CSV — works on both digital e-statements and scanned PDFs.",
    )
)

_reg(
    _make_bank_page(
        path="/axis-bank-statement-to-excel",
        bank_name="Axis Bank",
        short_code="Axis",
        title="Axis Bank Statement PDF to Excel (.xlsx) — UltraSizePDF",
        description="Convert Axis Bank PDF statements into clean Excel (.xlsx) and Tally-ready CSV spreadsheets. Handles multi-page & scanned PDFs from ₹37.",
        h1="Axis Bank Statement PDF to Excel (.xlsx & CSV)",
        subtitle="Convert Axis Bank savings and current account PDF statements into accurate Excel (.xlsx) and CSV spreadsheets for accounting & ITR filing.",
    )
)

_reg(
    _make_bank_page(
        path="/kotak-bank-statement-to-excel",
        bank_name="Kotak Mahindra Bank",
        short_code="Kotak",
        title="Kotak Bank Statement PDF to Excel (.xlsx) — UltraSizePDF",
        description="Convert Kotak Mahindra Bank PDF statements into structured Excel (.xlsx) & Tally CSV files. Works on scanned & digital PDFs starting at ₹37.",
        h1="Kotak Bank Statement PDF to Excel (.xlsx & CSV)",
        subtitle="Convert Kotak Mahindra Bank PDF statements cleanly into Excel (.xlsx) or Tally-ready CSV with accurate Debit, Credit, and Balance columns.",
    )
)

_reg(
    _make_bank_page(
        path="/canara-bank-statement-to-excel",
        bank_name="Canara Bank",
        short_code="Canara",
        title="Canara Bank Statement to Excel (.xlsx) — UltraSizePDF",
        description="Convert Canara Bank PDF statements and scanned passbooks into clean Tally & CA-ready Excel (.xlsx) or CSV spreadsheets accurately. Starts at ₹37.",
        h1="Canara Bank Statement PDF to Excel (.xlsx & CSV)",
        subtitle="Extract Canara Bank PDF statement tables cleanly into Excel (.xlsx) or CSV — supports both digital statements and scanned passbooks.",
    )
)

# ---------------------------------------------------------------------------
# 6. Free PDF & Exact-KB Image Tools
# ---------------------------------------------------------------------------
_reg(
    {
        "path": "/compress-image",
        "title": "Compress Image to Exact KB / MB Free — UltraSizePDF",
        "description": "Compress JPG, PNG & WebP photos to exact size (20KB, 50KB, 100KB, 200KB, 300KB or MB) for SSC, UPSC, NEET, PAN & visa forms. 100% free, no signup.",
        "h1": "Compress Image to Exact Size (KB / MB) — Free",
        "subtitle": "Shrink passport photos, signatures, and documents under 20KB, 50KB, 100KB, 200KB, 300KB, or any custom KB/MB size — 100% free.",
        "breadcrumb": "Compress Image (KB/MB)",
        "tab": "tools",
        "default_lang": "English",
        "default_style": "direct",
        "tool_card": "compress-image",
        "preset_kb": 100,
        "steps": [
            ("1. Upload Photo or Signature", "Choose any JPG, PNG, or WebP file from your mobile or computer."),
            ("2. Tap a Preset or Enter Custom KB/MB", "Pick 20KB, 50KB, 100KB, 200KB, 300KB, 1MB — or type any exact size."),
            ("3. Download Optimized Image", "Download a clear, portal-ready JPEG guaranteed under your target file size."),
        ],
        "table": EXAM_KB_TABLE,
        "unicode_preview": None,
        "faqs": [
            (
                "Can I compress a photo to an exact KB limit like 20KB, 50KB, or 100KB?",
                "Yes. Tap any quick preset button (20KB, 50KB, 100KB, 200KB, 300KB, 1MB) or enter any custom KB/MB target and click Compress & Download Image.",
            ),
            (
                "Does this work for SSC, UPSC, IBPS, NEET, and PAN card uploads?",
                "Yes. Our exact-KB compressor is designed specifically for Indian government job portals, college admissions, and visa applications.",
            ),
            (
                "What image formats are supported?",
                "You can upload JPG, JPEG, PNG, or WebP images; the output is saved as a widely accepted, portal-compatible JPEG.",
            ),
            (
                "Is it 100% free with no watermarks?",
                "Yes — completely free, unlimited, no signup, and zero watermarks.",
            ),
            (
                "Are my photos deleted after download?",
                "Yes. Photos are processed in memory over HTTPS and never stored on our servers.",
            ),
        ],
        "related": [
            ("/compress-image-to-20kb", "Compress Image to 20KB"),
            ("/compress-image-to-50kb", "Compress Image to 50KB"),
            ("/compress-image-to-100kb", "Compress Image to 100KB"),
            ("/compress-image-to-200kb", "Compress Image to 200KB"),
            ("/compress-pdf", "Compress Large PDF Free"),
            ("/image-to-pdf", "Image to PDF Free"),
        ],
    }
)

_reg(
    _make_kb_image_page(
        path="/compress-image-to-20kb",
        kb=20,
        title="Compress Image to 20KB Online (Signature) — UltraSizePDF",
        description="Compress signature & passport photos strictly under 20KB online for free. Ideal for SSC, IBPS, SBI, UPSC, and PAN card application forms.",
        h1="Compress Image to 20KB Online (Free)",
        subtitle="Resize signatures and small photos strictly under 20KB for SSC, IBPS, SBI, UPSC & PAN card portals — 100% free, no signup.",
        breadcrumb="Compress Image to 20KB",
        use_cases="SSC signature uploads (10–20 KB), IBPS/SBI signatures, and NSDL PAN card signatures",
    )
)

_reg(
    _make_kb_image_page(
        path="/compress-image-to-50kb",
        kb=50,
        title="Compress Image to 50KB Online Free (Passport Photo)",
        description="Compress passport photos under 50KB online for free without losing clarity. Perfect for SSC, IBPS, SBI, PAN card & college forms. No signup.",
        h1="Compress Image to 50KB Online (Passport Photo)",
        subtitle="Shrink passport photos and documents strictly under 50KB for SSC, IBPS, SBI, PAN card, and college applications — 100% free.",
        breadcrumb="Compress Image to 50KB",
        use_cases="SSC passport photos (20–50 KB), IBPS/SBI photos, and PAN card applications",
    )
)

_reg(
    _make_kb_image_page(
        path="/compress-image-to-100kb",
        kb=100,
        title="Compress Image to 100KB Online Free — UltraSizePDF",
        description="Reduce JPG, PNG & WebP images under 100KB online for free while keeping text and faces sharp. Ideal for govt portals, visas & job applications.",
        h1="Compress Image to 100KB Online (Free)",
        subtitle="Reduce photos and scanned documents under 100KB cleanly without losing clarity — 100% free, instant download, no signup.",
        breadcrumb="Compress Image to 100KB",
        use_cases="state PSC forms, university admissions, scholarship portals, and ID uploads",
    )
)

_reg(
    _make_kb_image_page(
        path="/compress-image-to-200kb",
        kb=200,
        title="Compress Image to 200KB Online Free — UltraSizePDF",
        description="Compress photos, mark sheets, and scanned documents strictly under 200KB online for free without losing clarity. Built for NEET, JEE, UPSC & visas.",
        h1="Compress Image to 200KB Online (Free)",
        subtitle="Compress photos, certificates, and scanned documents cleanly under 200KB for NEET, JEE, UPSC, and online portals — 100% free.",
        breadcrumb="Compress Image to 200KB",
        use_cases="NTA NEET / JEE Main passport & postcard photos (10–200 KB) and UPSC uploads",
    )
)

_reg(
    {
        "path": "/compress-pdf",
        "title": "Compress Large PDF Online Free (No Watermark) — UltraSizePDF",
        "description": "Reduce large PDF file size online for free without losing text quality. Ideal for WhatsApp, email, and government portals. No signup required.",
        "h1": "Compress Large PDF Online — 100% Free",
        "subtitle": "Shrink large PDF documents cleanly for WhatsApp, email, and portal uploads — 100% free with zero watermarks and no signup.",
        "breadcrumb": "Compress PDF",
        "tab": "tools",
        "default_lang": "English",
        "default_style": "direct",
        "tool_card": "compress-pdf",
        "preset_kb": None,
        "steps": [
            ("1. Upload Your Large PDF", "Select any PDF document from your computer or phone — no account needed."),
            ("2. Click Compress & Download PDF", "Our server compresses PDF streams and removes redundant metadata cleanly."),
            ("3. Share or Upload Anywhere", "Download your smaller PDF instantly with original text sharpness intact."),
        ],
        "table": FREE_PDF_SPECS_TABLE,
        "unicode_preview": None,
        "faqs": [
            ("Is UltraSizePDF's PDF compressor completely free?", "Yes — 100% free with no signup, no daily cap, and no watermarks."),
            ("Does compressing a PDF lower text clarity?", "No. We apply lossless PDF stream compression so text stays razor-sharp."),
            ("Can I compress PDFs to 100KB, 200KB, or 1MB for govt portals?", "Yes. Check our dedicated 100KB, 200KB, and 1MB PDF guides below or compress right here."),
            ("Can it handle 500+ page large PDF books?", "Yes. UltraSizePDF is engineered specifically for large multi-hundred-page PDFs."),
            ("Are my files deleted automatically?", "Yes. All files are transferred over HTTPS and deleted immediately after download."),
        ],
        "related": [
            ("/compress-pdf-to-100kb", "Compress PDF to 100KB"),
            ("/compress-pdf-to-200kb", "Compress PDF to 200KB"),
            ("/compress-pdf-to-1mb", "Compress PDF to 1MB"),
            ("/split-pdf", "Split PDF Free"),
            ("/merge-pdf", "Merge PDF Free"),
            ("/compress-image-to-50kb", "Compress Image to 50KB"),
        ],
    }
)

_reg(
    _make_compress_pdf_kb_page(
        path="/compress-pdf-to-100kb",
        target_label="100KB",
        title="Compress PDF to 100KB Online Free — UltraSizePDF",
        description="Shrink PDF documents toward 100KB online for free with no watermark or signup. Ideal for Indian govt job portals, PAN, and scholarship uploads.",
        h1="Compress PDF to 100KB Online (Free)",
        subtitle="Optimize PDF certificates, ID proofs, and forms toward 100KB cleanly — 100% free, no signup, instant download.",
    )
)

_reg(
    _make_compress_pdf_kb_page(
        path="/compress-pdf-to-200kb",
        target_label="200KB",
        title="Compress PDF to 200KB Online Free — UltraSizePDF",
        description="Reduce PDF file size toward 200KB online for free without watermarks or signup. Built for UPSC, SSC, NEET, EPFO, and college portal uploads.",
        h1="Compress PDF to 200KB Online (Free)",
        subtitle="Shrink scanned mark sheets and documents toward 200KB for UPSC, SSC, NEET, and portal uploads — 100% free.",
    )
)

_reg(
    _make_compress_pdf_kb_page(
        path="/compress-pdf-to-1mb",
        target_label="1MB",
        title="Compress PDF to 1MB Online Free — UltraSizePDF",
        description="Reduce large PDFs under 1MB online for free with no watermark. Great for Aadhaar, Passport Seva, email attachments & university portals.",
        h1="Compress PDF to 1MB Online (Free)",
        subtitle="Shrink multi-page PDFs under 1MB cleanly for Aadhaar, Passport Seva, visa portals, and email — 100% free.",
    )
)

_reg(
    {
        "path": "/split-pdf",
        "title": "Split Large PDF by Page Range Free — UltraSizePDF",
        "description": "Split large 500+ page PDFs by exact page range online for free. Extract chapters or single pages instantly with no signup and no watermarks.",
        "h1": "Split Large PDF by Page Range — 100% Free",
        "subtitle": "Extract any page range or chapter from a 100 to 1,000+ page PDF in seconds — 100% free, no signup, no watermarks.",
        "breadcrumb": "Split PDF",
        "tab": "tools",
        "default_lang": "English",
        "default_style": "direct",
        "tool_card": "split-pdf",
        "preset_kb": None,
        "steps": [
            ("1. Upload Your Large PDF", "Choose any PDF (even 500+ pages) from your device."),
            ("2. Enter Start & End Page", "Type the exact page range you want to extract (e.g., pages 1 to 25)."),
            ("3. Download Split PDF", "Click Split & Download PDF to get your extracted pages immediately."),
        ],
        "table": FREE_PDF_SPECS_TABLE,
        "unicode_preview": None,
        "faqs": [
            ("Can I split a 500+ page PDF book by chapter?", "Yes. Enter the start and end page numbers for any chapter and download it as a separate PDF instantly."),
            ("Does splitting a PDF reduce image or text quality?", "No. Splitting copies original PDF pages losslessly with 100% original quality."),
            ("Is Split PDF completely free?", "Yes — 100% free, unlimited, no signup, and no watermarks."),
            ("Can I split a PDF before translating only one chapter?", "Yes! Split the exact chapter you need for free, then upload it to our PDF Translator."),
            ("Are my uploaded PDFs kept private?", "Yes. Files are processed over HTTPS and deleted right after download."),
        ],
        "related": [
            ("/merge-pdf", "Merge PDFs Free"),
            ("/compress-pdf", "Compress PDF Free"),
            ("/pdf-to-jpg", "PDF to JPG Free"),
            ("/image-to-pdf", "Image to PDF Free"),
            ("/translate-large-pdf", "Translate Large PDF"),
            ("/pdf-to-video", "PDF to Video Free"),
        ],
    }
)

_reg(
    {
        "path": "/merge-pdf",
        "title": "Merge Multiple PDF Files Online Free — UltraSizePDF",
        "description": "Combine 2 or more PDF files into a single clean document online for free. Fast, HTTPS encrypted, no signup, and zero watermarks on UltraSizePDF.",
        "h1": "Merge Multiple PDF Files Online — 100% Free",
        "subtitle": "Combine multiple PDF documents, chapters, or scanned certificates into one clean PDF file — 100% free with no signup.",
        "breadcrumb": "Merge PDF",
        "tab": "tools",
        "default_lang": "English",
        "default_style": "direct",
        "tool_card": "merge-pdf",
        "preset_kb": None,
        "steps": [
            ("1. Select 2 or More PDFs", "Pick all the PDF files you want to combine from your computer or phone."),
            ("2. Click Merge & Download PDF", "UltraSizePDF joins your files cleanly in order with zero quality loss."),
            ("3. Save Combined PDF", "Download your single merged PDF ready for sharing or portal upload."),
        ],
        "table": FREE_PDF_SPECS_TABLE,
        "unicode_preview": None,
        "faqs": [
            ("How many PDF files can I merge at once?", "You can select and merge multiple PDF files in one click with no signup required."),
            ("Does merging PDFs compress or blur my pages?", "No. Merging preserves 100% of your original text, fonts, and image resolution."),
            ("Is Merge PDF 100% free without watermarks?", "Yes — completely free with zero watermarks."),
            ("Can I compress the merged PDF afterwards?", "Yes. Use our free Compress PDF tool right on the same page if you need a smaller file size."),
            ("Are my merged documents deleted from the server?", "Yes. All temporary files are deleted automatically after download."),
        ],
        "related": [
            ("/split-pdf", "Split PDF Free"),
            ("/compress-pdf", "Compress PDF Free"),
            ("/image-to-pdf", "Image to PDF Free"),
            ("/pdf-to-jpg", "PDF to JPG Free"),
            ("/compress-pdf-to-200kb", "Compress PDF to 200KB"),
            ("/translate-large-pdf", "Translate Large PDF"),
        ],
    }
)

_reg(
    {
        "path": "/image-to-pdf",
        "title": "Image to PDF Converter Online Free (JPG/PNG) — UltraSizePDF",
        "description": "Combine JPG, PNG & WebP photos into a single clean PDF online for free. No watermarks, no signup, HTTPS encrypted, works on mobile & desktop.",
        "h1": "Image to PDF Converter — 100% Free",
        "subtitle": "Turn 1 or more JPG, PNG, or WebP photos into a single crisp PDF document instantly — 100% free, no signup, no watermarks.",
        "breadcrumb": "Image to PDF",
        "tab": "tools",
        "default_lang": "English",
        "default_style": "direct",
        "tool_card": "image-to-pdf",
        "preset_kb": None,
        "steps": [
            ("1. Select Your Photos", "Choose 1 or more JPG, PNG, or WebP images from your phone or PC."),
            ("2. Click Convert Images to PDF", "Each image is cleanly placed on its own PDF page with proper orientation."),
            ("3. Download Your PDF", "Save your combined PDF immediately — zero watermarks."),
        ],
        "table": FREE_PDF_SPECS_TABLE,
        "unicode_preview": None,
        "faqs": [
            ("Can I combine multiple JPG and PNG photos into one PDF?", "Yes. Select as many photos as you need and UltraSizePDF combines them into a single clean PDF."),
            ("Does Image to PDF work on mobile phones?", "Yes — works smoothly on Android Chrome and iPhone Safari with no app install."),
            ("Can I reduce the photo sizes before converting to PDF?", "Yes. Use our Compress Image to 50KB/100KB tool right above to keep your final PDF lightweight."),
            ("Is Image to PDF free without watermarks?", "Yes — 100% free with zero watermarks and no signup."),
            ("Are my images kept private?", "Yes. All uploads use HTTPS encryption and are deleted after download."),
        ],
        "related": [
            ("/pdf-to-jpg", "PDF to JPG Free"),
            ("/compress-image-to-100kb", "Compress Image to 100KB"),
            ("/compress-pdf", "Compress PDF Free"),
            ("/merge-pdf", "Merge PDFs Free"),
            ("/image-to-text", "Image to Text (OCR)"),
            ("/split-pdf", "Split PDF Free"),
        ],
    }
)

_reg(
    {
        "path": "/pdf-to-jpg",
        "title": "PDF to JPG Converter Online Free (ZIP) — UltraSizePDF",
        "description": "Convert every page of a PDF into high-quality JPG images bundled in a ZIP online for free. No signup, no watermark, works on large PDFs.",
        "h1": "PDF to JPG Converter — 100% Free",
        "subtitle": "Export every page of your PDF as crisp, high-resolution JPG images bundled in a single ZIP download — 100% free, no signup.",
        "breadcrumb": "PDF to JPG",
        "tab": "tools",
        "default_lang": "English",
        "default_style": "direct",
        "tool_card": "pdf-to-jpg",
        "preset_kb": None,
        "steps": [
            ("1. Upload Your PDF", "Select any PDF document you want to convert into individual page images."),
            ("2. Click Convert PDF to JPG (ZIP)", "UltraSizePDF renders every page cleanly into high-quality JPG images."),
            ("3. Download ZIP Archive", "Extract all JPG page images instantly on phone or desktop."),
        ],
        "table": FREE_PDF_SPECS_TABLE,
        "unicode_preview": None,
        "faqs": [
            ("How are multiple PDF pages downloaded?", "All converted JPG pages are neatly numbered (page_001.jpg, page_002.jpg...) inside a single ZIP file."),
            ("What image quality is exported?", "Pages are rendered at crisp, readable resolution ideal for sharing on WhatsApp, slides, or portal uploads."),
            ("Is PDF to JPG completely free?", "Yes — 100% free with no watermarks and no signup."),
            ("Can I compress the exported JPGs under 50KB or 100KB?", "Yes. Use our free Compress Image to Exact KB tool on the same page."),
            ("Are uploaded PDFs deleted automatically?", "Yes. Temporary files are removed right after your ZIP download completes."),
        ],
        "related": [
            ("/image-to-pdf", "Image to PDF Free"),
            ("/split-pdf", "Split PDF Free"),
            ("/compress-pdf", "Compress PDF Free"),
            ("/compress-image-to-100kb", "Compress Image to 100KB"),
            ("/image-to-text", "Image to Text (OCR)"),
            ("/pdf-to-video", "PDF to Video Free"),
        ],
    }
)

# ---------------------------------------------------------------------------
# 7. Free PDF to Video & Text to Video
# ---------------------------------------------------------------------------
_reg(
    {
        "path": "/pdf-to-video",
        "title": "Free PDF to Video Maker (Reels & Shorts) — UltraSizePDF",
        "description": "Convert any PDF into animated slide videos with 10 copyright-free music tracks & a 10-min offline timeline editor. 100% free in your browser.",
        "h1": "Free PDF to Video Maker (Reels, Shorts & Slides)",
        "subtitle": "Turn any PDF into animated slide videos with 10 built-in copyright-free music tracks and a local 10-minute offline timeline editor — 100% free.",
        "breadcrumb": "PDF to Video",
        "tab": "video",
        "default_lang": "English",
        "default_style": "direct",
        "tool_card": None,
        "preset_kb": None,
        "steps": [
            ("1. Drop Your PDF (or Enter Text)", "Upload any PDF up to 30 MB to auto-extract up to 20 clean slides — or edit slide text manually in 100+ languages."),
            ("2. Pick Format, Theme & Music", "Choose 9:16 Reels/Shorts or 16:9 YouTube, pick a visual theme, and preview 10 built-in copyright-free tracks."),
            ("3. Export & Edit on Offline Timeline", "Generate your video locally in-browser and combine/trim/resize up to 10 minutes on the offline Timeline Editor."),
        ],
        "table": VIDEO_SPECS_TABLE,
        "unicode_preview": None,
        "faqs": [
            ("Is PDF to Video 100% free with no account required?", "Yes. Rendering happens locally inside your browser using HTML5 Canvas + Web Audio, so it is completely free with no signup."),
            ("Can I use the built-in background music on YouTube and Instagram Reels?", "Yes. All 10 built-in music tracks are synthesized live in your browser and are 100% copyright-free."),
            ("Does the 10-minute Video Timeline Editor work offline?", "Yes! Once the page loads, our Service Worker caches the tool so you can trim, resize (9:16, 16:9, 1:1), and export videos locally without uploading to any server."),
            ("What if my PDF is a scanned image book?", "Translate or OCR it first in the PDF Translator tab, then click 'Send to Video Maker' in one tap!"),
            ("Which languages work in PDF to Video slides?", "All 100+ languages supported by your device fonts — including English, Hindi, Telugu, Tamil, Spanish, Chinese, Japanese, and Arabic."),
        ],
        "related": [
            ("/text-to-video", "Text to Video Maker Free"),
            ("/translate-large-pdf", "Translate Large PDF"),
            ("/split-pdf", "Split PDF Free"),
            ("/pdf-to-jpg", "PDF to JPG Free"),
            ("/image-to-text", "Image to Text (OCR)"),
            ("/compress-pdf", "Compress PDF Free"),
        ],
    }
)

_reg(
    {
        "path": "/text-to-video",
        "title": "Free Text to Video Maker (Shorts & Reels) — UltraSizePDF",
        "description": "Turn study notes, quotes, or PDF text into animated 9:16 Reels & 16:9 YouTube videos with copyright-free music locally in your browser. 100% free.",
        "h1": "Free Text & PDF to Video Maker",
        "subtitle": "Convert text lines, study notes, or PDFs into beat-synced slide videos with copyright-free music and a 10-minute offline timeline editor — 100% free.",
        "breadcrumb": "Text to Video",
        "tab": "video",
        "default_lang": "English",
        "default_style": "direct",
        "tool_card": "manual-video-text",
        "preset_kb": None,
        "steps": [
            ("1. Paste Your Text (One Slide Per Line)", "Type or paste quotes, study notes, or scripts in any of 100+ languages — or drop a PDF."),
            ("2. Pick 9:16 or 16:9 & Free Music", "Choose your aspect ratio, color theme, slide timing, and one of 10 copyright-free tracks (or upload MP3/WAV)."),
            ("3. Generate & Download Locally", "Render your video right inside your browser with audio-reactive equalizer bars and download instantly."),
        ],
        "table": VIDEO_SPECS_TABLE,
        "unicode_preview": None,
        "faqs": [
            ("How do I turn plain text into a Reels or YouTube Shorts video for free?", "Click '+ Add / Edit Text Manually' (opened automatically on this page), paste one slide per line, pick 9:16 Vertical + a free music track, and click Generate."),
            ("Are the 10 built-in music tracks copyright-free?", "Yes. They are synthesized locally via Web Audio API — safe for YouTube Shorts, Instagram Reels, and WhatsApp Status."),
            ("Can I combine multiple text videos into a longer 10-minute video?", "Yes. Click '+ Add Clip to Timeline' after generating clips to stitch, trim, and resize up to 10 minutes."),
            ("Does this upload my videos to a server?", "No. Everything runs 100% locally in your browser and even works offline."),
            ("What video format is downloaded?", "MP4 on supported browsers (Safari/Chrome/Edge) or WebM fallback."),
        ],
        "related": [
            ("/pdf-to-video", "PDF to Video Maker Free"),
            ("/translate-large-pdf", "Translate Large PDF"),
            ("/image-to-text", "Image to Text (OCR)"),
            ("/split-pdf", "Split PDF Free"),
            ("/merge-pdf", "Merge PDF Free"),
            ("/compress-image-to-50kb", "Compress Image to 50KB"),
        ],
    }
)


def get_page_config(path: str) -> dict[str, Any]:
    return SEO_PAGES.get(path, SEO_PAGES["/"])


def _category_for_page(page: dict[str, Any]) -> tuple[str, str]:
    tab = page["tab"]
    if tab == "pdf":
        return ("PDF Translators", f"{SITE_URL}/translate-large-pdf")
    if tab == "img":
        return ("OCR & Image Tools", f"{SITE_URL}/image-to-text")
    if tab == "ai":
        return ("AI Converters", f"{SITE_URL}/bank-statement-to-excel")
    if tab == "video":
        return ("PDF to Video", f"{SITE_URL}/pdf-to-video")
    return ("Free PDF & Image Tools", f"{SITE_URL}/compress-pdf")


def build_json_ld(page: dict[str, Any]) -> str:
    canonical = f"{SITE_URL}{page['path']}" if page["path"] != "/" else f"{SITE_URL}/"
    breadcrumbs = [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE_URL}/"}
    ]
    if page["path"] != "/":
        cat_name, cat_url = _category_for_page(page)
        if cat_url != canonical:
            breadcrumbs.append(
                {"@type": "ListItem", "position": 2, "name": cat_name, "item": cat_url}
            )
            breadcrumbs.append(
                {"@type": "ListItem", "position": 3, "name": page["breadcrumb"], "item": canonical}
            )
        else:
            breadcrumbs.append(
                {"@type": "ListItem", "position": 2, "name": page["breadcrumb"], "item": canonical}
            )

    is_free = page["tab"] in ("tools", "video")
    price_val = "0" if is_free else ("4" if page["tab"] == "img" else "37")

    graph: list[dict[str, Any]] = [
        {
            "@type": "WebApplication",
            "name": f"UltraSizePDF — {page['breadcrumb']}" if page["path"] != "/" else "UltraSizePDF",
            "url": canonical,
            "applicationCategory": "UtilitiesApplication",
            "operatingSystem": "All",
            "description": page["description"],
            "offers": {
                "@type": "Offer",
                "price": price_val,
                "priceCurrency": "INR",
            },
            "publisher": {
                "@type": "Organization",
                "name": "OneSideLabs (UltraSizePDF)",
                "url": SITE_URL,
            },
        },
        {
            "@type": "BreadcrumbList",
            "itemListElement": breadcrumbs,
        },
        {
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": q,
                    "acceptedAnswer": {"@type": "Answer", "text": a},
                }
                for q, a in page["faqs"]
            ],
        },
    ]
    if page["path"] == "/":
        graph.append(
            {
                "@type": "Organization",
                "name": "UltraSizePDF (OneSideLabs)",
                "url": SITE_URL,
                "logo": f"{SITE_URL}/static/apple-touch-icon.png",
                "email": "support@ultrasizepdf.com",
                "contactPoint": {
                    "@type": "ContactPoint",
                    "telephone": "+91-7799111599",
                    "contactType": "customer support",
                    "email": "support@ultrasizepdf.com",
                    "areaServed": "Worldwide",
                },
            }
        )
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)


def _render_domain_guide_block(page: dict[str, Any]) -> str:
    esc = html.escape
    path = page["path"]
    tab = page["tab"]
    title = "Large PDFs" if path == "/" else esc(page["breadcrumb"])

    if tab == "pdf":
        return f"""
        <section class="seo-section">
          <h2>Why Choose UltraSizePDF for {title}?</h2>
          <p class="seo-prose">Standard online PDF translators break down as soon as you upload a real-world book or archival scan. Most free tools cap uploads at 10 MB or 300 pages, strip out scanned image pages entirely, or corrupt complex Indic and global Unicode scripts (such as Telugu guninthalu, Hindi/Sanskrit matras, Tamil uyir-mei conjuncts, and Arabic right-to-left ligatures). UltraSizePDF was engineered from the ground up to solve full-book document translation without subscriptions.</p>
          <p class="seo-prose">When you upload your PDF, UltraSizePDF automatically splits large 100 to 1,000+ page books into micro-batches and processes up to 12 batches in parallel using Vision-AI OCR and translation. Every page is read visually — meaning even skewed book photos, two-column scans, footnotes, and Sanskrit/Devanagari verses are captured without summarizing or skipping pages. Finally, our Pango/HarfBuzz rendering engine compiles a crisp, searchable Unicode PDF along with editable Microsoft Word (.docx), plain text (.txt), and Markdown (.md) exports.</p>
          <p class="seo-prose">Want a deeper technical walkthrough? Read our pillar guides on <a href="/guides/translate-500-page-scanned-pdf-book">translating 500-page scanned PDF books</a> and <a href="/guides/bilingual-verse-preserving-pdf-translation">bilingual &amp; verse-preserving PDF translation</a>.</p>
        </section>"""

    if tab == "ai":
        return f"""
        <section class="seo-section">
          <h2>Built for Multi-Line Narrations, CA Audits &amp; Tally Prime ({title})</h2>
          <p class="seo-prose">Traditional PDF-to-Excel converters fail badly on Indian and international bank statements because bank PDFs frequently wrap transaction narrations across 2 to 4 lines, shift column alignments across page breaks, or come as scanned passbooks. When those rows break in Excel, accountants waste hours manually fixing Debit/Credit splits and running balance formulas.</p>
          <p class="seo-prose">UltraSizePDF uses Vision-AI table reconstruction to read each statement page visually, stitch wrapped narrations into a single clean row, and map Date, Value Date, Narration/Description, Reference/Cheque No., Debit, Credit, and Running Balance into structured columns. Export directly to Microsoft Excel (.xlsx) for CA audits and ITR filing, or CSV (.csv) for direct import into Tally Prime, Zoho Books, and QuickBooks. If your e-statement is password-protected (common with SBI, HDFC, ICICI, Axis, Kotak, and Canara), simply open it in Chrome or Preview, choose <strong>Print → Save as PDF</strong> to save an unlocked copy, and upload here. Read our full <a href="/guides/convert-indian-bank-statement-pdf-to-excel">Indian Bank Statement PDF to Excel Guide</a>.</p>
        </section>"""

    if tab == "tools":
        return f"""
        <section class="seo-section">
          <h2>Exact-KB Optimization &amp; Portal Compliance ({title})</h2>
          <p class="seo-prose">Government exam portals (SSC CGL/CHSL, UPSC CSE, IBPS/SBI PO, NTA NEET, JEE Main), NSDL/UTIITSL PAN card forms, and UIDAI Aadhaar portals enforce strict maximum file size limits — rejecting uploads that are even 1 KB over the threshold. Generic compressors either shrink photos too aggressively (making signatures unreadable) or stop above the portal limit.</p>
          <p class="seo-prose">UltraSizePDF's free compression and PDF utilities are engineered for zero-friction portal compliance. Our exact-KB image compressor runs binary-search JPEG optimization to preserve maximum face and signature clarity while staying strictly under 20 KB, 50 KB, 100 KB, 200 KB, or any custom size. Our Split, Merge, Compress PDF, Image-to-PDF, and PDF-to-JPG tools handle 500+ page documents completely free over HTTPS with automatic deletion and zero watermarks. See our complete <a href="/guides/ssc-upsc-photo-signature-size-kb-chart">SSC &amp; UPSC Photo/Signature KB Size Chart</a>.</p>
        </section>"""

    if tab == "img":
        return """
        <section class="seo-section">
          <h2>High-Accuracy Vision-AI OCR for Printed &amp; Handwritten Pages</h2>
          <p class="seo-prose">Standard OCR tools struggle with angled smartphone photos of book pages, curved textbook spines, mixed English + Indic scripts, and handwritten study notes. UltraSizePDF uses modern Vision-AI models that read layout, punctuation, and complex Indic diacritics accurately across 100+ languages.</p>
          <p class="seo-prose">Whether you need to digitize a single textbook page or extract 20–50 book photos into a single Word (.docx) document via our Batch Image OCR converter, you pay only for what you use (starting at ₹4 for up to 10 images) with no monthly subscription. Learn more in our <a href="/guides/convert-scanned-telugu-hindi-sanskrit-pdf-to-text">Scanned Telugu, Hindi &amp; Sanskrit OCR Guide</a>.</p>
        </section>"""

    return """
        <section class="seo-section">
          <h2>100% Local In-Browser Rendering &amp; Offline 10-Minute Timeline Editor</h2>
          <p class="seo-prose">Most online PDF-to-Video tools watermark your clips, limit you to 30 seconds, or force paid monthly plans because they render video on expensive cloud servers. UltraSizePDF flips that model: your PDF slides, beat-reactive equalizer bars, 10 copyright-free synthesized background music tracks, and 10-minute trim/resize timeline all render locally inside your own browser using HTML5 Canvas, Web Audio, and MediaRecorder.</p>
          <p class="seo-prose">Because zero video processing happens on our servers, the tool stays 100% free, keeps your private study notes on your own device, and even works offline once loaded via our Service Worker. Export crisp 9:16 vertical clips for YouTube Shorts, Instagram Reels, and WhatsApp Status, or 16:9 widescreen presentations for YouTube.</p>
        </section>"""


def _render_homepage_all_tools_grid() -> str:
    return """
        <section class="seo-section" aria-label="All UltraSizePDF Tools">
          <h2>All Tools on UltraSizePDF</h2>
          <div class="all-tools-grid">
            <a class="tool-cat-card" href="/translate-large-pdf">
              <div class="tool-cat-top">
                <span class="tool-cat-icon">📚</span>
                <span class="badge-paid">FROM ₹37</span>
              </div>
              <h3>Large PDF Translator</h3>
              <p>Translate 100–1,000+ page scanned or digital books into Telugu, Hindi, Sanskrit, Tamil &amp; 100+ languages with clean Unicode PDF &amp; Word export.</p>
            </a>
            <a class="tool-cat-card" href="/bank-statement-to-excel">
              <div class="tool-cat-top">
                <span class="tool-cat-icon">📊</span>
                <span class="badge-paid">FROM ₹4 / ₹37</span>
              </div>
              <h3>AI OCR &amp; Finance</h3>
              <p>Image to Text OCR (₹4 / 10 images), Batch Photos → Word, and SBI/HDFC/ICICI/Axis Bank Statement PDF → Tally/CA-ready Excel (.xlsx &amp; .csv).</p>
            </a>
            <a class="tool-cat-card" href="/compress-image-to-50kb">
              <div class="tool-cat-top">
                <span class="tool-cat-icon">⚡</span>
                <span class="badge-free">FREE</span>
              </div>
              <h3>Free PDF &amp; Image Tools</h3>
              <p>Compress Image to exact 20KB, 50KB, 100KB, or 200KB for SSC/UPSC/PAN, plus free Compress PDF, Split, Merge, Image↔PDF &amp; PDF→JPG.</p>
            </a>
            <a class="tool-cat-card" href="/pdf-to-video">
              <div class="tool-cat-top">
                <span class="tool-cat-icon">🎬</span>
                <span class="badge-free">FREE</span>
              </div>
              <h3>Free PDF to Video</h3>
              <p>Turn PDFs or notes into 9:16 Reels/Shorts &amp; 16:9 YouTube slide videos with 10 copyright-free music tracks &amp; a 10-min offline timeline editor.</p>
            </a>
          </div>
        </section>"""


def render_below_fold_html(page: dict[str, Any]) -> str:
    esc = html.escape

    all_tools_html = _render_homepage_all_tools_grid() if page["path"] == "/" else ""

    # 1. Three route-specific steps
    steps_html = "".join(
        f'<div class="seo-step"><h3>{esc(st_title)}</h3><p>{esc(st_desc)}</p></div>'
        for st_title, st_desc in page["steps"]
    )

    # 2. Optional Unicode before/after preview snippet (Indic translator pages)
    unicode_html = ""
    if page.get("unicode_preview"):
        src_lbl, src_txt, tgt_lbl, tgt_txt = page["unicode_preview"]
        unicode_html = f"""
        <section class="seo-section">
          <h2>Real Unicode Output Sample</h2>
          <div class="unicode-grid">
            <div class="unicode-box">
              <div class="unicode-lbl">{esc(src_lbl)}</div>
              <div class="unicode-txt">{esc(src_txt).replace(chr(10), '<br />')}</div>
            </div>
            <div class="unicode-box unicode-box-out">
              <div class="unicode-lbl">{esc(tgt_lbl)}</div>
              <div class="unicode-txt">{esc(tgt_txt).replace(chr(10), '<br />')}</div>
            </div>
          </div>
        </section>"""

    # 3. Specs / Pricing / Exam KB HTML <table>
    tbl = page["table"]
    ths = "".join(f"<th>{esc(h)}</th>" for h in tbl["headers"])
    trs = "".join(
        "<tr>" + "".join(f"<td>{esc(cell)}</td>" for cell in row) + "</tr>"
        for row in tbl["rows"]
    )
    table_html = f"""
        <section class="seo-section">
          <h2>{esc(tbl['title'])}</h2>
          <div class="table-scroll">
            <table class="seo-table">
              <thead><tr>{ths}</tr></thead>
              <tbody>{trs}</tbody>
            </table>
          </div>
        </section>"""

    # 4. Domain-specific high-information-gain prose block
    domain_html = _render_domain_guide_block(page)

    # 5. 5 Visible Route-Specific FAQs (1:1 with FAQPage JSON-LD)
    faqs_html = "".join(
        f'<details class="faq-item"><summary>{esc(q)}</summary><p>{esc(a)}</p></details>'
        for q, a in page["faqs"]
    )

    # 6. Related Internal Links
    rel_html = "".join(
        f'<a class="related-pill" href="{esc(href)}">{esc(lbl)}</a>'
        for href, lbl in page["related"]
    )

    return f"""
      <div class="seo-below-fold">
        {all_tools_html}
        <section class="seo-section">
          <h2>How It Works</h2>
          <div class="seo-steps">{steps_html}</div>
        </section>
        {unicode_html}
        {table_html}
        {domain_html}
        <section class="seo-section">
          <h2>Frequently Asked Questions</h2>
          <div class="faq-list">{faqs_html}</div>
        </section>
        <section class="seo-section">
          <h2>Related PDF &amp; Document Tools</h2>
          <div class="related-grid">{rel_html}</div>
        </section>
      </div>"""


def build_llms_txt() -> str:
    lines = [
        "# UltraSizePDF (https://ultrasizepdf.com)",
        "",
        "> UltraSizePDF is an online AI-powered large PDF translator (100–1,000+ pages, scanned or digital, 100+ languages), Image-to-Text OCR engine, Bank Statement PDF to Excel converter, free PDF/Image utility suite, and offline-capable PDF to Video maker.",
        "> Owned and operated by Uday Kumar Chakradharamahanty (OneSideLabs · UDYAM-TS-20-0219018, Hyderabad, India). Support: support@ultrasizepdf.com.",
        "",
        "## Pricing Summary",
        "- PDF Translation & OCR: Flat ₹37 minimum (Standard: up to 100 pages, ₹0.37/page after; Balanced: 33p; Pro/Scholar: 17p; Ultra Precision: 13p). Pay-per-file, no subscription.",
        "- Image to Text (OCR) & Batch Image OCR: ₹4 minimum (up to 10 images), ₹0.40/image after (Standard tier).",
        "- Bank Statement / PDF to Excel (.xlsx / .csv): ₹37 minimum (up to 100 pages).",
        "- Free Tools (Compress Image to exact KB/MB, Split PDF, Merge PDF, Compress PDF, Image↔PDF, PDF→JPG, PDF to Video + 10-min Offline Timeline Editor): 100% Free.",
        "",
        "## Key Tool Pages",
    ]
    for path, page in SEO_PAGES.items():
        url = f"{SITE_URL}{path}" if path != "/" else f"{SITE_URL}/"
        lines.append(f"- [{page['breadcrumb']}]({url}): {page['description']}")
    lines += [
        "",
        "## In-Depth Guides",
        f"- [How to Translate a 500-Page Scanned PDF Book]({SITE_URL}/guides/translate-500-page-scanned-pdf-book)",
        f"- [Convert Scanned Telugu, Hindi & Sanskrit PDFs to Unicode Text]({SITE_URL}/guides/convert-scanned-telugu-hindi-sanskrit-pdf-to-text)",
        f"- [Convert Indian Bank Statement PDFs to Tally & CA-Ready Excel]({SITE_URL}/guides/convert-indian-bank-statement-pdf-to-excel)",
        f"- [SSC, UPSC, IBPS & NEET Photo/Signature Exact KB Size Chart]({SITE_URL}/guides/ssc-upsc-photo-signature-size-kb-chart)",
        f"- [Bilingual & Verse-Preserving PDF Translation Guide]({SITE_URL}/guides/bilingual-verse-preserving-pdf-translation)",
        "",
        "## Legal & Policies",
        f"- [About Us]({SITE_URL}/about)",
        f"- [Contact Us]({SITE_URL}/contact)",
        f"- [Privacy Policy]({SITE_URL}/privacy)",
        f"- [Terms & Refund Policy]({SITE_URL}/terms)",
        f"- [XML Sitemap]({SITE_URL}/sitemap.xml)",
        "",
    ]
    return "\n".join(lines)
