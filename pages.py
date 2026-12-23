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
      <div style="margin-top:10px;">© 2026 UltraSizePDF (ultrasizepdf.com) · Owned &amp; operated by <strong>Uday Kumar Chakradharamahanty</strong> (<strong>OneSideLabs</strong> · UDYAM-TS-20-0219018)</div>
    </footer>
  </div>
</body>
</html>
"""


@router.get("/about", response_class=HTMLResponse)
def about_page():
    body = """
    <p><strong>UltraSizePDF</strong> (ultrasizepdf.com) is an AI-powered document conversion platform owned and developed by <strong>Uday Kumar Chakradharamahanty</strong> under <strong>OneSideLabs</strong> (MSME Udyam Reg: <code>UDYAM-TS-20-0219018</code>), built specifically for <strong>large scanned PDF books</strong> (100 to 1,000+ pages) and <strong>Image-to-Text (OCR)</strong> across English, all 22 official Indian languages, and 100+ world languages.</p>
    <h2>What We Solve</h2>
    <ul>
      <li><strong>Full-Book PDF Translation:</strong> Automatically splits large scanned PDFs, performs Vision-AI OCR &amp; translation, and exports a clean, properly formatted Unicode PDF.</li>
      <li><strong>All 22 Indian Languages + English:</strong> Supports Telugu, Hindi, Tamil, Kannada, Malayalam, Bengali, Marathi, Gujarati, Punjabi, Odia, Urdu, Sanskrit, and more.</li>
      <li><strong>Same-Language OCR &amp; Image-to-Text:</strong> Convert scanned books or book-page photos into selectable text without translation.</li>
      <li><strong>Transparent Pricing:</strong> ₹37 minimum (covers up to 100 pages) and ₹0.37 per page after 100 pages. No monthly subscription required.</li>
    </ul>
    """
    return HTMLResponse(PAGE_TEMPLATE.format(title="About Us", body=body))


@router.get("/contact", response_class=HTMLResponse)
def contact_page():
    body = """
    <p>Need help with a PDF translation, payment, or custom bulk order? Reach out to us:</p>
    <ul>
      <li><strong>Owner / Proprietor:</strong> Uday Kumar Chakradharamahanty</li>
      <li><strong>Legal Entity:</strong> OneSideLabs (Udyam Reg: UDYAM-TS-20-0219018)</li>
      <li><strong>Website:</strong> https://ultrasizepdf.com</li>
      <li><strong>Phone / Support Mobile:</strong> +91 7799111599</li>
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
    <p>When you upload a PDF or image, it is processed solely to perform OCR and/or translation as requested by you. We do not permanently store your documents—temporary processing files are purged automatically after your conversion is complete.</p>
    <h2>2. Payments</h2>
    <p>Payments are processed securely through PhonePe Payment Gateway (UPI, Cards, and NetBanking). We do not store your card, UPI PIN, or banking credentials on our servers.</p>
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
    <p>By accessing or using <strong>UltraSizePDF</strong> (<strong>ultrasizepdf.com</strong>), owned and operated by <strong>Uday Kumar Chakradharamahanty</strong> (<strong>OneSideLabs</strong>, UDYAM-TS-20-0219018), uploading any file, or making a payment, you legally agree to be bound by these Terms and Conditions.</p>

    <h2>1. Service Description &amp; Automated AI Disclaimer</h2>
    <p>UltraSizePDF provides automated AI-based OCR, document translation, and PDF utilities. All outputs are generated automatically by artificial intelligence models and are provided strictly on an <strong>"AS IS" and "AS AVAILABLE"</strong> basis.</p>
    <ul>
      <li>We do <strong>not</strong> guarantee 100% accuracy in OCR, formatting, or translation—especially on damaged, faded, handwritten, or low-resolution scans.</li>
      <li>Outputs are <strong>not</strong> certified translations and must <strong>not</strong> be relied upon as legal, medical, financial, tax, or official government advice or certified records without independent human verification.</li>
    </ul>

    <h2>2. Pricing &amp; Taxes</h2>
    <p>PDF conversion is priced by Quality Tier (minimum covers up to 100 pages; per-page rate applies beyond 100 pages):</p>
    <ul>
      <li><strong>Standard:</strong> ₹37 minimum (up to 100 pages) · ₹0.37/page after 100 pages</li>
      <li><strong>Balanced:</strong> ₹115 minimum (up to 100 pages) · ₹1.15/page after 100 pages</li>
      <li><strong>Pro / Scholar:</strong> ₹220 minimum (up to 100 pages) · ₹2.20/page after 100 pages</li>
      <li><strong>Ultra Precision:</strong> ₹290 minimum (up to 100 pages) · ₹2.90/page after 100 pages</li>
      <li><strong>Image to Text (OCR):</strong> ₹5 minimum (up to 10 images) · ₹0.50/image after 10 images (Standard tier; ₹12 / ₹22 / ₹29 min for higher tiers)</li>
    </ul>
    <p>Exact prices are shown clearly before payment. All prices are final and inclusive of all applicable taxes.</p>

    <h2>3. Strict Non-Refundable Policy</h2>
    <ul>
      <li><strong>Non-Refundable After Payment:</strong> Because PDF conversion starts immediately upon successful payment and third-party AI compute costs are incurred right away, <strong>all payments are strictly non-refundable</strong> once processing begins, including for user mistakes (such as selecting the wrong file, wrong language, wrong tier, or uploading unreadable/encrypted PDFs).</li>
      <li><strong>Technical Failure Remedy:</strong> If a verified technical fault solely on our servers prevents any output PDF from being generated at all, our sole obligation is to either re-process your file at no extra cost or refund the exact amount paid for that failed order within 5–7 business days.</li>
    </ul>

    <h2>4. Technical Glitches, Downtime &amp; Force Majeure</h2>
    <p>We rely on third-party cloud infrastructure, AI APIs, and payment gateways. UltraSizePDF shall not be liable for temporary downtime, processing delays, network interruptions, browser crashes, corrupted uploads, or third-party API outages beyond our reasonable control.</p>

    <h2>5. Acceptable Use, Copyright &amp; Indemnification</h2>
    <ul>
      <li>You represent and warrant that you own the copyright or have full legal authorization to upload, OCR, and translate every document you submit.</li>
      <li>You strictly agree <strong>not</strong> to upload illegal, pirated, defamatory, obscene, malicious, or unauthorized confidential third-party documents, or attempt to abuse, scrape, or disrupt the platform.</li>
      <li><strong>Indemnification:</strong> You agree to fully indemnify, defend, and hold harmless UltraSizePDF and its operators from any claims, legal notices, penalties, damages, or legal fees arising out of your uploaded files, copyright violations, or misuse of the service.</li>
    </ul>

    <h2>6. Limitation of Liability</h2>
    <p>To the maximum extent permitted by applicable law, UltraSizePDF and its operators shall <strong>never</strong> be liable for any indirect, incidental, special, consequential, or punitive damages (including loss of profits, data, business, or reputation). In all cases, our total aggregate liability for any claim shall be strictly limited to the <strong>exact fee paid by you for the specific order</strong> giving rise to the claim.</p>

    <h2>7. Dispute Resolution &amp; Governing Law</h2>
    <p>Before initiating any formal legal claim, you agree to contact <strong>support@ultrasizepdf.com</strong> with your payment reference ID and allow at least 15 business days for good-faith resolution. These Terms are governed by the laws of India, and any unresolved disputes shall be subject to the exclusive jurisdiction of the competent courts in India.</p>
    """
    return HTMLResponse(PAGE_TEMPLATE.format(title="Terms, Conditions & Refund Policy", body=body))
