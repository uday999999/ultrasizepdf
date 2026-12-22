from fastapi import APIRouter
from fastapi.responses import HTMLResponse

router = APIRouter()

PAGE_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{title} — UltraSizePDF</title>
  <style>
    :root {{
      --bg: #0f1117;
      --card: #181b23;
      --border: #2a2f3d;
      --text: #e8eaf0;
      --muted: #9aa3b2;
      --accent: #7c5cff;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.7;
    }}
    .wrap {{
      max-width: 820px;
      margin: 0 auto;
      padding: 36px 20px 64px;
    }}
    a {{ color: #a78bfa; text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    .nav {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 28px;
      padding-bottom: 14px;
      border-bottom: 1px solid var(--border);
    }}
    .brand {{ font-weight: 700; font-size: 1.2rem; color: var(--text); }}
    .card {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 28px;
    }}
    h1 {{ margin-top: 0; font-size: 1.65rem; }}
    h2 {{ font-size: 1.15rem; margin-top: 24px; color: #c4b5fd; }}
    p, li {{ color: #d4d8e2; }}
    footer {{
      margin-top: 32px;
      text-align: center;
      font-size: 0.85rem;
      color: var(--muted);
    }}
    footer a {{ margin: 0 10px; }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="nav">
      <a class="brand" href="/">UltraSizePDF</a>
      <a href="/">← Back to Translator</a>
    </div>
    <div class="card">
      <h1>{title}</h1>
      {body}
    </div>
    <footer>
      <a href="/about">About Us</a>
      <a href="/contact">Contact Us</a>
      <a href="/privacy">Privacy Policy</a>
      <a href="/terms">Terms &amp; Refund Policy</a>
      <div style="margin-top:10px;">© 2026 UltraSizePDF (ultrasizepdf.com)</div>
    </footer>
  </div>
</body>
</html>
"""


@router.get("/about", response_class=HTMLResponse)
def about_page():
    body = """
    <p><strong>UltraSizePDF</strong> (ultrasizepdf.com) is an AI-powered document conversion platform built specifically for <strong>large scanned PDF books</strong> (100 to 1,000+ pages) and <strong>Image-to-Text (OCR)</strong> across all 22 official Indian languages and English.</p>
    <h2>What We Solve</h2>
    <ul>
      <li><strong>Full-Book PDF Translation:</strong> Automatically splits large scanned PDFs, performs Vision-AI OCR &amp; translation, and exports a clean, properly formatted Unicode PDF.</li>
      <li><strong>All 22 Indian Languages + English:</strong> Supports Telugu, Hindi, Tamil, Kannada, Malayalam, Bengali, Marathi, Gujarati, Punjabi, Odia, Urdu, Sanskrit, and more.</li>
      <li><strong>Same-Language OCR &amp; Image-to-Text:</strong> Convert scanned books or book-page photos into selectable text without translation.</li>
      <li><strong>Transparent Pricing:</strong> ₹30 minimum (covers up to 100 pages) and ₹0.30 per page after 100 pages. No monthly subscription required.</li>
    </ul>
    """
    return HTMLResponse(PAGE_TEMPLATE.format(title="About Us", body=body))


@router.get("/contact", response_class=HTMLResponse)
def contact_page():
    body = """
    <p>Need help with a PDF translation, payment, or custom bulk order? Reach out to us:</p>
    <ul>
      <li><strong>Website:</strong> https://ultrasizepdf.com</li>
      <li><strong>Support Email:</strong> support@ultrasizepdf.com</li>
      <li><strong>Response Time:</strong> Within 24–48 business hours (Monday to Saturday, 10:00 AM – 6:00 PM IST)</li>
      <li><strong>Location:</strong> India</li>
    </ul>
    """
    return HTMLResponse(PAGE_TEMPLATE.format(title="Contact Us", body=body))


@router.get("/privacy", response_class=HTMLResponse)
def privacy_page():
    body = """
    <p>Last updated: December 2026</p>
    <p>At <strong>UltraSizePDF</strong> (ultrasizepdf.com), we respect your privacy and handle your documents securely.</p>
    <h2>1. Files &amp; Data We Process</h2>
    <p>When you upload a PDF or image, it is processed solely to perform OCR and/or translation as requested by you. Uploaded files and generated outputs are automatically deleted from our servers within 24 hours.</p>
    <h2>2. Payments</h2>
    <p>Payments are processed securely through third-party payment gateways (such as Razorpay). We do not store your card, UPI PIN, or banking credentials on our servers.</p>
    <h2>3. No Selling of Data</h2>
    <p>We never sell, rent, or share your uploaded documents or personal information with third-party marketers.</p>
    <h2>4. Contact</h2>
    <p>For privacy questions or data deletion requests, email <strong>support@ultrasizepdf.com</strong>.</p>
    """
    return HTMLResponse(PAGE_TEMPLATE.format(title="Privacy Policy", body=body))


@router.get("/terms", response_class=HTMLResponse)
def terms_page():
    body = """
    <p>Last updated: December 2026</p>
    <h2>1. Service Description</h2>
    <p>UltraSizePDF provides automated OCR and translation for large PDF documents and images across Indian languages and English.</p>
    <h2>2. Pricing</h2>
    <p>PDF conversion is priced by AI model tier (minimum covers up to 100 pages; per-page rate applies beyond 100 pages):</p>
    <ul>
      <li><strong>Standard (gemini-3.5-flash-lite):</strong> ₹30 minimum (up to 100 pages) · ₹0.30/page after 100 pages</li>
      <li><strong>Balanced (gemini-4-hydrogen):</strong> ₹60 minimum (up to 100 pages) · ₹0.60/page after 100 pages</li>
      <li><strong>Pro / Scholar (gemini-4-neon):</strong> ₹100 minimum (up to 100 pages) · ₹1.00/page after 100 pages</li>
      <li><strong>Frontier (gemini-4-carbon):</strong> ₹150 minimum (up to 100 pages) · ₹1.50/page after 100 pages</li>
    </ul>
    <p>Exact prices are shown clearly before payment.</p>
    <h2>3. User Responsibility</h2>
    <p>You confirm that you have the legal right to upload and translate the documents you submit. You may not use the service for illegal or infringing content.</p>
    <h2>4. Refund &amp; Cancellation Policy</h2>
    <ul>
      <li><strong>Before Processing Starts:</strong> Orders cancelled before processing begins are eligible for a full refund.</li>
      <li><strong>Failed or Incomplete Jobs:</strong> If a technical error on our side prevents your PDF from being generated, we will either re-process your file at no extra cost or issue a full refund within 5–7 business days to your original payment method.</li>
      <li><strong>Completed Digital Downloads:</strong> Because AI compute costs are incurred immediately upon processing, completed translations are generally non-refundable once delivered.</li>
    </ul>
    <p>For refund requests, email <strong>support@ultrasizepdf.com</strong> with your payment reference ID.</p>
    """
    return HTMLResponse(PAGE_TEMPLATE.format(title="Terms, Conditions & Refund Policy", body=body))
