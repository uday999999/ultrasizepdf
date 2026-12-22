import json
import os
import shutil
import threading
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from pages import router as pages_router
from pipeline import (
    build_html_and_pdf,
    build_translation_prompt,
    find_chrome,
    inspect_pdf,
    ocr_and_translate_chunk,
    ocr_image,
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

# In-memory job runner controls
_stop_events: dict[str, threading.Event] = {}
_running_threads: dict[str, threading.Thread] = {}
_state_lock = threading.Lock()


def _job_state_path(job_id: str) -> Path:
    return JOBS_DIR / job_id / "state.json"


def _load_job(job_id: str) -> dict:
    p = _job_state_path(job_id)
    if not p.exists():
        raise HTTPException(status_code=404, detail="Job not found")
    return json.loads(p.read_text(encoding="utf-8"))


def _save_job(job_id: str, state: dict) -> None:
    with _state_lock:
        p = _job_state_path(job_id)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")


def _append_log(job_id: str, message: str) -> None:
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


@app.get("/", response_class=HTMLResponse)
def index():
    index_file = STATIC_DIR / "index.html"
    if not index_file.exists():
        return HTMLResponse("<h1>UI not found</h1>", status_code=500)
    return HTMLResponse(index_file.read_text(encoding="utf-8"))


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "chrome_available": bool(find_chrome()),
        "has_env_api_key": bool(os.environ.get("GEMINI_API_KEY")),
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

    state = {
        "job_id": job_id,
        "created_at": datetime.now().isoformat(),
        "status": "created",
        "stage": "idle",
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

        # Stage 2: OCR + Translate
        for chunk in chunks:
            if stop_event.is_set():
                state = _load_job(job_id)
                state["status"] = "paused"
                state["stage"] = "paused"
                _save_job(job_id, state)
                _append_log(job_id, "Paused by user. You can resume anytime.")
                return

            bnum = chunk["batch_num"]
            batch_md_path = batches_dir / f"batch_{bnum:04d}.md"

            if batch_md_path.exists() and batch_md_path.read_text(encoding="utf-8").strip():
                _append_log(job_id, f"Batch {bnum}/{len(chunks)} (pages {chunk['start_page']}–{chunk['end_page']}) already done — skipping.")
            else:
                _append_log(
                    job_id,
                    f"OCR + Translating batch {bnum}/{len(chunks)} (pages {chunk['start_page']}–{chunk['end_page']}) with {state['model']}...",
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
                _append_log(job_id, f"Completed batch {bnum}/{len(chunks)}.")

            done_count = len(list(batches_dir.glob("batch_*.md")))
            state = _load_job(job_id)
            state["completed_batches"] = done_count
            _save_job(job_id, state)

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


@app.post("/api/jobs/{job_id}/run")
def run_job(job_id: str, req: Optional[RunJobRequest] = None):
    _load_job(job_id)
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
    file: UploadFile = File(...),
    mode: str = Form("extract"),
    target_language: str = Form("Telugu"),
    model: str = Form("gemini-4-hydrogen"),
    custom_instructions: str = Form(""),
    api_key: str = Form(""),
):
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

