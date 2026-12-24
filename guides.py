"""Five evergreen pillar SEO guides for UltraSizePDF (/guides/<slug>).

Each guide includes:
- Unique <title> (<=60 chars), unique <meta description> (140-155 chars), single <h1>
- Article + BreadcrumbList + FAQPage (1:1 with visible <details> FAQs) JSON-LD @graph
- Light-theme layout matching ultrasizepdf.com with direct links into matching tools
"""

from __future__ import annotations

import html
import json
from fastapi import APIRouter, HTTPException
from fastapi.responses import HTMLResponse

from seo_pages import LASTMOD, SITE_URL

router = APIRouter()

GUIDES: dict[str, dict] = {
    "translate-500-page-scanned-pdf-book": {
        "path": "/guides/translate-500-page-scanned-pdf-book",
        "title": "How to Translate a 500-Page Scanned PDF Book — UltraSizePDF",
        "description": "Step-by-step guide to translating 100–1,000+ page scanned PDF books when Google Translate fails (>10MB limit). Preserves Unicode fonts & chapters.",
        "h1": "How to Translate a 500-Page Scanned PDF Book Without Losing Pages",
        "breadcrumb": "Translate 500-Page Scanned PDF Book",
        "cta_href": "/translate-large-pdf",
        "cta_label": "Open Large PDF Translator (Starts at ₹37) →",
        "sections": [
            (
                "Why Google Translate & Free Tools Fail on Large Scanned Books",
                "<p>If you have ever tried uploading a 300-page or 500-page scanned book to Google Translate, you have probably hit one of three frustrating errors: <strong>\"Document exceeds 10 MB limit\"</strong>, <strong>\"Cannot translate scanned PDF\"</strong>, or a garbled output where half the pages are skipped and Indic or CJK characters turn into empty boxes.</p>"
                "<p>There are two technical reasons for this. First, scanned PDFs are actually stacks of high-resolution JPEG/PNG images wrapped inside a PDF container — there is no underlying text layer for a basic text translator to read. Second, translating 500 pages in a single AI context window causes models to silently summarize or truncate chapters after page 30–50.</p>",
            ),
            (
                "The Right Architecture: Micro-Batching + Vision-AI OCR + HarfBuzz PDF Rendering",
                "<p>To translate a full 500-page book reliably without skipping a single paragraph, three engineering steps must work together:</p>"
                "<ol>"
                "<li><strong>Automatic 3-Page Micro-Batching:</strong> Splitting a 500-page PDF into small 3-page chunks ensures the Vision-AI model reads every footnote, heading, and verse verbatim instead of summarizing.</li>"
                "<li><strong>Parallel Processing (12× Speed):</strong> Processing batches in parallel cuts total turnaround time from hours down to minutes while keeping exact page ordering intact.</li>"
                "<li><strong>Complex-Script Unicode Rendering (Pango/HarfBuzz + Noto Fonts):</strong> Standard PDF libraries break Telugu guninthalu, Hindi/Sanskrit matras, Tamil conjuncts, and Arabic ligatures. Rendering via HarfBuzz guarantees clean, print-ready Unicode PDFs plus editable Word (.docx) files.</li>"
                "</ol>",
            ),
            (
                "Step-by-Step Checklist Before Uploading a 500-Page Book",
                "<ul>"
                "<li><strong>Check Page Count &amp; Scan Quality:</strong> Clean 150–300 DPI scans work great on the <strong>Standard</strong> tier (₹37 for up to 100 pages; ₹0.37/page after — so a 500-page book costs just ₹185).</li>"
                "<li><strong>Choose the Right Tier for Old/Faded Scans:</strong> If your book has two-column layouts, yellowed pages, or dense Sanskrit/Hindi Devanagari fonts, choose <strong>Balanced</strong> or <strong>Pro / Scholar</strong> for higher OCR accuracy.</li>"
                "<li><strong>Test a Chapter First (Optional):</strong> Use our free <a href=\"/split-pdf\">Split PDF by Page Range</a> tool to extract Chapter 1 (e.g., pages 1–30), verify the style you love, and then translate the rest of the book.</li>"
                "<li><strong>Pick Your Output Mode:</strong> Choose <em>Full Translation</em> for smooth reading, <em>Bilingual</em> for side-by-side study, or <em>Preserve Verses + Translation</em> for Sanskrit shlokas and poetry.</li>"
                "<li><strong>Save Your Recovery ID:</strong> UltraSizePDF gives you an Order Recovery ID as soon as processing begins so you can resume or re-download your PDF, Word (.docx), and text files anytime.</li>"
                "</ul>",
            ),
            (
                "Cost Comparison: Pay-Per-Book vs Monthly Subscriptions",
                "<div class=\"table-scroll\"><table class=\"seo-table\"><thead><tr><th>Tool</th><th>500-Page Scanned Book</th><th>10 MB Limit?</th><th>Subscription?</th></tr></thead><tbody>"
                "<tr><td>Google Translate</td><td>Blocked (&gt;10 MB / scanned)</td><td>Yes (10 MB)</td><td>Free</td></tr>"
                "<tr><td>DeepL Pro</td><td>No Indic languages, file caps</td><td>Yes (10–30 MB)</td><td>\$10–\$30/mo</td></tr>"
                "<tr><td><strong>UltraSizePDF (Standard)</strong></td><td><strong>₹185 (~\$2.18) one-time</strong></td><td><strong>No</strong></td><td><strong>No subscription</strong></td></tr>"
                "</tbody></table></div>",
            ),
        ],
        "faqs": [
            ("Can UltraSizePDF really translate a 500+ page scanned book without skipping pages?", "Yes. UltraSizePDF splits large books into 3-page micro-batches processed in parallel, preventing AI summarization or truncation across 100 to 1,000+ pages."),
            ("How much does a 500-page PDF translation cost on UltraSizePDF?", "On Standard tier (₹37 min for 100 pages, ₹0.37/page after), a 500-page book costs ₹185 one-time — no monthly subscription."),
            ("Does it work on scanned PDFs over 50 MB or 100 MB?", "Yes. Unlike Google Translate's 10 MB cutoff, UltraSizePDF handles large scanned books and automatically splits them on the server."),
            ("Can I edit the translated book in Microsoft Word?", "Yes. Every translation includes downloadable Unicode PDF, Word (.docx), plain text (.txt), and Markdown (.md)."),
            ("What if my internet disconnects during a 500-page translation?", "Your job runs on our cloud server. Save your Order Recovery ID to check progress and download finished files anytime."),
        ],
        "related": [
            ("/translate-large-pdf", "Translate Large PDF (>10MB)"),
            ("/translate-scanned-pdf", "Translate Scanned PDF"),
            ("/pdf-to-telugu", "PDF to Telugu"),
            ("/pdf-to-hindi", "PDF to Hindi"),
            ("/split-pdf", "Free Split PDF"),
        ],
    },
    "convert-scanned-telugu-hindi-sanskrit-pdf-to-text": {
        "path": "/guides/convert-scanned-telugu-hindi-sanskrit-pdf-to-text",
        "title": "Convert Scanned Telugu, Hindi & Sanskrit PDFs to Text",
        "description": "Complete guide to Vision-AI OCR for scanned Telugu, Hindi, and Sanskrit PDF books & photos without broken guninthalu, matras, or garbled Unicode.",
        "h1": "How to Convert Scanned Telugu, Hindi & Sanskrit PDFs to Clean Unicode Text",
        "breadcrumb": "Scanned Indic PDF to Text Guide",
        "cta_href": "/image-to-text",
        "cta_label": "Try Indic Image & PDF OCR (Starts at ₹4) →",
        "sections": [
            (
                "Why Traditional OCR Breaks Telugu, Hindi, Tamil & Sanskrit Fonts",
                "<p>Most legacy OCR tools (like older Tesseract builds or Acrobat's default OCR) were trained primarily on Latin alphabets. When you feed them a scanned Telugu novel, a Devanagari Sanskrit Purana, or a Hindi government gazette, they frequently scramble vowel signs (<em>guninthalu</em> / <em>matras</em>), drop subscript consonants (<em>vattulu</em> / <em>ottakshara</em>), or confuse similar glyphs like <code>भ/म</code> or <code>ప/వ</code>.</p>"
                "<p>Even worse, older Indian DTP PDFs often used non-Unicode legacy fonts (such as Anu, Kruti Dev, Shree-Lipi, or Bamini). Copy-pasting text from those PDFs yields unreadable gibberish like <code>xÉÉ®úiÉ</code> instead of <code>भारत</code>.</p>",
            ),
            (
                "How Vision-AI OCR Fixes Legacy Fonts & Scanned Books",
                "<p>Instead of reading broken internal font tables, <strong>Vision-AI OCR</strong> renders each PDF page as an image and reads the actual visual characters — just like a human scholar. Because it understands grammar and context in Telugu (తెలుగు), Hindi (हिन्दी), Sanskrit (संस्कृतम्), Tamil (தமிழ்), Kannada (ಕನ್ನಡ), and Malayalam (മലയാളം), it reconstructs pure UTF-8 Unicode text with near-human accuracy.</p>"
                "<p>On UltraSizePDF, you can choose <strong>Same Language OCR Only</strong> in the <a href=\"/\">PDF Translator</a> (for full 100–1,000+ page books) or upload 1 to 50 book-page photos in <a href=\"/image-to-text\">Image to Text (OCR)</a> starting at just ₹4 for up to 10 images.</p>",
            ),
            (
                "Best Practices for Crisp Indic OCR Results",
                "<ul>"
                "<li><strong>Lighting &amp; Flat Pages:</strong> When photographing a book with your phone, shoot in bright indirect light and keep pages as flat as possible.</li>"
                "<li><strong>Choose Balanced or Pro / Scholar for Classical Sanskrit:</strong> Complex sandhi compounds and archaic Telugu/Devanagari print benefit noticeably from the Balanced or Pro / Scholar tiers.</li>"
                "<li><strong>Export to Word (.docx) for Proofreading:</strong> Download the editable Word document so you can search, copy, format, or publish straight to Kindle/print.</li>"
                "<li><strong>Turn Extracted Text into Study Videos:</strong> Click <em>Send to Video Maker</em> after OCR to turn chapters into free 9:16 Reels or 16:9 study videos on <a href=\"/pdf-to-video\">PDF to Video</a>.</li>"
                "</ul>",
            ),
        ],
        "faqs": [
            ("Can UltraSizePDF fix garbled Kruti Dev, Anu, or Shree-Lipi PDFs?", "Yes! Because Vision-AI reads each page visually instead of copying broken legacy font codes, it converts Kruti Dev, Anu, and Shree-Lipi PDFs directly into clean UTF-8 Unicode."),
            ("How do I extract text without translating it?", "In the PDF Translator, set Output Mode to 'Same Language OCR Only (Extract text as-is)', or in Image to Text select 'Extract Text Only'."),
            ("How much does Telugu/Hindi/Sanskrit OCR cost?", "Image to Text starts at ₹4 for up to 10 images (₹0.40/image after). Full PDF OCR starts at ₹37 for up to 100 pages (₹0.37/page after)."),
            ("Can I extract 30 book page photos into a single Word file?", "Yes — use Batch Image to Text under AI Converters to combine 20–50 photos into one clean Word (.docx) or .txt file."),
            ("Does it support handwritten Telugu or Hindi notes?", "Yes. For neat handwritten notes, choose Balanced or Pro / Scholar tier for best accuracy."),
        ],
        "related": [
            ("/image-to-text", "Image to Text (OCR)"),
            ("/pdf-to-telugu", "PDF to Telugu"),
            ("/sanskrit-pdf-to-telugu", "Sanskrit PDF to Telugu"),
            ("/pdf-to-hindi", "PDF to Hindi"),
            ("/pdf-to-tamil", "PDF to Tamil"),
        ],
    },
    "convert-indian-bank-statement-pdf-to-excel": {
        "path": "/guides/convert-indian-bank-statement-pdf-to-excel",
        "title": "Convert Indian Bank Statement PDF to Excel (Tally Ready)",
        "description": "Learn how to convert SBI, HDFC, ICICI, Axis, Kotak & Canara bank statement PDFs (including scanned & password-protected PDFs) into Tally/CA Excel.",
        "h1": "How to Convert Indian Bank Statement PDFs to Tally & CA-Ready Excel (.xlsx / .csv)",
        "breadcrumb": "Indian Bank Statement to Excel Guide",
        "cta_href": "/bank-statement-to-excel",
        "cta_label": "Convert Bank Statement to Excel →",
        "sections": [
            (
                "Why Accountants Struggle With Bank Statement PDFs",
                "<p>Every tax season and monthly GST/TDS audit, Chartered Accountants, bookkeepers, and business owners receive dozens of bank statements as PDFs from <strong>SBI, HDFC, ICICI, Axis, Kotak, Canara, PNB, and Union Bank</strong>. Copy-pasting from a PDF into Excel breaks every row because UPI/NEFT/IMPS narrations wrap across 2–4 lines, page headers repeat every 30 rows, and Debit/Credit columns merge into a single text column.</p>",
            ),
            (
                "How to Unlock Password-Protected Indian Bank PDFs Safely",
                "<p>Most Indian banks encrypt emailed PDF statements using a combination of your Customer ID, Date of Birth (DDMMYYYY), PAN, or mobile number. To unlock your statement locally on your own computer without sharing your password with any website:</p>"
                "<ol>"
                "<li>Open the password-protected PDF in <strong>Google Chrome, Microsoft Edge, or Mac Preview</strong> and enter your password.</li>"
                "<li>Press <strong>Ctrl+P</strong> (Windows) or <strong>Cmd+P</strong> (Mac) and select <strong>Save as PDF</strong>.</li>"
                "<li>Save the unlocked copy — then upload it to <a href=\"/bank-statement-to-excel\">UltraSizePDF Bank Statement to Excel</a>.</li>"
                "</ol>",
            ),
            (
                "Supported Indian Banks & Tally Prime Import Workflow",
                "<p>Our Vision-AI table extractor merges multi-line UPI/NEFT narrations onto a single row and outputs clean columns: <code>Date | Value Date | Narration | Ref/Cheque No. | Debit | Credit | Balance</code>. Choose <strong>.xlsx</strong> for Excel reconciliation or <strong>.csv</strong> for Tally Prime / Zoho Books import.</p>"
                "<p>Jump directly to your bank's pre-configured converter: <a href=\"/sbi-bank-statement-to-excel\">SBI</a>, <a href=\"/hdfc-bank-statement-to-excel\">HDFC</a>, <a href=\"/icici-bank-statement-to-excel\">ICICI</a>, <a href=\"/axis-bank-statement-to-excel\">Axis</a>, <a href=\"/kotak-bank-statement-to-excel\">Kotak</a>, or <a href=\"/canara-bank-statement-to-excel\">Canara Bank</a>.</p>",
            ),
        ],
        "faqs": [
            ("Can UltraSizePDF convert scanned bank passbooks to Excel?", "Yes. Vision-AI OCR reads scanned passbooks and photographed statements, not just digital netbanking PDFs."),
            ("Does it merge multi-line UPI/NEFT narrations into single Excel rows?", "Yes. Multi-line transaction descriptions are stitched cleanly so every transaction stays on one row with aligned Debit, Credit, and Balance columns."),
            ("Is the output compatible with Tally Prime and Zoho Books?", "Yes. Export as .xlsx or .csv with clean column headers ready for Tally Prime, Zoho Books, QuickBooks, and CA audit sheets."),
            ("How much does bank statement to Excel conversion cost?", "Standard tier starts at ₹37 for up to 100 statement pages (₹0.37/page after) — pay per file with no monthly subscription."),
            ("Are my bank statements deleted after conversion?", "Yes. Files are transferred over HTTPS, never used for AI training, and auto-deleted after processing."),
        ],
        "related": [
            ("/bank-statement-to-excel", "Bank Statement to Excel"),
            ("/sbi-bank-statement-to-excel", "SBI Statement to Excel"),
            ("/hdfc-bank-statement-to-excel", "HDFC Statement to Excel"),
            ("/icici-bank-statement-to-excel", "ICICI Statement to Excel"),
            ("/pdf-to-excel", "PDF to Excel Converter"),
        ],
    },
    "ssc-upsc-photo-signature-size-kb-chart": {
        "path": "/guides/ssc-upsc-photo-signature-size-kb-chart",
        "title": "SSC, UPSC, IBPS & NEET Photo/Signature Exact KB Chart",
        "description": "Updated 2026 Indian govt exam & portal photo, signature & PDF size chart (20KB, 50KB, 100KB, 200KB, 300KB) for SSC, UPSC, IBPS, NEET, PAN & Aadhaar.",
        "h1": "SSC, UPSC, IBPS, NEET, PAN & Aadhaar Photo / Signature Exact KB Size Chart",
        "breadcrumb": "Exam Photo & PDF KB Size Chart",
        "cta_href": "/compress-image-to-50kb",
        "cta_label": "Compress Photo to Exact KB Free →",
        "sections": [
            (
                "Complete 2026 Indian Exam & Government Portal KB Size Chart",
                "<p>Uploading a photo that is even 2 KB over the limit causes Indian exam portals to reject your application form. Bookmark this quick-reference table and use our 100% free exact-KB compressor to hit the target in seconds:</p>"
                "<div class=\"table-scroll\"><table class=\"seo-table\"><thead><tr><th>Exam / Portal</th><th>Photo Size</th><th>Signature Size</th><th>PDF / ID Limit</th></tr></thead><tbody>"
                "<tr><td><strong>SSC (CGL / CHSL / MTS / GD)</strong></td><td>20 KB – 50 KB (JPG)</td><td>10 KB – 20 KB (JPG)</td><td>N/A</td></tr>"
                "<tr><td><strong>UPSC (CSE / NDA / CDS)</strong></td><td>20 KB – 300 KB (JPG)</td><td>20 KB – 300 KB (JPG)</td><td>20 KB – 300 KB (PDF)</td></tr>"
                "<tr><td><strong>IBPS / SBI PO &amp; Clerk</strong></td><td>20 KB – 50 KB (JPG)</td><td>10 KB – 20 KB (JPG)</td><td>20 – 50 KB (Thumb/Decl.)</td></tr>"
                "<tr><td><strong>NTA NEET / JEE Main</strong></td><td>10 KB – 200 KB (JPG)</td><td>4 KB – 30 KB (JPG)</td><td>50 KB – 300 KB (PDF)</td></tr>"
                "<tr><td><strong>NSDL / UTIITSL PAN Card</strong></td><td>Under 50 KB (JPG, 200 DPI)</td><td>Under 50 KB (JPG)</td><td>Under 300 KB (PDF)</td></tr>"
                "<tr><td><strong>UIDAI Aadhaar / Passport</strong></td><td>Under 50 KB – 100 KB</td><td>Under 20 KB</td><td>Under 2 MB (200 KB ideal)</td></tr>"
                "</tbody></table></div>",
            ),
            (
                "How to Compress Without Making Your Signature or Face Blurry",
                "<p>If you take a 4 MB photo on your smartphone and blindly shrink it, text and signatures can blur. Follow these three quick tips:</p>"
                "<ol>"
                "<li><strong>Crop Tightly First:</strong> Crop out extra white paper around your signature and extra background around your passport photo before compressing.</li>"
                "<li><strong>Use Exact-KB Binary Compression:</strong> Upload to our free <a href=\"/compress-image-to-20kb\">20KB Signature Compressor</a>, <a href=\"/compress-image-to-50kb\">50KB Passport Photo Compressor</a>, <a href=\"/compress-image-to-100kb\">100KB Compressor</a>, or <a href=\"/compress-image-to-200kb\">200KB Compressor</a>.</li>"
                "<li><strong>For Supporting PDFs:</strong> Use <a href=\"/compress-pdf-to-200kb\">Compress PDF to 200KB</a> or <a href=\"/image-to-pdf\">Image to PDF</a> after compressing your document scans.</li>"
                "</ol>",
            ),
        ],
        "faqs": [
            ("How do I compress a signature strictly under 20 KB for SSC or IBPS?", "Open our free Compress Image to 20KB tool, upload your cropped signature photo, and click Compress & Download Image — guaranteed strictly under 20 KB."),
            ("What is the exact passport photo KB limit for SSC CGL and IBPS PO?", "Both SSC and IBPS require passport photos between 20 KB and 50 KB in JPEG format. Use our 50KB preset to stay safely inside the limit."),
            ("How do I reduce a scanned mark sheet PDF under 200 KB for UPSC or NEET?", "Upload your PDF to our free Compress PDF to 200KB tool, or compress each page photo to 80–100 KB and combine with Image to PDF."),
            ("Is UltraSizePDF's image and PDF compressor free?", "Yes — 100% free, unlimited, no signup, and zero watermarks."),
            ("Are my passport photos and Aadhaar PDFs stored on your server?", "No. Everything is encrypted over HTTPS and deleted immediately after download."),
        ],
        "related": [
            ("/compress-image-to-20kb", "Compress Image to 20KB"),
            ("/compress-image-to-50kb", "Compress Image to 50KB"),
            ("/compress-image-to-100kb", "Compress Image to 100KB"),
            ("/compress-image-to-200kb", "Compress Image to 200KB"),
            ("/compress-pdf-to-200kb", "Compress PDF to 200KB"),
        ],
    },
    "bilingual-verse-preserving-pdf-translation": {
        "path": "/guides/bilingual-verse-preserving-pdf-translation",
        "title": "Bilingual & Verse-Preserving PDF Translation Guide",
        "description": "How to preserve original Sanskrit, Hindi, or poetry verses alongside accurate translations in a clean Unicode PDF & Word document for books & scholars.",
        "h1": "Bilingual & Verse-Preserving PDF Translation for Classical Books, Shlokas & Study",
        "breadcrumb": "Bilingual & Verse-Preserving Guide",
        "cta_href": "/bilingual-pdf-translator",
        "cta_label": "Open Bilingual PDF Translator →",
        "sections": [
            (
                "Why Classical Literature, Shlokas & Legal PDFs Need Bilingual Modes",
                "<p>When translating a Sanskrit Stotra, Bhagavad Gita commentary, Urdu ghazal collection, or bilingual legal contract, replacing the original text completely loses half the value. Readers and scholars need the <strong>original verse preserved verbatim</strong> (often transliterated into their comfortable script, such as Sanskrit shlokas in Telugu script) immediately followed by a clear, accurate translation.</p>",
            ),
            (
                "Choosing Between Our 4 Output Modes on UltraSizePDF",
                "<div class=\"table-scroll\"><table class=\"seo-table\"><thead><tr><th>Output Mode</th><th>What It Produces</th><th>Best Used For</th></tr></thead><tbody>"
                "<tr><td><strong>Full Translation</strong></td><td>Clean translated prose in target language</td><td>Novels, textbooks, business reports</td></tr>"
                "<tr><td><strong>Preserve Verses + Translation</strong></td><td>Original shlokas/verses in target script + meaning</td><td><a href=\"/sanskrit-pdf-to-telugu\">Sanskrit → Telugu</a>, <a href=\"/sanskrit-pdf-to-hindi\">Sanskrit → Hindi</a>, <a href=\"/sanskrit-pdf-to-english\">Sanskrit → English</a></td></tr>"
                "<tr><td><strong>Bilingual</strong></td><td>Original paragraph paired with translation</td><td>Language learners, legal contracts, academic papers</td></tr>"
                "<tr><td><strong>Same Language OCR Only</strong></td><td>Exact searchable Unicode text without translation</td><td>Digitizing old scanned books into Word (.docx)</td></tr>"
                "</tbody></table></div>",
            ),
            (
                "Tips for Scholarly-Grade Verse Preservation",
                "<ul>"
                "<li><strong>Use Pro / Scholar or Balanced Tier:</strong> Verse meters, diacritics (visarga <code>ः</code>, anusvara <code>ं</code>, avagraha <code>ऽ</code>), and multi-line commentaries stay far more accurate on higher tiers.</li>"
                "<li><strong>Add Custom Instructions:</strong> Expand <em>Optional: Page range &amp; custom instructions</em> and specify preferences like <em>\"Keep verse numbers in bold and provide word-by-word padaccheda meaning\"</em>.</li>"
                "<li><strong>Export Both PDF &amp; Word (.docx):</strong> Print or share the formatted Unicode PDF immediately, or open the .docx file in Word for final editorial layout.</li>"
                "</ul>",
            ),
        ],
        "faqs": [
            ("How do I keep Sanskrit shlokas in Telugu script with Telugu meaning?", "Visit our Sanskrit PDF to Telugu page — Output Mode is pre-selected to 'Preserve verses in target script + translation'."),
            ("Can I create a bilingual English + Hindi or English + Spanish PDF?", "Yes! Open the Bilingual PDF Translator page and pick any of 100+ target languages."),
            ("Does it preserve chapter headings and verse numbering?", "Yes. UltraSizePDF maintains markdown headings, verse breaks, and numbering across 100 to 1,000+ page books."),
            ("Which quality tier is recommended for Sanskrit or classical poetry?", "We recommend Pro / Scholar or Balanced (both start at ₹37 minimum) for classical verses and dense commentaries."),
            ("Can I customize the translation tone?", "Yes — enter any style guidance inside 'Custom Instructions (optional)' before converting."),
        ],
        "related": [
            ("/bilingual-pdf-translator", "Bilingual PDF Translator"),
            ("/sanskrit-pdf-to-telugu", "Sanskrit PDF to Telugu"),
            ("/sanskrit-pdf-to-english", "Sanskrit PDF to English"),
            ("/sanskrit-pdf-to-hindi", "Sanskrit PDF to Hindi"),
            ("/hindi-pdf-to-telugu", "Hindi PDF to Telugu"),
        ],
    },
}


def _render_guide(g: dict) -> HTMLResponse:
    esc = html.escape
    canonical = f"{SITE_URL}{g['path']}"
    og_image = f"{SITE_URL}/static/og-default.png"
    t_esc = esc(g["title"])
    d_esc = esc(g["description"])

    graph = [
        {
            "@type": "Article",
            "headline": g["h1"],
            "description": g["description"],
            "image": og_image,
            "datePublished": LASTMOD,
            "dateModified": LASTMOD,
            "author": {"@type": "Person", "name": "Uday Kumar Chakradharamahanty"},
            "publisher": {
                "@type": "Organization",
                "name": "UltraSizePDF (OneSideLabs)",
                "logo": {"@type": "ImageObject", "url": f"{SITE_URL}/static/apple-touch-icon.png"},
            },
            "mainEntityOfPage": canonical,
        },
        {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE_URL}/"},
                {"@type": "ListItem", "position": 2, "name": "Guides", "item": f"{SITE_URL}/guides/translate-500-page-scanned-pdf-book"},
                {"@type": "ListItem", "position": 3, "name": g["breadcrumb"], "item": canonical},
            ],
        },
        {
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in g["faqs"]
            ],
        },
    ]
    json_ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)

    sections_html = "".join(
        f"<section class=\"guide-sec\"><h2>{esc(h2)}</h2>{body_html}</section>"
        for h2, body_html in g["sections"]
    )
    faqs_html = "".join(
        f"<details class=\"faq-item\"><summary>{esc(q)}</summary><p>{esc(a)}</p></details>"
        for q, a in g["faqs"]
    )
    rel_html = "".join(
        f"<a class=\"related-pill\" href=\"{esc(href)}\">{esc(lbl)}</a>"
        for href, lbl in g["related"]
    )

    page_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{t_esc}</title>
  <meta name="description" content="{d_esc}" />
  <link rel="canonical" href="{canonical}" />
  <meta name="robots" content="index, follow" />
  <link rel="icon" href="/static/favicon.svg" type="image/svg+xml" />
  <link rel="icon" href="/static/favicon-48x48.png" sizes="48x48" type="image/png" />
  <link rel="icon" href="/static/favicon-32x32.png" sizes="32x32" type="image/png" />
  <link rel="apple-touch-icon" href="/static/apple-touch-icon.png" />
  <meta property="og:site_name" content="UltraSizePDF" />
  <meta property="og:title" content="{t_esc}" />
  <meta property="og:description" content="{d_esc}" />
  <meta property="og:type" content="article" />
  <meta property="og:url" content="{canonical}" />
  <meta property="og:image" content="{og_image}" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{t_esc}" />
  <meta name="twitter:description" content="{d_esc}" />
  <meta name="twitter:image" content="{og_image}" />
  <script type="application/ld+json">{json_ld}</script>
  <style>
    :root {{ --bg:#f8fafc; --card:#ffffff; --border:#e2e8f0; --text:#0f172a; --muted:#64748b; --accent:#4f46e5; }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Inter,sans-serif; background:var(--bg); color:var(--text); line-height:1.7; }}
    a {{ color:var(--accent); text-decoration:none; }}
    a:hover {{ text-decoration:underline; }}
    .navbar {{ background:var(--card); border-bottom:1px solid var(--border); padding:10px 20px; position:sticky; top:0; z-index:30; }}
    .nav-inner {{ max-width:980px; margin:0 auto; display:flex; justify-content:space-between; align-items:center; gap:12px; }}
    .brand {{ font-weight:800; font-size:1.12rem; color:var(--text); display:flex; align-items:center; gap:7px; text-decoration:none; }}
    .brand-dot {{ width:9px; height:9px; border-radius:50%; background:var(--accent); display:inline-block; }}
    .nav-links {{ display:flex; gap:14px; font-size:0.86rem; font-weight:600; overflow-x:auto; white-space:nowrap; }}
    .nav-links a {{ color:#475569; }}
    .wrap {{ max-width:820px; margin:0 auto; padding:32px 20px 64px; }}
    .crumb {{ font-size:0.82rem; color:var(--muted); margin-bottom:10px; }}
    article.card {{ background:var(--card); border:1px solid var(--border); border-radius:16px; padding:30px; box-shadow:0 4px 20px rgba(15,23,42,0.04); }}
    h1 {{ margin:0 0 12px; font-size:1.85rem; line-height:1.25; letter-spacing:-0.02em; }}
    .meta-line {{ font-size:0.84rem; color:var(--muted); margin-bottom:20px; }}
    .cta-box {{ background:#eef2ff; border:1px solid #c7d2fe; border-radius:12px; padding:16px 20px; margin:20px 0 26px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px; }}
    .cta-btn {{ display:inline-block; background:var(--accent); color:#fff; padding:10px 18px; border-radius:9px; font-weight:700; font-size:0.9rem; }}
    .cta-btn:hover {{ background:#4338ca; text-decoration:none; }}
    .guide-sec {{ margin-top:24px; }}
    .guide-sec h2 {{ font-size:1.22rem; margin:0 0 10px; color:var(--text); }}
    .guide-sec p, .guide-sec li {{ color:#334155; font-size:0.95rem; }}
    .table-scroll {{ overflow-x:auto; margin:14px 0; }}
    .seo-table {{ width:100%; border-collapse:collapse; font-size:0.86rem; }}
    .seo-table th, .seo-table td {{ text-align:left; padding:9px 12px; border-bottom:1px solid var(--border); }}
    .seo-table th {{ background:#f8fafc; font-weight:700; color:#334155; }}
    .faq-list {{ display:flex; flex-direction:column; gap:10px; margin-top:12px; }}
    .faq-item {{ border:1px solid var(--border); border-radius:10px; padding:12px 14px; background:#f8fafc; }}
    .faq-item summary {{ font-weight:700; font-size:0.92rem; cursor:pointer; color:var(--text); }}
    .faq-item p {{ margin:8px 0 0; font-size:0.88rem; color:#475569; }}
    .related-grid {{ display:flex; flex-wrap:wrap; gap:8px; margin-top:12px; }}
    .related-pill {{ display:inline-block; padding:7px 12px; border-radius:999px; background:#f1f5f9; border:1px solid var(--border); color:#334155; font-size:0.82rem; font-weight:600; }}
    .related-pill:hover {{ background:#eef2ff; color:var(--accent); text-decoration:none; }}
    footer {{ margin-top:36px; padding-top:20px; border-top:1px solid var(--border); text-align:center; font-size:0.82rem; color:var(--muted); }}
    footer a {{ margin:0 8px; color:#475569; }}
  </style>
</head>
<body>
  <nav class="navbar" aria-label="Primary">
    <div class="nav-inner">
      <a class="brand" href="/"><span class="brand-dot"></span> UltraSizePDF</a>
      <div class="nav-links">
        <a href="/">PDF Translator</a>
        <a href="/image-to-text">Image to Text</a>
        <a href="/bank-statement-to-excel">Bank to Excel</a>
        <a href="/compress-image-to-50kb">Free Tools</a>
        <a href="/pdf-to-video">PDF to Video</a>
      </div>
    </div>
  </nav>
  <main class="wrap">
    <div class="crumb"><a href="/">Home</a> › Guides › {esc(g['breadcrumb'])}</div>
    <article class="card">
      <h1>{esc(g['h1'])}</h1>
      <div class="meta-line">Updated {LASTMOD} · By UltraSizePDF Team (OneSideLabs)</div>
      <div class="cta-box">
        <div><strong>Ready to try it right now?</strong><div style="font-size:0.84rem;color:#475569;">No signup required · HTTPS encrypted · Auto-deleted</div></div>
        <a class="cta-btn" href="{esc(g['cta_href'])}">{esc(g['cta_label'])}</a>
      </div>
      {sections_html}
      <section class="guide-sec">
        <h2>Frequently Asked Questions</h2>
        <div class="faq-list">{faqs_html}</div>
      </section>
      <section class="guide-sec">
        <h2>Related UltraSizePDF Tools</h2>
        <div class="related-grid">{rel_html}</div>
      </section>
    </article>
    <footer>
      <a href="/">Home</a>
      <a href="/about">About Us</a>
      <a href="/contact">Contact Us</a>
      <a href="/privacy">Privacy Policy</a>
      <a href="/terms">Terms &amp; Refund Policy</a>
      <a href="/sitemap.xml">Sitemap</a>
      <div style="margin-top:10px;">© 2026 UltraSizePDF (ultrasizepdf.com) · Owned &amp; operated by <strong>Uday Kumar Chakradharamahanty</strong> (<strong>OneSideLabs</strong> · UDYAM-TS-20-0219018)</div>
    </footer>
  </main>
</body>
</html>"""
    return HTMLResponse(page_html)


@router.get("/guides/{slug}", response_class=HTMLResponse)
def guide_page(slug: str):
    g = GUIDES.get(slug)
    if not g:
        raise HTTPException(status_code=404, detail="Guide not found")
    return _render_guide(g)
