from concurrent.futures import ThreadPoolExecutor, as_completed
import base64
import csv
import hashlib
import hmac
import html as html_lib
import io
import json
import os
import shutil
import threading
import time
import uuid
import zipfile
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, PlainTextResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from pypdf import PdfReader, PdfWriter

from guides import GUIDES, router as guides_router
from ledger import (
    export_ledger_csv,
    load_ledger_rows,
    record_paid_order,
    summarize_ledger,
)
from pages import router as pages_router
from seo_pages import (
    INDEXNOW_KEY,
    LASTMOD,
    SEO_PAGES,
    SITE_URL,
    build_json_ld,
    build_llms_txt,
    get_page_config,
    render_below_fold_html,
)
from payments import (
    calculate_image_price_inr,
    calculate_price_inr,
    check_phonepe_status,
    create_phonepe_payment,
    is_phonepe_configured,
)
from pipeline import (
    build_docx_from_markdown,
    build_html_and_pdf,
    build_translation_prompt,
    extract_pdf_tables_to_csv,
    find_chrome,
    inspect_pdf,
    ocr_and_translate_chunk,
    ocr_image,
    render_html_to_pdf_file,
    split_pdf_into_chunks,
)

BASE_DIR = Path(__file__).resolve().parent
JOBS_DIR = BASE_DIR / "jobs"
UPLOADS_DIR = BASE_DIR / "uploads"
STATIC_DIR = BASE_DIR / "static"
LEDGER_PATH = JOBS_DIR / "payments_ledger.jsonl"

JOBS_DIR.mkdir(exist_ok=True)
UPLOADS_DIR.mkdir(exist_ok=True)
STATIC_DIR.mkdir(exist_ok=True)

app = FastAPI(title="UltraSizePDF")
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
app.include_router(pages_router)
app.include_router(guides_router)

_GUIDE_PATHS = {g["path"] for g in GUIDES.values()}
_PUBLIC_HTML_PATHS = set(SEO_PAGES.keys()) | _GUIDE_PATHS | {"/about", "/contact", "/privacy", "/terms"}
_SSR_CACHE_HEADER = "public, max-age=300, s-maxage=86400, stale-while-revalidate=604800"
_STATIC_CACHE_HEADER = "public, max-age=31536000, immutable"


@app.middleware("http")
async def cache_control_middleware(request: Request, call_next):
    response = await call_next(request)
    path = request.url.path
    if path.startswith("/api/") or path.startswith("/payment/") or path.startswith("/admin"):
        response.headers["Cache-Control"] = "no-store"
        if path.startswith("/admin"):
            response.headers["X-Robots-Tag"] = "noindex, nofollow"
    elif path.startswith("/static/") and response.status_code == 200:
        response.headers["Cache-Control"] = _STATIC_CACHE_HEADER
    elif request.method == "GET" and path in _PUBLIC_HTML_PATHS and response.status_code == 200:
        response.headers["Cache-Control"] = _SSR_CACHE_HEADER
    return response

# In-memory job runner controls & simple per-IP rate limiter for AI abuse protection
_stop_events: dict[str, threading.Event] = {}
_running_threads: dict[str, threading.Thread] = {}
_state_lock = threading.RLock()
_rate_limit_hits: dict[str, list[float]] = {}


def _enforce_rate_limit(request: Request, max_per_hour: int = 15) -> None:
    ip = (request.headers.get("x-forwarded-for") or (request.client.host if request.client else "unknown")).split(",")[0].strip()
    now = time.time()
    cutoff = now - 3600
    with _state_lock:
        hits = [t for t in _rate_limit_hits.get(ip, []) if t > cutoff]
        if len(hits) >= max_per_hour:
            raise HTTPException(status_code=429, detail="Rate limit reached. Please try again later.")
        hits.append(now)
        _rate_limit_hits[ip] = hits


def _job_state_path(job_id: str) -> Path:
    return JOBS_DIR / job_id / "state.json"


def _load_job(job_id: str) -> dict:
    with _state_lock:
        p = _job_state_path(job_id)
        if not p.exists():
            raise HTTPException(status_code=404, detail="Job not found")
        return json.loads(p.read_text(encoding="utf-8"))


def _save_job(job_id: str, state: dict) -> None:
    with _state_lock:
        p = _job_state_path(job_id)
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, p)


def _append_log(job_id: str, message: str) -> None:
    with _state_lock:
        state = _load_job(job_id)
        ts = datetime.now().strftime("%H:%M:%S")
        state.setdefault("logs", []).append(f"[{ts}] {message}")
        state["logs"] = state["logs"][-200:]
        _save_job(job_id, state)


class InspectRequest(BaseModel):
    pdf_path: str


class CreateJobRequest(BaseModel):
    pdf_path: str
    start_page: int = 1
    end_page: int = 5
    batch_size: int = 5
    target_language: str = "Telugu"
    model: str = "gemini-4-hydrogen"
    translation_style: str = "preserve_verses"
    custom_instructions: str = ""
    api_key: Optional[str] = None


def _render_seo_index(path: str) -> HTMLResponse:
    index_file = STATIC_DIR / "index.html"
    if not index_file.exists():
        return HTMLResponse("<h1>UI not found</h1>", status_code=500)
    html_text = index_file.read_text(encoding="utf-8")
    page = get_page_config(path)
    canonical = f"{SITE_URL}{page['path']}" if page["path"] != "/" else f"{SITE_URL}/"
    og_image = f"{SITE_URL}/static/og-default.png"
    t_esc = html_lib.escape(page["title"])
    d_esc = html_lib.escape(page["description"])
    json_ld = build_json_ld(page)

    analytics_tags = []
    gsc_meta = os.environ.get("GSC_META_VERIFICATION", "").strip()
    if gsc_meta:
        analytics_tags.append(f'  <meta name="google-site-verification" content="{html_lib.escape(gsc_meta)}" />')
    cf_token = os.environ.get("CF_WEB_ANALYTICS_TOKEN", "").strip()
    if cf_token:
        analytics_tags.append(
            f'  <script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon=\'{{"token": "{html_lib.escape(cf_token)}"}}\'></script>'
        )
    ga4_id = os.environ.get("GA4_MEASUREMENT_ID", "").strip()
    if ga4_id:
        safe_ga = html_lib.escape(ga4_id)
        analytics_tags.append(
            f'  <script async src="https://www.googletagmanager.com/gtag/js?id={safe_ga}"></script>'
            f'<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag("js",new Date());gtag("config","{safe_ga}");</script>'
        )
    analytics_html = ("\n" + "\n".join(analytics_tags)) if analytics_tags else ""

    head_block = f"""<title>{t_esc}</title>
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
  <meta property="og:type" content="website" />
  <meta property="og:url" content="{canonical}" />
  <meta property="og:image" content="{og_image}" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{t_esc}" />
  <meta name="twitter:description" content="{d_esc}" />
  <meta name="twitter:image" content="{og_image}" />{analytics_html}
  <script type="application/ld+json">{json_ld}</script>"""

    seo_init = {
        "path": page["path"],
        "tab": page["tab"],
        "lang": page.get("default_lang"),
        "style": page.get("default_style", "direct"),
        "toolCard": page.get("tool_card"),
        "presetKb": page.get("preset_kb"),
    }

    html_text = html_text.replace("<!--SEO_HEAD-->", head_block)
    html_text = html_text.replace("<!--SEO_H1-->", html_lib.escape(page["h1"]))
    html_text = html_text.replace("<!--SEO_SUBTITLE-->", html_lib.escape(page["subtitle"]))
    html_text = html_text.replace("<!--SEO_BELOW_FOLD-->", render_below_fold_html(page))
    html_text = html_text.replace(
        "window.__SEO_INIT__ = {};",
        f"window.__SEO_INIT__ = {json.dumps(seo_init, ensure_ascii=False)};",
    )
    return HTMLResponse(html_text)


@app.get("/", response_class=HTMLResponse)
def index():
    return _render_seo_index("/")


@app.head("/")
def index_head():
    return Response(status_code=200)


for _seo_path in SEO_PAGES:
    if _seo_path == "/":
        continue
    def _make_handler(p: str):
        def _handler():
            return _render_seo_index(p)
        return _handler
    app.add_api_route(_seo_path, _make_handler(_seo_path), methods=["GET"], response_class=HTMLResponse)


@app.get("/robots.txt", response_class=PlainTextResponse)
def robots_txt():
    return f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n"


@app.get("/llms.txt", response_class=PlainTextResponse)
def llms_txt():
    return build_llms_txt()


@app.get(f"/{INDEXNOW_KEY}.txt", response_class=PlainTextResponse)
def indexnow_key_txt():
    return INDEXNOW_KEY


@app.get("/sw.js")
def service_worker():
    sw = STATIC_DIR / "sw.js"
    if not sw.exists():
        raise HTTPException(status_code=404, detail="Service worker not found")
    return FileResponse(str(sw), media_type="application/javascript")


@app.get("/sitemap.xml")
def sitemap_xml():
    urls = (
        list(SEO_PAGES.keys())
        + [g["path"] for g in GUIDES.values()]
        + ["/about", "/contact", "/privacy", "/terms"]
    )
    items = "\n".join(
        f"  <url><loc>{SITE_URL}{u if u != '/' else '/'}</loc><lastmod>{LASTMOD}</lastmod></url>"
        for u in urls
    )
    xml = f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{items}\n</urlset>\n'
    return Response(content=xml, media_type="application/xml")


@app.get("/api/geo")
def api_geo(request: Request):
    country = (
        request.headers.get("cf-ipcountry")
        or request.headers.get("x-appengine-country")
        or request.headers.get("x-vercel-ip-country")
        or request.headers.get("x-country-code")
        or ""
    ).strip().upper()
    if country in ("XX", "T1", "ZZ", "UNKNOWN"):
        country = ""
    return {
        "country": country,
        "accept_language": request.headers.get("accept-language", ""),
    }


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "chrome_available": bool(find_chrome()),
        "has_env_api_key": bool(os.environ.get("GEMINI_API_KEY")),
        "phonepe_configured": is_phonepe_configured(),
        "ledger_sheet_connected": bool(os.environ.get("LEDGER_WEBHOOK_URL", "").strip()),
    }


def _require_admin_auth(request: Request) -> None:
    expected_pw = os.environ.get("ADMIN_PASSWORD", "").strip()
    if not expected_pw:
        raise HTTPException(
            status_code=503,
            detail="Admin ledger is locked. Set ADMIN_PASSWORD in server environment variables to enable.",
        )
    auth = request.headers.get("authorization") or ""
    if not auth.startswith("Basic "):
        raise HTTPException(
            status_code=401,
            detail="Authentication required",
            headers={"WWW-Authenticate": 'Basic realm="UltraSizePDF Admin Ledger"'},
        )
    try:
        decoded = base64.b64decode(auth[6:].strip()).decode("utf-8")
        _, provided_pw = decoded.split(":", 1)
    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": 'Basic realm="UltraSizePDF Admin Ledger"'},
        )
    if not hmac.compare_digest(provided_pw, expected_pw):
        raise HTTPException(
            status_code=401,
            detail="Invalid password",
            headers={"WWW-Authenticate": 'Basic realm="UltraSizePDF Admin Ledger"'},
        )


@app.get("/admin/ledger.csv")
def admin_ledger_csv(request: Request):
    _require_admin_auth(request)
    rows = load_ledger_rows(LEDGER_PATH)
    csv_text = export_ledger_csv(rows)
    return Response(
        content=csv_text,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="ultrasizepdf_payment_ledger.csv"'},
    )


@app.get("/admin/ledger", response_class=HTMLResponse)
def admin_ledger_page(request: Request):
    _require_admin_auth(request)
    rows = load_ledger_rows(LEDGER_PATH)
    s = summarize_ledger(rows)
    esc = html_lib.escape
    tr_html = "".join(
        "<tr>"
        f"<td>{esc(str(r.get('timestamp_ist', '')))}</td>"
        f"<td><code>{esc(str(r.get('merchant_order_id', '')))}</code></td>"
        f"<td><code>{esc(str(r.get('phonepe_transaction_id', '') or r.get('phonepe_order_id', '')))}</code></td>"
        f"<td>{esc(str(r.get('tool_type', '')))}</td>"
        f"<td>{esc(str(r.get('tier', '')))}</td>"
        f"<td>{esc(str(r.get('units', '')))}</td>"
        f"<td>{esc(str(r.get('payment_mode', '')))}</td>"
        f"<td><strong>₹{int(r.get('amount_inr', 0)):,}</strong></td>"
        "</tr>"
        for r in reversed(rows[-500:])
    ) or '<tr><td colspan="8" style="text-align:center;color:#64748b;padding:24px;">No verified payments recorded since last deploy yet.</td></tr>'
    sheet_badge = (
        '<span style="background:#dcfce7;color:#166534;padding:4px 10px;border-radius:999px;font-size:0.78rem;font-weight:700;">✓ Live Google Sheet Sync ON</span>'
        if s["sheet_connected"]
        else '<span style="background:#fef3c7;color:#92400e;padding:4px 10px;border-radius:999px;font-size:0.78rem;font-weight:700;">Google Sheet Sync Not Configured (set LEDGER_WEBHOOK_URL)</span>'
    )
    page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/>
<meta name="robots" content="noindex, nofollow"/><title>UltraSizePDF Payment Reconciliation Ledger</title>
<style>
body{{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;background:#f8fafc;color:#0f172a;padding:24px;}}
.wrap{{max-width:1120px;margin:0 auto;}}
.top{{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px;margin-bottom:20px;}}
.cards{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-bottom:20px;}}
@media(max-width:640px){{.cards{{grid-template-columns:1fr;}}}}
.card{{background:#fff;border:1px solid #e2e8f0;border-radius:12px;padding:18px;}}
.lbl{{font-size:0.8rem;color:#64748b;font-weight:600;}}
.val{{font-size:1.65rem;font-weight:800;color:#4f46e5;margin-top:4px;}}
.sub{{font-size:0.8rem;color:#475569;margin-top:2px;}}
.btn{{display:inline-block;background:#4f46e5;color:#fff;padding:10px 16px;border-radius:9px;text-decoration:none;font-weight:700;font-size:0.88rem;}}
.tbl-wrap{{background:#fff;border:1px solid #e2e8f0;border-radius:12px;overflow-x:auto;}}
table{{width:100%;border-collapse:collapse;font-size:0.84rem;}}
th,td{{text-align:left;padding:10px 12px;border-bottom:1px solid #e2e8f0;white-space:nowrap;}}
th{{background:#f8fafc;font-weight:700;color:#334155;}}
</style></head><body><div class="wrap">
<div class="top">
  <div><h1 style="margin:0 0 6px;font-size:1.5rem;">UltraSizePDF Payment Reconciliation Ledger</h1>{sheet_badge}</div>
  <a class="btn" href="/admin/ledger.csv">⬇ Download CSV for PhonePe Reconciliation</a>
</div>
<div class="cards">
  <div class="card"><div class="lbl">Today ({esc(s['today_date'])} IST)</div><div class="val">₹{s['today_inr']:,}</div><div class="sub">{s['today_count']} verified order(s)</div></div>
  <div class="card"><div class="lbl">This Month ({esc(s['month_label'])})</div><div class="val">₹{s['month_inr']:,}</div><div class="sub">{s['month_count']} verified order(s)</div></div>
  <div class="card"><div class="lbl">Container Total (Recent)</div><div class="val">₹{s['total_inr']:,}</div><div class="sub">{s['total_count']} verified order(s)</div></div>
</div>
<div class="tbl-wrap"><table>
<thead><tr><th>Timestamp (IST)</th><th>Merchant Order ID</th><th>PhonePe Txn ID</th><th>Tool</th><th>Tier</th><th>Units</th><th>Mode</th><th>Amount</th></tr></thead>
<tbody>{tr_html}</tbody>
</table></div>
</div></body></html>"""
    return HTMLResponse(page)


@app.post("/api/inspect")
def api_inspect(req: InspectRequest):
    pdf_path = Path(req.pdf_path).expanduser()
    if not pdf_path.is_file():
        raise HTTPException(status_code=400, detail=f"File not found: {pdf_path}")
    try:
        return inspect_pdf(pdf_path)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not read PDF: {exc}")


@app.post("/api/upload")
async def api_upload(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Please upload a .pdf file")
    dest = UPLOADS_DIR / f"{uuid.uuid4().hex[:8]}_{Path(file.filename).name}"
    with open(dest, "wb") as f:
        shutil.copyfileobj(file.file, f)
    return inspect_pdf(dest)


@app.post("/api/jobs")
def create_job(req: CreateJobRequest):
    pdf_path = Path(req.pdf_path).expanduser()
    if not pdf_path.is_file():
        raise HTTPException(status_code=400, detail=f"PDF not found: {pdf_path}")

    info = inspect_pdf(pdf_path)
    total_pages = info["total_pages"]
    start_page = max(1, min(req.start_page, total_pages))
    end_page = max(start_page, min(req.end_page, total_pages))
    batch_size = max(1, min(req.batch_size, 25))

    job_id = uuid.uuid4().hex[:10]
    job_dir = JOBS_DIR / job_id
    job_dir.mkdir(parents=True, exist_ok=True)

    pages_count = max(1, end_page - start_page + 1)
    amount_inr = calculate_price_inr(pages_count, req.model)

    state = {
        "job_id": job_id,
        "created_at": datetime.now().isoformat(),
        "status": "created",
        "stage": "idle",
        "paid": not is_phonepe_configured(),
        "amount_inr": amount_inr,
        "merchant_order_id": None,
        "pdf_path": str(pdf_path.resolve()),
        "filename": pdf_path.name,
        "book_title": pdf_path.stem,
        "total_pdf_pages": total_pages,
        "start_page": start_page,
        "end_page": end_page,
        "batch_size": batch_size,
        "target_language": req.target_language,
        "model": req.model,
        "translation_style": req.translation_style,
        "custom_instructions": req.custom_instructions,
        "chunks": [],
        "completed_batches": 0,
        "total_batches": 0,
        "output_pdf": None,
        "output_md": None,
        "error": None,
        "logs": [f"[{datetime.now().strftime('%H:%M:%S')}] Job created for {pdf_path.name} (pages {start_page}–{end_page})"],
    }
    _save_job(job_id, state)

    # Keep API key in memory only if passed (not saved to state.json)
    if req.api_key:
        (job_dir / ".api_key_tmp").write_text(req.api_key.strip(), encoding="utf-8")

    return state


def _run_pipeline_worker(job_id: str, api_key: Optional[str]):
    stop_event = _stop_events[job_id]
    job_dir = JOBS_DIR / job_id
    chunks_dir = job_dir / "chunks"
    batches_dir = job_dir / "batches"
    batches_dir.mkdir(parents=True, exist_ok=True)

    try:
        state = _load_job(job_id)
        state["status"] = "running"
        state["stage"] = "splitting"
        state["error"] = None
        _save_job(job_id, state)

        _append_log(
            job_id,
            f"Splitting pages {state['start_page']}–{state['end_page']} into batches of {state['batch_size']}...",
        )
        chunks = split_pdf_into_chunks(
            Path(state["pdf_path"]),
            chunks_dir,
            state["start_page"],
            state["end_page"],
            state["batch_size"],
        )

        state = _load_job(job_id)
        state["chunks"] = chunks
        state["total_batches"] = len(chunks)
        state["stage"] = "translating"
        _save_job(job_id, state)
        _append_log(job_id, f"Prepared {len(chunks)} PDF batch(es).")

        # Stage 2: OCR + Translate (4 parallel workers for ~4x faster conversion)
        pending_chunks = []
        for chunk in chunks:
            bnum = chunk["batch_num"]
            batch_md_path = batches_dir / f"batch_{bnum:04d}.md"
            if batch_md_path.exists() and batch_md_path.read_text(encoding="utf-8").strip():
                _append_log(job_id, f"Batch {bnum}/{len(chunks)} already done — skipping.")
            else:
                pending_chunks.append(chunk)

        done_count = len(chunks) - len(pending_chunks)
        state = _load_job(job_id)
        state["completed_batches"] = done_count
        _save_job(job_id, state)

        def _process_one(chunk: dict):
            if stop_event.is_set():
                return None
            bnum = chunk["batch_num"]
            batch_md_path = batches_dir / f"batch_{bnum:04d}.md"
            _append_log(
                job_id,
                f"Translating batch {bnum}/{len(chunks)} (pages {chunk['start_page']}–{chunk['end_page']})...",
            )
            prompt = build_translation_prompt(
                target_language=state["target_language"],
                translation_style=state["translation_style"],
                start_page=chunk["start_page"],
                end_page=chunk["end_page"],
                custom_instructions=state["custom_instructions"],
            )
            translated_md = ocr_and_translate_chunk(
                chunk_path=Path(chunk["chunk_path"]),
                model=state["model"],
                prompt=prompt,
                api_key=api_key,
            )
            batch_md_path.write_text(translated_md, encoding="utf-8")
            return bnum

        if pending_chunks:
            worker_cap = int(os.environ.get("MAX_WORKERS", "12"))
            max_workers = min(max(1, worker_cap), len(pending_chunks))
            with ThreadPoolExecutor(max_workers=max_workers) as pool:
                futures = {pool.submit(_process_one, ch): ch for ch in pending_chunks}
                for fut in as_completed(futures):
                    if stop_event.is_set():
                        pool.shutdown(wait=False, cancel_futures=True)
                        s = _load_job(job_id)
                        s["status"] = "paused"
                        s["stage"] = "paused"
                        _save_job(job_id, s)
                        _append_log(job_id, "Paused by user. You can resume anytime.")
                        return
                    bnum = fut.result()
                    if bnum is not None:
                        done_now = len(list(batches_dir.glob("batch_*.md")))
                        s = _load_job(job_id)
                        s["completed_batches"] = done_now
                        _save_job(job_id, s)
                        _append_log(job_id, f"Completed batch {bnum}/{len(chunks)} ({done_now}/{len(chunks)} done).")

        # Stage 3: Build PDF
        state = _load_job(job_id)
        state["stage"] = "rendering_pdf"
        _save_job(job_id, state)
        _append_log(job_id, "Rendering final Unicode PDF with Chrome...")

        result = build_html_and_pdf(
            job_dir=job_dir,
            book_title=state["book_title"],
            target_language=state["target_language"],
            batches_dir=batches_dir,
        )

        state = _load_job(job_id)
        state["status"] = "completed"
        state["stage"] = "done"
        state["output_pdf"] = result["pdf_path"]
        state["output_md"] = result["md_path"]
        _save_job(job_id, state)
        _append_log(job_id, f"Done! PDF saved to {result['pdf_path']}")

    except Exception as exc:
        state = _load_job(job_id)
        state["status"] = "error"
        state["error"] = str(exc)
        _save_job(job_id, state)
        _append_log(job_id, f"ERROR: {exc}")


class RunJobRequest(BaseModel):
    api_key: Optional[str] = None


def _public_base_url(request: Request) -> str:
    proto = (request.headers.get("x-forwarded-proto") or request.url.scheme or "https").split(",")[0].strip()
    host = (request.headers.get("x-forwarded-host") or request.headers.get("host") or request.url.netloc).split(",")[0].strip()
    if "ultrasizepdf.com" in host:
        proto = "https"
    return f"{proto}://{host}".rstrip("/")


@app.post("/api/jobs/{job_id}/pay")
def init_phonepe_payment(job_id: str, request: Request):
    state = _load_job(job_id)
    if not is_phonepe_configured():
        return {"payment_required": False, "job_id": job_id}

    merchant_order_id = f"USP_{job_id}_{uuid.uuid4().hex[:6].upper()}"
    base = _public_base_url(request)
    redirect_url = f"{base}/payment/callback?job_id={job_id}"
    try:
        resp = create_phonepe_payment(
            merchant_order_id=merchant_order_id,
            amount_inr=state.get("amount_inr", 37),
            redirect_url=redirect_url,
            message=f"UltraSizePDF - {state['filename']}",
        )
        state["merchant_order_id"] = merchant_order_id
        _save_job(job_id, state)
        return {
            "payment_required": True,
            "merchant_order_id": merchant_order_id,
            "redirect_url": resp.get("redirectUrl"),
        }
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))


@app.get("/payment/callback")
def phonepe_callback(job_id: str):
    try:
        state = _load_job(job_id)
    except HTTPException:
        return RedirectResponse(url=f"/?job_id={job_id}&payment=server_restarted")
    order_id = state.get("merchant_order_id")
    if not order_id:
        return RedirectResponse(url=f"/?job_id={job_id}&payment=missing")
    try:
        status_data = check_phonepe_status(order_id)
        pg_state = (status_data.get("state") or "").upper()
        if pg_state == "COMPLETED":
            state["paid"] = True
            _save_job(job_id, state)
            pages_cnt = max(1, int(state.get("end_page", 1)) - int(state.get("start_page", 1)) + 1)
            record_paid_order(
                ledger_path=LEDGER_PATH,
                merchant_order_id=order_id,
                tool_type="pdf_translate",
                amount_inr=int(state.get("amount_inr", 37)),
                model=str(state.get("model", "")),
                units=pages_cnt,
                pg_data=status_data,
                source="callback",
            )
            _append_log(job_id, f"PhonePe payment verified ({order_id}). Starting conversion...")
            run_job(job_id)
            return RedirectResponse(url=f"/?job_id={job_id}&payment=success")
        return RedirectResponse(url=f"/?job_id={job_id}&payment={pg_state.lower() or 'failed'}")
    except Exception as exc:
        _append_log(job_id, f"Payment verification error: {exc}")
        return RedirectResponse(url=f"/?job_id={job_id}&payment=error")


@app.api_route("/api/webhooks/phonepe", methods=["GET", "POST"])
async def phonepe_webhook(request: Request):
    if request.method == "GET":
        return {"status": "ok", "service": "UltraSizePDF PhonePe Webhook"}

    wh_user = os.environ.get("PHONEPE_WEBHOOK_USER", "").strip()
    wh_pass = os.environ.get("PHONEPE_WEBHOOK_PASS", "").strip()
    if wh_user and wh_pass:
        expected = hashlib.sha256(f"{wh_user}:{wh_pass}".encode("utf-8")).hexdigest()
        incoming = (request.headers.get("authorization") or "").strip()
        if not hmac.compare_digest(incoming.lower(), expected.lower()):
            raise HTTPException(status_code=401, detail="Invalid webhook signature")

    try:
        data = await request.json()
    except Exception:
        return {"status": "ok"}

    payload = data.get("payload") if isinstance(data, dict) else None
    if not isinstance(payload, dict):
        payload = data if isinstance(data, dict) else {}

    merchant_order_id = str(payload.get("merchantOrderId") or "").strip()
    pg_state = str(payload.get("state") or data.get("event") or "").upper()

    if merchant_order_id.startswith("USP_") and ("COMPLETED" in pg_state):
        parts = merchant_order_id.split("_")
        if len(parts) >= 3:
            job_id = parts[1]
            try:
                state = _load_job(job_id)
                pages_cnt = max(1, int(state.get("end_page", 1)) - int(state.get("start_page", 1)) + 1)
                record_paid_order(
                    ledger_path=LEDGER_PATH,
                    merchant_order_id=merchant_order_id,
                    tool_type="pdf_translate",
                    amount_inr=int(state.get("amount_inr", 37)),
                    model=str(state.get("model", "")),
                    units=pages_cnt,
                    pg_data=data,
                    source="webhook",
                )
                if not state.get("paid"):
                    state["paid"] = True
                    _save_job(job_id, state)
                    _append_log(job_id, f"PhonePe webhook confirmed payment ({merchant_order_id}). Starting conversion...")
                    run_job(job_id)
            except Exception:
                pass
    elif merchant_order_id.startswith("USPAI_") and ("COMPLETED" in pg_state):
        parts = merchant_order_id.split("_")
        if len(parts) >= 3:
            ai_order_id = parts[1]
            try:
                state = _load_job(f"ai_{ai_order_id}")
                record_paid_order(
                    ledger_path=LEDGER_PATH,
                    merchant_order_id=merchant_order_id,
                    tool_type=str(state.get("kind", "ai_order")),
                    amount_inr=int(state.get("amount_inr", 4)),
                    model=str(state.get("model", "")),
                    units=len(state.get("files", [])) or 1,
                    pg_data=data,
                    source="webhook",
                )
                if not state.get("paid"):
                    state["paid"] = True
                    _save_job(f"ai_{ai_order_id}", state)
            except Exception:
                pass
    return {"status": "ok"}


@app.post("/api/ai/orders")
async def create_ai_order(
    request: Request,
    kind: str = Form(...),
    files: List[UploadFile] = File(...),
    mode: str = Form("extract"),
    target_language: str = Form("English"),
    model: str = Form("gemini-3.5-flash-lite"),
    output_format: str = Form("xlsx"),
):
    if kind not in ("image_ocr", "pdf_to_excel", "batch_image_ocr"):
        raise HTTPException(status_code=400, detail="Unsupported order kind.")
    if not files:
        raise HTTPException(status_code=400, detail="Please upload at least 1 file.")

    order_id = uuid.uuid4().hex[:10]
    order_key = f"ai_{order_id}"
    in_dir = JOBS_DIR / order_key / "inputs"
    in_dir.mkdir(parents=True, exist_ok=True)

    saved_files = []
    for idx, uf in enumerate(files, start=1):
        safe_name = Path(uf.filename or f"file_{idx}").name
        dest = in_dir / f"{idx:03d}_{safe_name}"
        raw = await uf.read()
        if not raw:
            continue
        dest.write_bytes(raw)
        saved_files.append({"path": str(dest), "filename": safe_name, "mime": uf.content_type or "application/octet-stream"})

    if not saved_files:
        raise HTTPException(status_code=400, detail="Uploaded files were empty.")

    if kind == "pdf_to_excel":
        info = inspect_pdf(Path(saved_files[0]["path"]))
        amount_inr = calculate_price_inr(info["total_pages"], model)
    else:
        amount_inr = calculate_image_price_inr(len(saved_files), model)

    state = {
        "order_id": order_id,
        "kind": kind,
        "created_at": datetime.now().isoformat(),
        "paid": not is_phonepe_configured(),
        "amount_inr": amount_inr,
        "merchant_order_id": None,
        "mode": mode,
        "target_language": target_language,
        "model": model,
        "output_format": output_format,
        "files": saved_files,
    }
    _save_job(order_key, state)

    if not is_phonepe_configured():
        return {"payment_required": False, "order_id": order_id, "amount_inr": amount_inr}

    merchant_order_id = f"USPAI_{order_id}_{uuid.uuid4().hex[:6].upper()}"
    base = _public_base_url(request)
    redirect_url = f"{base}/payment/ai-callback?order_id={order_id}"
    try:
        resp = create_phonepe_payment(
            merchant_order_id=merchant_order_id,
            amount_inr=amount_inr,
            redirect_url=redirect_url,
            message=f"UltraSizePDF - {kind.replace('_', ' ').title()}",
        )
        state["merchant_order_id"] = merchant_order_id
        _save_job(order_key, state)
        return {
            "payment_required": True,
            "order_id": order_id,
            "amount_inr": amount_inr,
            "redirect_url": resp.get("redirectUrl"),
        }
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))


@app.get("/payment/ai-callback")
def phonepe_ai_callback(order_id: str):
    order_key = f"ai_{order_id}"
    try:
        state = _load_job(order_key)
    except HTTPException:
        return RedirectResponse(url=f"/image-to-text?ai_order={order_id}&payment=server_restarted")
    target_path = "/image-to-text" if state.get("kind") == "image_ocr" else "/bank-statement-to-excel"
    merchant_order_id = state.get("merchant_order_id")
    if not merchant_order_id:
        return RedirectResponse(url=f"{target_path}?ai_order={order_id}&payment=missing")
    try:
        status_data = check_phonepe_status(merchant_order_id)
        pg_state = (status_data.get("state") or "").upper()
        if pg_state == "COMPLETED":
            state["paid"] = True
            _save_job(order_key, state)
            record_paid_order(
                ledger_path=LEDGER_PATH,
                merchant_order_id=merchant_order_id,
                tool_type=str(state.get("kind", "ai_order")),
                amount_inr=int(state.get("amount_inr", 4)),
                model=str(state.get("model", "")),
                units=len(state.get("files", [])) or 1,
                pg_data=status_data,
                source="callback",
            )
            return RedirectResponse(url=f"{target_path}?ai_order={order_id}&payment=success")
        return RedirectResponse(url=f"{target_path}?ai_order={order_id}&payment={pg_state.lower() or 'failed'}")
    except Exception:
        return RedirectResponse(url=f"{target_path}?ai_order={order_id}&payment=error")


@app.post("/api/ai/orders/{order_id}/execute")
def execute_ai_order(order_id: str):
    order_key = f"ai_{order_id}"
    state = _load_job(order_key)
    if is_phonepe_configured() and not state.get("paid"):
        raise HTTPException(status_code=402, detail="Payment required before conversion.")
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise HTTPException(status_code=400, detail="Server GEMINI_API_KEY is not configured.")

    kind = state["kind"]
    model = state.get("model", "gemini-3.5-flash-lite")
    files = state.get("files", [])
    out_dir = JOBS_DIR / order_key

    if kind == "image_ocr":
        results = []
        for i, fmeta in enumerate(files, start=1):
            raw = Path(fmeta["path"]).read_bytes()
            txt = ocr_image(
                image_bytes=raw,
                mime_type=fmeta.get("mime") or "image/jpeg",
                mode=state.get("mode", "extract"),
                target_language=state.get("target_language", "English"),
                model=model,
                api_key=api_key,
            )
            results.append(f"--- Image {i}: {fmeta['filename']} ---\n{txt}" if len(files) > 1 else txt)
        return {"kind": "image_ocr", "count": len(files), "text": "\n\n".join(results)}

    if kind == "pdf_to_excel":
        pdf_path = Path(files[0]["path"])
        stem = Path(files[0]["filename"]).stem
        csv_text = extract_pdf_tables_to_csv(pdf_path, model=model, api_key=api_key)
        if state.get("output_format") == "csv":
            csv_path = out_dir / f"{stem}.csv"
            csv_path.write_text(csv_text, encoding="utf-8")
            return FileResponse(str(csv_path), media_type="text/csv", filename=f"{stem}.csv")
        from openpyxl import Workbook

        wb = Workbook()
        ws = wb.active
        ws.title = "Extracted Data"
        for row in csv.reader(io.StringIO(csv_text)):
            ws.append(row)
        xlsx_path = out_dir / f"{stem}.xlsx"
        wb.save(str(xlsx_path))
        return FileResponse(
            str(xlsx_path),
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            filename=f"{stem}.xlsx",
        )

    # batch_image_ocr
    parts = []
    for idx, fmeta in enumerate(files, start=1):
        raw = Path(fmeta["path"]).read_bytes()
        txt = ocr_image(
            image_bytes=raw,
            mime_type=fmeta.get("mime") or "image/jpeg",
            mode=state.get("mode", "extract"),
            target_language=state.get("target_language", "English"),
            model=model,
            api_key=api_key,
        )
        parts.append(f"## Image {idx}: {fmeta['filename']}\n\n{txt}")
    combined = "\n\n---\n\n".join(parts)
    if state.get("output_format") == "txt":
        txt_path = out_dir / "batch_extracted.txt"
        txt_path.write_text(combined, encoding="utf-8")
        return FileResponse(str(txt_path), media_type="text/plain; charset=utf-8", filename="batch_extracted.txt")
    docx_path = out_dir / "batch_extracted.docx"
    build_docx_from_markdown(combined, docx_path, "Batch Image OCR")
    return FileResponse(
        str(docx_path),
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        filename="batch_extracted.docx",
    )


@app.post("/api/jobs/{job_id}/run")
def run_job(job_id: str, req: Optional[RunJobRequest] = None):
    state = _load_job(job_id)
    if is_phonepe_configured() and not state.get("paid"):
        raise HTTPException(status_code=402, detail="Payment required before starting conversion.")
    t = _running_threads.get(job_id)
    if t and t.is_alive():
        return {"status": "already_running"}

    job_dir = JOBS_DIR / job_id
    api_key = (req.api_key if req and req.api_key else None)
    if not api_key and (job_dir / ".api_key_tmp").exists():
        api_key = (job_dir / ".api_key_tmp").read_text(encoding="utf-8").strip() or None
    if not api_key:
        api_key = os.environ.get("GEMINI_API_KEY")

    if not api_key:
        raise HTTPException(
            status_code=400,
            detail="Gemini API key is required. Enter it in the UI or set GEMINI_API_KEY in your environment.",
        )

    stop_event = threading.Event()
    _stop_events[job_id] = stop_event
    thread = threading.Thread(
        target=_run_pipeline_worker, args=(job_id, api_key), daemon=True
    )
    _running_threads[job_id] = thread
    thread.start()
    return {"status": "started", "job_id": job_id}


@app.post("/api/jobs/{job_id}/stop")
def stop_job(job_id: str):
    ev = _stop_events.get(job_id)
    if ev:
        ev.set()
        _append_log(job_id, "Stop requested — will pause after current batch finishes.")
    return {"status": "stopping"}


@app.post("/api/jobs/{job_id}/build-pdf")
def rebuild_pdf(job_id: str):
    state = _load_job(job_id)
    job_dir = JOBS_DIR / job_id
    batches_dir = job_dir / "batches"
    try:
        result = build_html_and_pdf(
            job_dir=job_dir,
            book_title=state["book_title"],
            target_language=state["target_language"],
            batches_dir=batches_dir,
        )
        state["output_pdf"] = result["pdf_path"]
        state["output_md"] = result["md_path"]
        _save_job(job_id, state)
        _append_log(job_id, f"Rebuilt PDF from {result['batches_included']} completed batch(es).")
        return result
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.get("/api/jobs")
def list_jobs():
    jobs = []
    for p in sorted(JOBS_DIR.glob("*/state.json"), reverse=True):
        try:
            jobs.append(json.loads(p.read_text(encoding="utf-8")))
        except Exception:
            pass
    jobs.sort(key=lambda x: x.get("created_at", ""), reverse=True)
    return jobs


@app.get("/api/jobs/{job_id}")
def get_job(job_id: str):
    return _load_job(job_id)


@app.get("/api/jobs/{job_id}/preview")
def preview_job(job_id: str):
    _load_job(job_id)
    batches_dir = JOBS_DIR / job_id / "batches"
    parts = []
    for bf in sorted(batches_dir.glob("batch_*.md")):
        parts.append(bf.read_text(encoding="utf-8"))
    return {"markdown": "\n\n---\n\n".join(parts)}


@app.get("/api/jobs/{job_id}/download/{kind}")
def download_output(job_id: str, kind: str):
    state = _load_job(job_id)
    job_dir = JOBS_DIR / job_id
    if kind == "docx":
        md_path = job_dir / "translated.md"
        if not md_path.exists():
            raise HTTPException(status_code=404, detail="Translated text not generated yet")
        docx_path = job_dir / "translated.docx"
        build_docx_from_markdown(md_path.read_text(encoding="utf-8"), docx_path, state["book_title"])
        return FileResponse(
            str(docx_path),
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            filename=f"{state['book_title']}_{state['target_language']}.docx",
        )

    mapping = {
        "pdf": (job_dir / "translated.pdf", "application/pdf", f"{state['book_title']}_{state['target_language']}.pdf"),
        "md": (job_dir / "translated.md", "text/markdown", f"{state['book_title']}_{state['target_language']}.md"),
        "txt": (job_dir / "translated.md", "text/plain; charset=utf-8", f"{state['book_title']}_{state['target_language']}.txt"),
        "html": (job_dir / "translated.html", "text/html", f"{state['book_title']}_{state['target_language']}.html"),
    }
    if kind not in mapping:
        raise HTTPException(status_code=400, detail="Invalid download type")
    path, media_type, filename = mapping[kind]
    if not path.exists():
        raise HTTPException(status_code=404, detail=f"{kind.upper()} not generated yet")
    return FileResponse(str(path), media_type=media_type, filename=filename)


@app.post("/api/image-to-text")
async def api_image_to_text(
    request: Request,
    file: UploadFile = File(...),
    mode: str = Form("extract"),
    target_language: str = Form("Telugu"),
    model: str = Form("gemini-4-hydrogen"),
    custom_instructions: str = Form(""),
    api_key: str = Form(""),
):
    _enforce_rate_limit(request, max_per_hour=15)
    if is_phonepe_configured():
        raise HTTPException(status_code=402, detail="Payment required before extraction.")
    resolved_key = api_key.strip() or os.environ.get("GEMINI_API_KEY")
    if not resolved_key:
        raise HTTPException(
            status_code=400,
            detail="Gemini API key is required. Enter it in the UI or set GEMINI_API_KEY.",
        )

    mime_type = file.content_type or "image/png"
    if not mime_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Please upload a valid image file (PNG, JPG, WebP).")

    image_bytes = await file.read()
    if not image_bytes:
        raise HTTPException(status_code=400, detail="Uploaded image is empty.")

    try:
        text = ocr_image(
            image_bytes=image_bytes,
            mime_type=mime_type,
            mode=mode,
            target_language=target_language,
            model=model,
            custom_instructions=custom_instructions,
            api_key=resolved_key,
        )
        return {"filename": file.filename, "mode": mode, "text": text}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/api/tools/split")
async def tool_split_pdf(
    file: UploadFile = File(...),
    start_page: int = Form(1),
    end_page: int = Form(10),
):
    tmp_in = UPLOADS_DIR / f"split_in_{uuid.uuid4().hex[:8]}.pdf"
    tmp_out = UPLOADS_DIR / f"split_out_{uuid.uuid4().hex[:8]}.pdf"
    with open(tmp_in, "wb") as f:
        shutil.copyfileobj(file.file, f)
    try:
        reader = PdfReader(str(tmp_in))
        total = len(reader.pages)
        s = max(1, min(start_page, total))
        e = max(s, min(end_page, total))
        writer = PdfWriter()
        for idx in range(s - 1, e):
            writer.add_page(reader.pages[idx])
        with open(tmp_out, "wb") as f:
            writer.write(f)
        stem = Path(file.filename or "document").stem
        return FileResponse(str(tmp_out), media_type="application/pdf", filename=f"{stem}_p{s}-{e}.pdf")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Split failed: {exc}")


@app.post("/api/tools/merge")
async def tool_merge_pdfs(files: List[UploadFile] = File(...)):
    if len(files) < 2:
        raise HTTPException(status_code=400, detail="Please upload at least 2 PDF files to merge.")
    tmp_out = UPLOADS_DIR / f"merged_{uuid.uuid4().hex[:8]}.pdf"
    writer = PdfWriter()
    try:
        for uf in files:
            tmp_in = UPLOADS_DIR / f"merge_in_{uuid.uuid4().hex[:8]}.pdf"
            with open(tmp_in, "wb") as f:
                shutil.copyfileobj(uf.file, f)
            reader = PdfReader(str(tmp_in))
            for page in reader.pages:
                writer.add_page(page)
        with open(tmp_out, "wb") as f:
            writer.write(f)
        return FileResponse(str(tmp_out), media_type="application/pdf", filename="merged.pdf")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Merge failed: {exc}")


@app.post("/api/tools/compress")
async def tool_compress_pdf(file: UploadFile = File(...)):
    tmp_in = UPLOADS_DIR / f"comp_in_{uuid.uuid4().hex[:8]}.pdf"
    tmp_out = UPLOADS_DIR / f"comp_out_{uuid.uuid4().hex[:8]}.pdf"
    with open(tmp_in, "wb") as f:
        shutil.copyfileobj(file.file, f)
    try:
        reader = PdfReader(str(tmp_in))
        writer = PdfWriter()
        for page in reader.pages:
            page.compress_content_streams()
            writer.add_page(page)
        writer.add_metadata(reader.metadata or {})
        with open(tmp_out, "wb") as f:
            writer.write(f)
        stem = Path(file.filename or "document").stem
        return FileResponse(str(tmp_out), media_type="application/pdf", filename=f"{stem}_compressed.pdf")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Compress failed: {exc}")


@app.post("/api/tools/image-to-pdf")
async def tool_image_to_pdf(files: List[UploadFile] = File(...)):
    from PIL import Image

    if not files:
        raise HTTPException(status_code=400, detail="Please upload at least 1 image.")
    images = []
    try:
        for uf in files:
            data = await uf.read()
            img = Image.open(io.BytesIO(data)).convert("RGB")
            images.append(img)
        tmp_out = UPLOADS_DIR / f"img2pdf_{uuid.uuid4().hex[:8]}.pdf"
        images[0].save(str(tmp_out), save_all=True, append_images=images[1:])
        return FileResponse(str(tmp_out), media_type="application/pdf", filename="images_combined.pdf")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Image to PDF failed: {exc}")


@app.post("/api/tools/pdf-to-jpg")
async def tool_pdf_to_jpg(file: UploadFile = File(...)):
    import pypdfium2 as pdfium

    tmp_in = UPLOADS_DIR / f"p2j_in_{uuid.uuid4().hex[:8]}.pdf"
    zip_out = UPLOADS_DIR / f"p2j_out_{uuid.uuid4().hex[:8]}.zip"
    with open(tmp_in, "wb") as f:
        shutil.copyfileobj(file.file, f)
    try:
        pdf = pdfium.PdfDocument(str(tmp_in))
        stem = Path(file.filename or "document").stem
        with zipfile.ZipFile(zip_out, "w", zipfile.ZIP_DEFLATED) as zf:
            for i in range(len(pdf)):
                page = pdf[i]
                bitmap = page.render(scale=2.0)
                pil_img = bitmap.to_pil().convert("RGB")
                buf = io.BytesIO()
                pil_img.save(buf, format="JPEG", quality=90)
                zf.writestr(f"{stem}_page_{i+1:04d}.jpg", buf.getvalue())
        return FileResponse(str(zip_out), media_type="application/zip", filename=f"{stem}_pages_jpg.zip")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"PDF to JPG failed: {exc}")


@app.post("/api/tools/text-to-pdf")
async def tool_text_to_pdf(text: str = Form(...), title: str = Form("Document")):
    if not text.strip():
        raise HTTPException(status_code=400, detail="Please enter some text.")
    safe_title = html_lib.escape(title.strip() or "Document")
    safe_body = html_lib.escape(text).replace("\n", "<br/>")
    full_html = (
        f'<!DOCTYPE html><html><head><meta charset="UTF-8"/><title>{safe_title}</title>'
        f'<style>@page{{size:A4;margin:20mm;}}body{{font-family:-apple-system,BlinkMacSystemFont,"Noto Sans",sans-serif;font-size:12pt;line-height:1.7;color:#111;}}</style>'
        f'</head><body><h1>{safe_title}</h1><div>{safe_body}</div></body></html>'
    )
    uid = uuid.uuid4().hex[:8]
    html_path = UPLOADS_DIR / f"txt2pdf_{uid}.html"
    pdf_path = UPLOADS_DIR / f"txt2pdf_{uid}.pdf"
    try:
        render_html_to_pdf_file(full_html, html_path, pdf_path)
        return FileResponse(str(pdf_path), media_type="application/pdf", filename=f"{safe_title}.pdf")
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/api/tools/html-to-pdf")
async def tool_html_to_pdf(html_content: str = Form(""), file: Optional[UploadFile] = File(None)):
    raw = html_content
    if file is not None:
        raw = (await file.read()).decode("utf-8", errors="replace")
    if not raw.strip():
        raise HTTPException(status_code=400, detail="Please paste HTML or upload an .html file.")
    uid = uuid.uuid4().hex[:8]
    html_path = UPLOADS_DIR / f"html2pdf_{uid}.html"
    pdf_path = UPLOADS_DIR / f"html2pdf_{uid}.pdf"
    try:
        render_html_to_pdf_file(raw, html_path, pdf_path)
        return FileResponse(str(pdf_path), media_type="application/pdf", filename="converted.pdf")
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/api/tools/compress-image")
async def tool_compress_image(
    file: UploadFile = File(...),
    target_size: float = Form(200),
    unit: str = Form("KB"),
):
    from PIL import Image

    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="Please upload a valid image.")

    multiplier = 1024 * 1024 if unit.upper() == "MB" else 1024
    target_bytes = max(5 * 1024, int(target_size * multiplier))

    try:
        img = Image.open(io.BytesIO(data)).convert("RGB")
        best_bytes = None

        # Try quality binary search first, then progressively scale down dimensions if needed
        cur_img = img
        for _scale_step in range(8):
            low, high = 15, 95
            step_best = None
            while low <= high:
                mid = (low + high) // 2
                buf = io.BytesIO()
                cur_img.save(buf, format="JPEG", quality=mid, optimize=True)
                raw = buf.getvalue()
                if len(raw) <= target_bytes:
                    step_best = raw
                    low = mid + 1
                else:
                    high = mid - 1
            if step_best is not None:
                best_bytes = step_best
                break
            w, h = cur_img.size
            if w <= 120 or h <= 120:
                buf = io.BytesIO()
                cur_img.save(buf, format="JPEG", quality=15, optimize=True)
                best_bytes = buf.getvalue()
                break
            cur_img = cur_img.resize((int(w * 0.78), int(h * 0.78)), Image.Resampling.LANCZOS)

        stem = Path(file.filename or "image").stem
        out_path = UPLOADS_DIR / f"cimg_{uuid.uuid4().hex[:8]}.jpg"
        out_path.write_bytes(best_bytes)
        label = f"{int(target_size)}{unit.upper()}" if target_size == int(target_size) else f"{target_size}{unit.upper()}"
        return FileResponse(str(out_path), media_type="image/jpeg", filename=f"{stem}_under_{label}.jpg")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Image compression failed: {exc}")


@app.post("/api/tools/pdf-extract-text")
def tool_pdf_extract_text(file: UploadFile = File(...), max_slides: int = Form(20)):
    import pypdfium2 as pdfium

    tmp_in = UPLOADS_DIR / f"p2v_in_{uuid.uuid4().hex[:8]}.pdf"
    with open(tmp_in, "wb") as f:
        shutil.copyfileobj(file.file, f)
    try:
        limit = max(1, min(max_slides, 30))
        slides = []

        # Use C++ PDFium (pypdfium2) — ~100x faster and handles Indic/CID fonts without hanging
        pdf = pdfium.PdfDocument(str(tmp_in))
        num_pages = min(len(pdf), limit)
        for i in range(num_pages):
            page = pdf[i]
            textpage = page.get_textpage()
            txt = (textpage.get_text_range() or "").strip()
            textpage.close()
            page.close()
            if not txt:
                continue
            chunks = [p.strip() for p in txt.replace("\r\n", "\n").split("\n\n") if p.strip()]
            if not chunks:
                chunks = [ln.strip() for ln in txt.splitlines() if ln.strip()]
            for para in chunks:
                clean = " ".join(para.split())
                if len(clean) < 4:
                    continue
                if len(clean) > 160:
                    clean = clean[:157].rsplit(" ", 1)[0] + "..."
                slides.append(clean)
                if len(slides) >= limit:
                    break
            if len(slides) >= limit:
                break
        pdf.close()

        if not slides:
            raise HTTPException(
                status_code=400,
                detail="No selectable text found (this looks like a scanned image PDF — translate/OCR it in the PDF Translator tab first!).",
            )
        return {"slides": slides, "count": len(slides)}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not read PDF text: {exc}")
    finally:
        tmp_in.unlink(missing_ok=True)


@app.post("/api/ai/pdf-to-excel")
async def ai_pdf_to_excel(
    request: Request,
    file: UploadFile = File(...),
    output_format: str = Form("xlsx"),
    model: str = Form("gemini-3.5-flash-lite"),
):
    _enforce_rate_limit(request, max_per_hour=5)
    if is_phonepe_configured():
        raise HTTPException(status_code=402, detail="Payment required before conversion.")
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise HTTPException(status_code=400, detail="Server GEMINI_API_KEY is not configured.")
    tmp_in = UPLOADS_DIR / f"p2x_in_{uuid.uuid4().hex[:8]}.pdf"
    with open(tmp_in, "wb") as f:
        shutil.copyfileobj(file.file, f)
    try:
        csv_text = extract_pdf_tables_to_csv(tmp_in, model=model, api_key=api_key)
        stem = Path(file.filename or "statement").stem
        if output_format == "csv":
            csv_path = UPLOADS_DIR / f"p2x_{uuid.uuid4().hex[:8]}.csv"
            csv_path.write_text(csv_text, encoding="utf-8")
            return FileResponse(str(csv_path), media_type="text/csv", filename=f"{stem}.csv")

        from openpyxl import Workbook

        wb = Workbook()
        ws = wb.active
        ws.title = "Extracted Data"
        reader = csv.reader(io.StringIO(csv_text))
        for row in reader:
            ws.append(row)
        xlsx_path = UPLOADS_DIR / f"p2x_{uuid.uuid4().hex[:8]}.xlsx"
        wb.save(str(xlsx_path))
        return FileResponse(
            str(xlsx_path),
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            filename=f"{stem}.xlsx",
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"PDF to Excel failed: {exc}")


@app.post("/api/ai/batch-image-to-text")
async def ai_batch_image_to_text(
    request: Request,
    files: List[UploadFile] = File(...),
    mode: str = Form("extract"),
    target_language: str = Form("English"),
    model: str = Form("gemini-3.5-flash-lite"),
    output_format: str = Form("docx"),
):
    _enforce_rate_limit(request, max_per_hour=5)
    if is_phonepe_configured():
        raise HTTPException(status_code=402, detail="Payment required before conversion.")
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise HTTPException(status_code=400, detail="Server GEMINI_API_KEY is not configured.")
    if not files:
        raise HTTPException(status_code=400, detail="Please upload at least 1 image.")

    parts = []
    try:
        for idx, uf in enumerate(files, start=1):
            img_bytes = await uf.read()
            mime = uf.content_type or "image/jpeg"
            text = ocr_image(
                image_bytes=img_bytes,
                mime_type=mime,
                mode=mode,
                target_language=target_language,
                model=model,
                api_key=api_key,
            )
            parts.append(f"## Page {idx} ({uf.filename})\n\n{text}")

        combined = "\n\n---\n\n".join(parts)
        uid = uuid.uuid4().hex[:8]
        if output_format == "txt":
            txt_path = UPLOADS_DIR / f"batch_ocr_{uid}.txt"
            txt_path.write_text(combined, encoding="utf-8")
            return FileResponse(str(txt_path), media_type="text/plain; charset=utf-8", filename="batch_extracted.txt")

        docx_path = UPLOADS_DIR / f"batch_ocr_{uid}.docx"
        build_docx_from_markdown(combined, docx_path, "Batch Image OCR")
        return FileResponse(
            str(docx_path),
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            filename="batch_extracted.docx",
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Batch Image OCR failed: {exc}")



