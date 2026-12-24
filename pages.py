from fastapi import APIRouter
from fastapi.responses import HTMLResponse

router = APIRouter()

PAGE_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{seo_title}</title>
  <meta name="description" content="{description}" />
  <link rel="canonical" href="https://ultrasizepdf.com{path}" />
  <meta name="robots" content="index, follow" />
  <link rel="icon" href="/static/favicon.svg" type="image/svg+xml" />
  <link rel="icon" href="/static/favicon-32x32.png" sizes="32x32" type="image/png" />
  <link rel="apple-touch-icon" href="/static/apple-touch-icon.png" />
  <meta property="og:site_name" content="UltraSizePDF" />
  <meta property="og:title" content="{seo_title}" />
  <meta property="og:description" content="{description}" />
  <meta property="og:type" content="website" />
  <meta property="og:url" content="https://ultrasizepdf.com{path}" />
  <meta property="og:image" content="https://ultrasizepdf.com/static/og-image.png" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{seo_title}" />
  <meta name="twitter:description" content="{description}" />
  <meta name="twitter:image" content="https://ultrasizepdf.com/static/og-image.png" />
  <style>
    :root {{
      --bg: #f8fafc;
      --card: #ffffff;
      --border: #e2e8f0;
      --text: #0f172a;
      --muted: #64748b;
      --accent: #4f46e5;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.7;
    }}
    a {{ color: var(--accent); text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    .navbar {{
      background: var(--card);
      border-bottom: 1px solid var(--border);
      padding: 10px 20px;
    }}
    .nav-inner {{
      max-width: 960px;
      margin: 0 auto;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
    }}
    .brand {{
      font-weight: 800;
      font-size: 1.12rem;
      color: var(--text);
      display: flex;
      align-items: center;
      gap: 7px;
      text-decoration: none;
    }}
    .brand-dot {{
      width: 9px;
      height: 9px;
      border-radius: 50%;
      background: var(--accent);
      display: inline-block;
    }}
    .wrap {{
      max-width: 820px;
      margin: 0 auto;
      padding: 32px 20px 64px;
    }}
    .card {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 28px;
      box-shadow: 0 4px 20px rgba(15, 23, 42, 0.04);
    }}
    h1 {{ margin-top: 0; font-size: 1.75rem; font-weight: 800; letter-spacing: -0.02em; }}
    h2 {{ font-size: 1.12rem; margin-top: 24px; color: var(--text); }}
    p, li {{ color: #334155; }}
    footer {{
      margin-top: 32px;
      padding-top: 20px;
      border-top: 1px solid var(--border);
      text-align: center;
      font-size: 0.84rem;
      color: var(--muted);
    }}
    footer a {{ margin: 0 10px; color: #475569; }}
  </style>
</head>
<body>
  <nav class="navbar" aria-label="Primary">
    <div class="nav-inner">
      <a class="brand" href="/"><span class="brand-dot"></span> UltraSizePDF</a>
      <a href="/">← Back to PDF Translator</a>
    </div>
  </nav>
  <main class="wrap">
    <div class="card">
      <h1>{title}</h1>
      {body}
    </div>
    <footer>
      <a href="/">PDF Translator</a>
      <a href="/about">About Us</a>
      <a href="/contact">Contact Us</a>
      <a href="/privacy">Privacy Policy</a>
      <a href="/terms">Terms &amp; Refund Policy</a>
      <div style="margin-top:10px;">© 2026 UltraSizePDF (ultrasizepdf.com) · Owned &amp; operated by <strong>Uday Kumar Chakradharamahanty</strong> (<strong>OneSideLabs</strong> · UDYAM-TS-20-0219018)</div>
    </footer>
  </main>
</body>
</html>
"""


@router.get("/about", response_class=HTMLResponse)
def about_page():
    body = """
    <p><strong>UltraSizePDF</strong> (ultrasizepdf.com) is an AI-powered document conversion platform owned and developed by <strong>Uday Kumar Chakradharamahanty</strong> under <strong>OneSideLabs</strong> (MSME Udyam Reg: <code>UDYAM-TS-20-0219018</code>), built specifically for <strong>large scanned PDF books</strong> (100 to 1,000+ pages), <strong>Image-to-Text (OCR)</strong>, <strong>Bank Statement to Excel</strong>, and free PDF utilities across 100+ languages.</p>
    <h2>What We Solve</h2>
    <ul>
      <li><strong>Full-Book PDF Translation:</strong> Automatically splits large scanned PDFs, performs Vision-AI OCR &amp; translation, and exports a clean, properly formatted Unicode PDF &amp; Word (.docx).</li>
      <li><strong>100+ Languages:</strong> Supports English, Hindi, Telugu, Tamil, Kannada, Malayalam, Bengali, Marathi, Gujarati, Punjabi, Odia, Urdu, Sanskrit, Chinese, Japanese, Korean, Spanish, French, German, Arabic, and more.</li>
      <li><strong>Same-Language OCR &amp; Bank Statement to Excel:</strong> Extract clean text from images or convert bank statements into Tally/CA-ready Excel (.xlsx) and CSV.</li>
      <li><strong>Transparent Pay-Per-File Pricing:</strong> ₹37 minimum (covers up to 100 pages on Standard) and ₹0.37 per page after 100 pages. No monthly subscription required.</li>
    </ul>
    """
    return HTMLResponse(
        PAGE_TEMPLATE.format(
            title="About Us",
            seo_title="About UltraSizePDF — Owned by OneSideLabs (UDYAM)",
            description="Learn about UltraSizePDF (ultrasizepdf.com), owned by Uday Kumar Chakradharamahanty (OneSideLabs, UDYAM-TS-20-0219018) — large PDF translation & free tools.",
            path="/about",
            body=body,
        )
    )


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
      <li><strong>Location:</strong> Hyderabad, Telangana, India</li>
    </ul>
    """
    return HTMLResponse(
        PAGE_TEMPLATE.format(
            title="Contact Us",
            seo_title="Contact UltraSizePDF — Support & Merchant Details",
            description="Contact UltraSizePDF support via email (support@ultrasizepdf.com) or phone (+91 7799111599). Operated by OneSideLabs, Hyderabad, India.",
            path="/contact",
            body=body,
        )
    )


@router.get("/privacy", response_class=HTMLResponse)
def privacy_page():
    body = """
    <p>Last updated: December 2026</p>
    <p>At <strong>UltraSizePDF</strong> (ultrasizepdf.com), we respect your privacy and handle your documents securely.</p>
    <h2>1. Files &amp; Data We Process</h2>
    <p>When you upload a PDF or image, it is processed over HTTPS solely to perform OCR, translation, or conversion as requested by you. We do not permanently store your documents or use them for AI training—temporary processing files are purged automatically after your conversion is complete.</p>
    <h2>2. Payments</h2>
    <p>Payments are processed securely through PhonePe Payment Gateway (UPI, Cards, and NetBanking). We do not store your card, UPI PIN, or banking credentials on our servers.</p>
    <h2>3. No Selling of Data</h2>
    <p>We never sell, rent, or share your uploaded documents or personal information with third-party marketers.</p>
    <h2>4. Contact</h2>
    <p>For privacy questions or data deletion requests, email <strong>support@ultrasizepdf.com</strong>.</p>
    """
    return HTMLResponse(
        PAGE_TEMPLATE.format(
            title="Privacy Policy",
            seo_title="Privacy Policy — UltraSizePDF Document Security",
            description="Read the UltraSizePDF Privacy Policy. Learn how uploaded PDFs and images are encrypted over HTTPS, never used for AI training, and auto-deleted.",
            path="/privacy",
            body=body,
        )
    )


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
    <p>Every PDF conversion tier starts at a flat <strong>₹37 minimum</strong>:</p>
    <ul>
      <li><strong>Standard:</strong> ₹37 minimum (up to 100 pages) · ₹0.37/page after 100 pages</li>
      <li><strong>Balanced:</strong> ₹37 minimum (up to 33 pages) · ₹1.12/page after 33 pages</li>
      <li><strong>Pro / Scholar:</strong> ₹37 minimum (up to 17 pages) · ₹2.17/page after 17 pages</li>
      <li><strong>Ultra Precision:</strong> ₹37 minimum (up to 13 pages) · ₹2.84/page after 13 pages</li>
      <li><strong>Image to Text &amp; Batch Image OCR:</strong> ₹4 minimum (up to 10 images) · ₹0.40/image after 10 images (Standard tier; ₹12 / ₹22 / ₹29 min for higher tiers)</li>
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
    return HTMLResponse(
        PAGE_TEMPLATE.format(
            title="Terms, Conditions & Refund Policy",
            seo_title="Terms, Conditions & Refund Policy — UltraSizePDF",
            description="Review UltraSizePDF Terms of Service, transparent pay-per-file pricing, AI accuracy disclaimer, and refund policy (OneSideLabs, India).",
            path="/terms",
            body=body,
        )
    )
