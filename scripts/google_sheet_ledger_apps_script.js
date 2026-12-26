/**
 * UltraSizePDF Live Payment Reconciliation Ledger — Google Apps Script
 *
 * Setup (takes 60 seconds, ₹0/month):
 * 1. Create a new Google Sheet named "UltraSizePDF Payment Ledger".
 * 2. In row 1, add headers:
 *    Timestamp (IST) | Date | Merchant Order ID | PhonePe Order ID | PhonePe Txn ID | Payment Mode | Tool | Tier | Units | Amount (INR) | Source
 * 3. Click Extensions -> Apps Script, delete any default code, paste this script.
 * 4. Change SHARED_SECRET below to any random secret password (same as LEDGER_WEBHOOK_SECRET in DigitalOcean).
 * 5. Click Deploy -> New deployment -> Web app:
 *      - Execute as: Me
 *      - Who has access: Anyone
 *    Click Deploy and copy the Web App URL (https://script.google.com/macros/s/.../exec).
 * 6. Add LEDGER_WEBHOOK_URL and LEDGER_WEBHOOK_SECRET in DigitalOcean Environment Variables.
 */

const SHARED_SECRET = "CHANGE_ME_TO_A_STRONG_SECRET";

function doPost(e) {
  try {
    const body = JSON.parse(e.postData.contents || "{}");
    if (SHARED_SECRET && body.secret !== SHARED_SECRET) {
      return ContentService.createTextOutput(JSON.stringify({ ok: false, error: "unauthorized" }))
        .setMimeType(ContentService.MimeType.JSON);
    }
    const r = body.row || {};
    const sheet = SpreadsheetApp.getActiveSpreadsheet().getSheets()[0];
    if (sheet.getLastRow() === 0) {
      sheet.appendRow([
        "Timestamp (IST)", "Date", "Merchant Order ID", "PhonePe Order ID",
        "PhonePe Txn ID", "Payment Mode", "Tool", "Tier", "Units", "Amount (INR)", "Source"
      ]);
    }
    // Deduplicate by Merchant Order ID (column C)
    const lastRow = sheet.getLastRow();
    if (lastRow > 1 && r.merchant_order_id) {
      const existing = sheet.getRange(2, 3, lastRow - 1, 1).getValues().flat();
      if (existing.indexOf(r.merchant_order_id) !== -1) {
        return ContentService.createTextOutput(JSON.stringify({ ok: true, duplicate: true }))
          .setMimeType(ContentService.MimeType.JSON);
      }
    }
    sheet.appendRow([
      r.timestamp_ist || "",
      r.date_ist || "",
      r.merchant_order_id || "",
      r.phonepe_order_id || "",
      r.phonepe_transaction_id || "",
      r.payment_mode || "",
      r.tool_type || "",
      r.tier || "",
      r.units || 1,
      Number(r.amount_inr || 0),
      r.source || "callback"
    ]);
    return ContentService.createTextOutput(JSON.stringify({ ok: true }))
      .setMimeType(ContentService.MimeType.JSON);
  } catch (err) {
    return ContentService.createTextOutput(JSON.stringify({ ok: false, error: String(err) }))
      .setMimeType(ContentService.MimeType.JSON);
  }
}
