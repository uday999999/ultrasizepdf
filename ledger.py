"""Independent Payment Reconciliation Ledger for UltraSizePDF.

- Records every verified PhonePe COMPLETED payment locally (deduplicated by merchant_order_id)
- Mirrors every paid row in real time to a private Google Sheet via Apps Script webhook
  (survives DigitalOcean redeploys and Mac resets)
- Supports CSV export & summary totals for 1-to-1 reconciliation against PhonePe Settlement Reports
"""

from __future__ import annotations

import csv
import io
import json
import os
import threading
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import requests

IST = timezone(timedelta(hours=5, minutes=30))
_LEDGER_LOCK = threading.RLock()

TIER_LABELS = {
    "gemini-3.5-flash-lite": "Standard",
    "gemini-4-hydrogen": "Balanced",
    "gemini-4-neon": "Pro / Scholar",
    "gemini-4-carbon": "Ultra Precision",
}

CSV_COLUMNS = [
    "timestamp_ist",
    "date_ist",
    "merchant_order_id",
    "phonepe_order_id",
    "phonepe_transaction_id",
    "payment_mode",
    "tool_type",
    "tier",
    "units",
    "amount_inr",
    "source",
]


def _extract_phonepe_meta(pg_data: dict[str, Any] | None) -> tuple[str, str, str]:
    """Extract (phonepe_order_id, phonepe_transaction_id, payment_mode) from PhonePe status/webhook JSON."""
    if not isinstance(pg_data, dict):
        return ("", "", "")
    payload = pg_data.get("payload") if isinstance(pg_data.get("payload"), dict) else pg_data
    pg_order_id = str(payload.get("orderId") or pg_data.get("orderId") or "").strip()
    txn_id = str(payload.get("transactionId") or "").strip()
    mode = str(payload.get("paymentMode") or "").strip()
    details = payload.get("paymentDetails")
    if isinstance(details, list) and details:
        first = details[0] if isinstance(details[0], dict) else {}
        if not txn_id:
            txn_id = str(first.get("transactionId") or "").strip()
        if not mode:
            mode = str(first.get("paymentMode") or "").strip()
    return (pg_order_id, txn_id, mode)


def _post_to_google_sheet(row: dict[str, Any]) -> None:
    url = os.environ.get("LEDGER_WEBHOOK_URL", "").strip()
    if not url:
        return
    secret = os.environ.get("LEDGER_WEBHOOK_SECRET", "").strip()
    try:
        requests.post(
            url,
            json={"secret": secret, "row": row},
            timeout=15,
        )
    except Exception:
        # Never block or fail a customer's conversion if Google Sheets is slow/unreachable
        pass


def load_ledger_rows(ledger_path: Path) -> list[dict[str, Any]]:
    with _LEDGER_LOCK:
        if not ledger_path.exists():
            return []
        rows = []
        for line in ledger_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except Exception:
                pass
        return rows


def record_paid_order(
    ledger_path: Path,
    merchant_order_id: str,
    tool_type: str,
    amount_inr: int,
    model: str = "",
    units: int = 1,
    pg_data: dict[str, Any] | None = None,
    source: str = "callback",
) -> bool:
    """Record a verified COMPLETED order once (idempotent by merchant_order_id).

    Returns True if newly recorded, False if already recorded earlier.
    """
    merchant_order_id = (merchant_order_id or "").strip()
    if not merchant_order_id:
        return False

    now_ist = datetime.now(IST)
    pg_order_id, pg_txn_id, pg_mode = _extract_phonepe_meta(pg_data)

    row = {
        "timestamp_ist": now_ist.strftime("%Y-%m-%d %H:%M:%S IST"),
        "date_ist": now_ist.strftime("%Y-%m-%d"),
        "merchant_order_id": merchant_order_id,
        "phonepe_order_id": pg_order_id,
        "phonepe_transaction_id": pg_txn_id,
        "payment_mode": pg_mode or "PhonePe",
        "tool_type": tool_type,
        "tier": TIER_LABELS.get(model, model or "Standard"),
        "units": int(units),
        "amount_inr": int(amount_inr),
        "source": source,
    }

    with _LEDGER_LOCK:
        existing = load_ledger_rows(ledger_path)
        if any(r.get("merchant_order_id") == merchant_order_id for r in existing):
            return False
        ledger_path.parent.mkdir(parents=True, exist_ok=True)
        with open(ledger_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    # Mirror asynchronously to Google Sheets so it never slows down customer checkout return
    if os.environ.get("LEDGER_WEBHOOK_URL", "").strip():
        threading.Thread(target=_post_to_google_sheet, args=(row,), daemon=True).start()
    return True


def summarize_ledger(rows: list[dict[str, Any]]) -> dict[str, Any]:
    now_ist = datetime.now(IST)
    today = now_ist.strftime("%Y-%m-%d")
    month = now_ist.strftime("%Y-%m")

    today_inr = sum(int(r.get("amount_inr", 0)) for r in rows if r.get("date_ist") == today)
    today_cnt = sum(1 for r in rows if r.get("date_ist") == today)
    month_inr = sum(int(r.get("amount_inr", 0)) for r in rows if str(r.get("date_ist", "")).startswith(month))
    month_cnt = sum(1 for r in rows if str(r.get("date_ist", "")).startswith(month))
    total_inr = sum(int(r.get("amount_inr", 0)) for r in rows)

    return {
        "today_date": today,
        "today_inr": today_inr,
        "today_count": today_cnt,
        "month_label": month,
        "month_inr": month_inr,
        "month_count": month_cnt,
        "total_inr": total_inr,
        "total_count": len(rows),
        "sheet_connected": bool(os.environ.get("LEDGER_WEBHOOK_URL", "").strip()),
    }


def export_ledger_csv(rows: list[dict[str, Any]]) -> str:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=CSV_COLUMNS, extrasaction="ignore")
    writer.writeheader()
    for r in reversed(rows):
        writer.writerow(r)
    return buf.getvalue()
