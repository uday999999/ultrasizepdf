import math
import os
import requests

MODEL_PRICING_INR = {
    "gemini-3.5-flash-lite": {"rate": 0.37, "min_pages": 100, "min": 37, "img_rate": 0.50, "img_min": 5},
    "gemini-4-hydrogen": {"rate": 1.12, "min_pages": 33, "min": 37, "img_rate": 1.20, "img_min": 12},
    "gemini-4-neon": {"rate": 2.17, "min_pages": 17, "min": 37, "img_rate": 2.20, "img_min": 22},
    "gemini-4-carbon": {"rate": 2.84, "min_pages": 13, "min": 37, "img_rate": 2.90, "img_min": 29},
}


def calculate_price_inr(pages: int, model: str) -> int:
    tier = MODEL_PRICING_INR.get(model, MODEL_PRICING_INR["gemini-3.5-flash-lite"])
    if pages <= tier["min_pages"]:
        return int(tier["min"])
    return int(math.ceil(pages * tier["rate"]))


def calculate_image_price_inr(num_images: int, model: str) -> int:
    tier = MODEL_PRICING_INR.get(model, MODEL_PRICING_INR["gemini-3.5-flash-lite"])
    if num_images <= 10:
        return int(tier["img_min"])
    return int(math.ceil(num_images * tier["img_rate"]))


def is_phonepe_configured() -> bool:
    return bool(
        os.environ.get("PHONEPE_CLIENT_ID", "").strip()
        and os.environ.get("PHONEPE_CLIENT_SECRET", "").strip()
    )


def _phonepe_urls() -> tuple[str, str]:
    env = os.environ.get("PHONEPE_ENV", "sandbox").strip().lower()
    if env == "production":
        return (
            "https://api.phonepe.com/apis/identity-manager/v1/oauth/token",
            "https://api.phonepe.com/apis/pg",
        )
    return (
        "https://api-preprod.phonepe.com/apis/pg-sandbox/v1/oauth/token",
        "https://api-preprod.phonepe.com/apis/pg-sandbox",
    )


def _get_oauth_token() -> str:
    auth_url, _ = _phonepe_urls()
    payload = {
        "client_id": os.environ["PHONEPE_CLIENT_ID"].strip(),
        "client_secret": os.environ["PHONEPE_CLIENT_SECRET"].strip(),
        "client_version": os.environ.get("PHONEPE_CLIENT_VERSION", "1").strip(),
        "grant_type": "client_credentials",
    }
    resp = requests.post(
        auth_url,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        data=payload,
        timeout=20,
    )
    if resp.status_code != 200:
        raise RuntimeError(f"PhonePe OAuth error ({resp.status_code}): {resp.text}")
    token = resp.json().get("access_token")
    if not token:
        raise RuntimeError("PhonePe OAuth returned no access_token.")
    return token


def create_phonepe_payment(
    merchant_order_id: str,
    amount_inr: int,
    redirect_url: str,
    message: str = "UltraSizePDF Conversion",
) -> dict:
    _, base_url = _phonepe_urls()
    token = _get_oauth_token()
    payload = {
        "merchantOrderId": merchant_order_id,
        "amount": int(amount_inr) * 100,  # paise
        "expireAfter": 1200,
        "paymentFlow": {
            "type": "PG_CHECKOUT",
            "message": message,
            "merchantUrls": {"redirectUrl": redirect_url},
        },
    }
    resp = requests.post(
        f"{base_url}/checkout/v2/pay",
        headers={
            "Content-Type": "application/json",
            "Authorization": f"O-Bearer {token}",
        },
        json=payload,
        timeout=20,
    )
    if resp.status_code != 200:
        raise RuntimeError(f"PhonePe create payment failed ({resp.status_code}): {resp.text}")
    return resp.json()


def check_phonepe_status(merchant_order_id: str) -> dict:
    _, base_url = _phonepe_urls()
    token = _get_oauth_token()
    resp = requests.get(
        f"{base_url}/checkout/v2/order/{merchant_order_id}/status",
        headers={
            "Content-Type": "application/json",
            "Authorization": f"O-Bearer {token}",
        },
        params={"details": "true"},
        timeout=20,
    )
    if resp.status_code != 200:
        raise RuntimeError(f"PhonePe status check failed ({resp.status_code}): {resp.text}")
    return resp.json()
