from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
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

from pages import router as pages_router
from payments import (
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

JOBS_DIR.mkdir(exist_ok=True)
UPLOADS_DIR.mkdir(exist_ok=True)
STATIC_DIR.mkdir(exist_ok=True)

app = FastAPI(title="UltraSizePDF")
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
app.include_router(pages_router)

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


SEO_ROUTES = {
    "/pdf-to-telugu": ("Translate Scanned PDF to Telugu Online — UltraSizePDF", "Translate large scanned PDF books (100–1,000+ pages) into Telugu with clean Unicode PDF formatting.", "pdf", "Telugu"),
    "/hindi-pdf-to-telugu": ("Hindi PDF to Telugu Translator Online — UltraSizePDF", "Convert large scanned Hindi PDF books into clean Telugu PDFs starting at ₹30.", "pdf", "Telugu"),
    "/sanskrit-pdf-to-telugu": ("Sanskrit PDF to Telugu Translator Online — UltraSizePDF", "Translate scanned Sanskrit shlokas and books into Telugu script and Telugu meaning.", "pdf", "Telugu"),
    "/pdf-to-hindi": ("Translate Scanned PDF to Hindi Online — UltraSizePDF", "Translate large scanned PDF books (100–1,000+ pages) into Hindi with clean Devanagari PDF output.", "pdf", "Hindi"),
    "/pdf-to-tamil": ("Translate Scanned PDF to Tamil Online — UltraSizePDF", "Translate large scanned PDF books into clean Unicode Tamil PDFs starting at ₹30.", "pdf", "Tamil"),
    "/pdf-to-kannada": ("Translate Scanned PDF to Kannada Online — UltraSizePDF", "Translate large scanned PDF books into clean Unicode Kannada PDFs starting at ₹30.", "pdf", "Kannada"),
    "/pdf-to-malayalam": ("Translate Scanned PDF to Malayalam Online — UltraSizePDF", "Translate large scanned PDF books into clean Unicode Malayalam PDFs starting at ₹30.", "pdf", "Malayalam"),
    "/pdf-to-marathi": ("Translate Scanned PDF to Marathi Online — UltraSizePDF", "Translate large scanned PDF books into clean Marathi PDFs starting at ₹30.", "pdf", "Marathi"),
    "/pdf-to-bengali": ("Translate Scanned PDF to Bengali Online — UltraSizePDF", "Translate large scanned PDF books into clean Bengali PDFs starting at ₹30.", "pdf", "Bengali"),
    "/pdf-to-gujarati": ("Translate Scanned PDF to Gujarati Online — UltraSizePDF", "Translate large scanned PDF books into clean Gujarati PDFs starting at ₹30.", "pdf", "Gujarati"),
    "/image-to-text": ("Image to Text (OCR) Online — All 22 Indian Languages | UltraSizePDF", "Extract or translate text from photos and screenshots in English and all 22 Indian languages.", "img", "English"),
    "/pdf-to-excel": ("PDF to Excel (.xlsx / .csv) Converter — UltraSizePDF", "Extract tables and financial data from PDFs cleanly into Excel (.xlsx) or CSV.", "ai", "English"),
    "/bank-statement-to-excel": ("Bank Statement PDF to Excel Converter — UltraSizePDF", "Convert scanned or digital bank statement PDFs into clean Excel (.xlsx) and CSV spreadsheets.", "ai", "English"),
    "/split-pdf": ("Free Split Large PDF Online — UltraSizePDF", "Split large 500+ page PDFs by page range for free with no signup.", "tools", "English"),
    "/merge-pdf": ("Free Merge PDF Files Online — UltraSizePDF", "Combine multiple PDF files into one document for free with no signup.", "tools", "English"),
    "/compress-pdf": ("Free Compress Large PDF Online — UltraSizePDF", "Reduce large PDF file size cleanly for sharing on WhatsApp and email — 100% free.", "tools", "English"),
    "/image-to-pdf": ("Free Image to PDF Converter Online — UltraSizePDF", "Combine PNG, JPG, and WebP images into a single PDF for free.", "tools", "English"),
    "/pdf-to-jpg": ("Free PDF to JPG Converter Online — UltraSizePDF", "Convert every page of a PDF into high-quality JPG images (ZIP) for free.", "tools", "English"),
    "/compress-image": ("Free Compress Image to Exact KB / MB Online (20KB, 50KB, 100KB, 300KB) — UltraSizePDF", "Compress JPG, PNG, and WebP images under 20KB, 50KB, 100KB, 200KB, 300KB or any custom size for government exams, SSC, UPSC, and college forms — 100% free.", "tools", "English"),
    "/compress-image-to-50kb": ("Compress Image to 50KB Online Free (Passport Photo / Govt Forms) — UltraSizePDF", "Shrink passport photos and documents under 50KB instantly for SSC, UPSC, IBPS, and college applications.", "tools", "English"),
    "/compress-image-to-100kb": ("Compress Image to 100KB Online Free — UltraSizePDF", "Reduce image size under 100KB without losing clarity for online forms and job applications.", "tools", "English"),
    "/compress-image-to-200kb": ("Compress Image to 200KB Online Free — UltraSizePDF", "Compress photos and scanned documents under 200KB cleanly for free.", "tools", "English"),
    "/pdf-to-video": ("Free PDF to Video Maker Online (Reels, Shorts & Slides) — UltraSizePDF", "Convert any PDF into animated slide videos with copyright-free music and a local offline timeline editor — 100% free on UltraSizePDF.", "video", "English"),
    "/text-to-video": ("Free PDF & Text to Video Maker Online — UltraSizePDF", "Turn PDFs or text into animated slide videos for YouTube Shorts, Instagram Reels, and WhatsApp Status — 100% free.", "video", "English"),
}


def _render_seo_index(path: str) -> HTMLResponse:
    index_file = STATIC_DIR / "index.html"
    if not index_file.exists():
        return HTMLResponse("<h1>UI not found</h1>", status_code=500)
    html_text = index_file.read_text(encoding="utf-8")
    if path in SEO_ROUTES:
        title, desc, default_tab, default_lang = SEO_ROUTES[path]
        html_text = html_text.replace(
            "<title>UltraSizePDF — Translate Large Scanned PDF Books (100–1,000+ Pages) &amp; Image to Text</title>",
            f"<title>{title}</title>",
        )
        html_text = html_text.replace(
            '<link rel="canonical" href="https://ultrasizepdf.com/" />',
            f'<link rel="canonical" href="https://ultrasizepdf.com{path}" />',
        )
        html_text = html_text.replace(
            "window.__SEO_INIT__ = {};",
            f'window.__SEO_INIT__ = {{"tab": "{default_tab}", "lang": "{default_lang}"}};',
        )
    return HTMLResponse(html_text)


@app.get("/", response_class=HTMLResponse)
def index():
    return _render_seo_index("/")


for _seo_path in SEO_ROUTES:
    def _make_handler(p: str):
        def _handler():
            return _render_seo_index(p)
        return _handler
    app.add_api_route(_seo_path, _make_handler(_seo_path), methods=["GET"], response_class=HTMLResponse)


@app.get("/robots.txt", response_class=PlainTextResponse)
def robots_txt():
    return "User-agent: *\nAllow: /\nSitemap: https://ultrasizepdf.com/sitemap.xml\n"


@app.get("/sw.js")
def service_worker():
    sw = STATIC_DIR / "sw.js"
    if not sw.exists():
        raise HTTPException(status_code=404, detail="Service worker not found")
    return FileResponse(str(sw), media_type="application/javascript")


@app.get("/sitemap.xml")
def sitemap_xml():
    urls = ["/", "/about", "/contact", "/privacy", "/terms"] + list(SEO_ROUTES.keys())
    items = "\n".join(
        f"  <url><loc>https://ultrasizepdf.com{u}</loc></url>" for u in urls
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
    }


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


@app.post("/api/jobs/{job_id}/pay")
def init_phonepe_payment(job_id: str, request: Request):
    state = _load_job(job_id)
    if not is_phonepe_configured():
        return {"payment_required": False, "job_id": job_id}

    merchant_order_id = f"USP_{job_id}_{uuid.uuid4().hex[:6].upper()}"
    base = str(request.base_url).rstrip("/")
    redirect_url = f"{base}/payment/callback?job_id={job_id}"
    try:
        resp = create_phonepe_payment(
            merchant_order_id=merchant_order_id,
            amount_inr=state.get("amount_inr", 30),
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
    state = _load_job(job_id)
    order_id = state.get("merchant_order_id")
    if not order_id:
        return RedirectResponse(url=f"/?job_id={job_id}&payment=missing")
    try:
        status_data = check_phonepe_status(order_id)
        pg_state = (status_data.get("state") or "").upper()
        if pg_state == "COMPLETED":
            state["paid"] = True
            _save_job(job_id, state)
            _append_log(job_id, f"PhonePe payment verified ({order_id}). Starting conversion...")
            run_job(job_id)
            return RedirectResponse(url=f"/?job_id={job_id}&payment=success")
        return RedirectResponse(url=f"/?job_id={job_id}&payment={pg_state.lower() or 'failed'}")
    except Exception as exc:
        _append_log(job_id, f"Payment verification error: {exc}")
        return RedirectResponse(url=f"/?job_id={job_id}&payment=error")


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



