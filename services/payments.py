"""
Razorpay payment integration for service tiers.
----------------------------------------------
Supports:
  - Order creation (Checkout)
  - Payment verification (signature)
  - Demo / test mode when keys are missing

Env:
  RAZORPAY_KEY_ID
  RAZORPAY_KEY_SECRET
  RAZORPAY_WEBHOOK_SECRET   (optional)
  APP_BASE_URL              (e.g. https://yourdomain.com)
"""
from __future__ import annotations
import hashlib
import hmac
import json
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
ORDERS_FILE = ROOT / "data" / "orders.jsonl"

RAZORPAY_KEY_ID = os.environ.get("RAZORPAY_KEY_ID", "")
RAZORPAY_KEY_SECRET = os.environ.get("RAZORPAY_KEY_SECRET", "")
APP_BASE_URL = os.environ.get("APP_BASE_URL", "http://localhost:8000")

DEMO_MODE = not (RAZORPAY_KEY_ID and RAZORPAY_KEY_SECRET)

TIER_PRICES_PAISE = {
    "tier1": 2999_00,
    "tier2": 9999_00,
    "tier3": 25000_00,
}

TIER_NAMES = {
    "tier1": "Online EC & Thandaper Document Audit",
    "tier2": "Complete Sale Deed Drafting & PEARL Portal Filing",
    "tier3": "End-to-End NRI / High-Value SRO Liaison",
}


def _append_order(record: dict) -> None:
    ORDERS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(ORDERS_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def create_order(
    tier_id: str,
    customer_name: str,
    customer_phone: str,
    customer_email: str = "",
    lead_id: str = "",
    notes: dict | None = None,
) -> dict[str, Any]:
    if tier_id not in TIER_PRICES_PAISE:
        raise ValueError(f"Unknown tier: {tier_id}")

    amount = TIER_PRICES_PAISE[tier_id]
    receipt = f"rcpt_{uuid.uuid4().hex[:12]}"

    if DEMO_MODE:
        order_id = f"order_demo_{uuid.uuid4().hex[:14]}"
        record = {
            "id": order_id,
            "tier_id": tier_id,
            "amount": amount,
            "currency": "INR",
            "customer_name": customer_name,
            "customer_phone": customer_phone,
            "customer_email": customer_email,
            "lead_id": lead_id,
            "status": "created",
            "demo": True,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "notes": notes or {},
        }
        _append_order(record)
        return {
            "order_id": order_id,
            "amount": amount,
            "currency": "INR",
            "key_id": "rzp_test_demo",
            "demo": True,
            "receipt": receipt,
            "tier_name": TIER_NAMES[tier_id],
            "checkout_url": f"{APP_BASE_URL}/pay/demo/{order_id}",
        }

    import razorpay
    client = razorpay.Client(auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET))
    order = client.order.create({
        "amount": amount,
        "currency": "INR",
        "receipt": receipt,
        "notes": {
            "tier_id": tier_id,
            "customer_name": customer_name,
            "customer_phone": customer_phone,
            "lead_id": lead_id,
            **(notes or {}),
        },
    })
    record = {
        "id": order["id"],
        "tier_id": tier_id,
        "amount": amount,
        "currency": "INR",
        "customer_name": customer_name,
        "customer_phone": customer_phone,
        "customer_email": customer_email,
        "lead_id": lead_id,
        "status": "created",
        "demo": False,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "razorpay_order": order,
    }
    _append_order(record)
    return {
        "order_id": order["id"],
        "amount": amount,
        "currency": "INR",
        "key_id": RAZORPAY_KEY_ID,
        "demo": False,
        "receipt": receipt,
        "tier_name": TIER_NAMES[tier_id],
    }


def verify_payment(
    razorpay_order_id: str,
    razorpay_payment_id: str,
    razorpay_signature: str,
) -> bool:
    if razorpay_order_id.startswith("order_demo_"):
        _mark_paid(razorpay_order_id, razorpay_payment_id or "pay_demo", demo=True)
        return True

    if not RAZORPAY_KEY_SECRET:
        return False

    body = f"{razorpay_order_id}|{razorpay_payment_id}".encode()
    expected = hmac.new(
        RAZORPAY_KEY_SECRET.encode(),
        body,
        hashlib.sha256,
    ).hexdigest()
    ok = hmac.compare_digest(expected, razorpay_signature)
    if ok:
        _mark_paid(razorpay_order_id, razorpay_payment_id, demo=False)
    return ok


def _mark_paid(order_id: str, payment_id: str, demo: bool = False) -> None:
    record = {
        "id": order_id,
        "payment_id": payment_id,
        "status": "paid",
        "demo": demo,
        "paid_at": datetime.now(timezone.utc).isoformat(),
    }
    _append_order(record)


def get_tier_price_display(tier_id: str) -> str:
    paise = TIER_PRICES_PAISE.get(tier_id, 0)
    return f"₹{paise // 100:,}"
