#!/usr/bin/env python3
"""
Mobile-first Lead-Generation Web App
------------------------------------
FastAPI + Jinja2. Bilingual Kerala property registration checklist
with duty calculator, lead-capture, and Razorpay payment hooks.
"""
from __future__ import annotations
import os
import sys
from pathlib import Path

from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from workflows.kerala.duty_calculator import calculate_kerala_duty
from workflows.kerala.land_classification import check_land_classification
from workflows.kerala.village_records import check_village_records
from services.lead_router import capture_lead, list_service_tiers
from services.payments import create_order, verify_payment

app = FastAPI(title="Indian Registration Checklist – Kerala", version="1.1.0")
templates = Jinja2Templates(directory=str(Path(__file__).parent / "templates"))
static_dir = Path(__file__).parent / "static"
static_dir.mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

BASE_PARQUET = ROOT / "data" / "indian_registration_act.parquet"
STATE_PARQUET = ROOT / "data" / "state_workflows_master.parquet"

KERALA_DISTRICTS = [
    "Thiruvananthapuram", "Kollam", "Pathanamthitta", "Alappuzha", "Kottayam",
    "Idukki", "Ernakulam", "Thrissur", "Palakkad", "Malappuram",
    "Kozhikode", "Wayanad", "Kannur", "Kasaragod",
]


def load_state_docs(land_type: str = "all") -> list[dict]:
    if not STATE_PARQUET.exists():
        return []
    df = pd.read_parquet(STATE_PARQUET)
    df = df[df.state_code == "KL"]
    if land_type and land_type != "all":
        mask = df.land_types.apply(
            lambda x: land_type in str(x).split(",") or str(x) == "all"
        )
        df = df[mask]
    df = df.sort_values("sort_order")
    return df.to_dict(orient="records")


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {
        "request": request,
        "districts": KERALA_DISTRICTS,
        "service_tiers": list_service_tiers(),
    })


@app.post("/checklist", response_class=HTMLResponse)
async def checklist(
    request: Request,
    district: str = Form(...),
    land_type: str = Form("dryland"),
    consideration_value: float = Form(0),
    fair_value: float = Form(0),
):
    docs = load_state_docs(land_type)
    duty = None
    if consideration_value > 0:
        duty = calculate_kerala_duty(
            consideration_value=consideration_value,
            fair_value=fair_value or None,
            land_type=land_type,
        ).as_dict()
    land_check = check_land_classification(land_type=land_type).as_dict()
    village = [r.as_dict() for r in check_village_records()]

    return templates.TemplateResponse("checklist.html", {
        "request": request,
        "district": district,
        "land_type": land_type,
        "docs": docs,
        "duty": duty,
        "land_check": land_check,
        "village": village,
        "consideration_value": consideration_value,
        "fair_value": fair_value,
    })


@app.post("/lead")
async def submit_lead(
    request: Request,
    name: str = Form(...),
    whatsapp: str = Form(...),
    nri_status: str = Form("resident"),
    timeline: str = Form(""),
    district: str = Form(""),
    land_type: str = Form(""),
    property_value: float = Form(0),
    service_tier: str = Form("tier1"),
):
    lead = capture_lead(
        name=name, whatsapp=whatsapp, nri_status=nri_status, timeline=timeline,
        district=district, land_type=land_type, property_value=property_value,
        service_tier=service_tier,
    )
    return templates.TemplateResponse("lead_thanks.html", {
        "request": request, "lead": lead, "service_tiers": list_service_tiers(),
    })


@app.get("/services", response_class=HTMLResponse)
async def services_page(request: Request):
    return templates.TemplateResponse("services.html", {
        "request": request, "tiers": list_service_tiers(), "districts": KERALA_DISTRICTS,
    })


@app.get("/api/duty")
async def api_duty(consideration_value: float, fair_value: float = 0, land_type: str = "dryland"):
    try:
        return calculate_kerala_duty(consideration_value, fair_value or None, land_type).as_dict()
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.post("/api/create-order")
async def api_create_order(
    tier_id: str = Form(...),
    name: str = Form(...),
    whatsapp: str = Form(...),
    email: str = Form(""),
    district: str = Form(""),
    nri_status: str = Form("resident"),
):
    """Create Razorpay (or demo) order and return checkout payload."""
    lead = capture_lead(
        name=name, whatsapp=whatsapp, nri_status=nri_status,
        timeline="paid", district=district, service_tier=tier_id,
    )
    try:
        order = create_order(
            tier_id=tier_id,
            customer_name=name,
            customer_phone=whatsapp,
            customer_email=email,
            lead_id=lead["id"],
            notes={"district": district, "nri_status": nri_status},
        )
    except ValueError as e:
        raise HTTPException(400, str(e))
    return {
        **order,
        "lead_id": lead["id"],
        "customer_name": name,
        "customer_phone": whatsapp,
        "customer_email": email,
    }


@app.get("/pay/demo/{order_id}", response_class=HTMLResponse)
async def pay_demo(request: Request, order_id: str):
    """Demo checkout — simulates payment when Razorpay keys are not set."""
    return templates.TemplateResponse("pay_demo.html", {
        "request": request, "order_id": order_id,
    })


@app.post("/api/verify-payment")
async def api_verify_payment(
    razorpay_order_id: str = Form(...),
    razorpay_payment_id: str = Form(""),
    razorpay_signature: str = Form(""),
):
    ok = verify_payment(razorpay_order_id, razorpay_payment_id, razorpay_signature)
    if not ok:
        raise HTTPException(400, "Payment verification failed")
    return {"status": "paid", "order_id": razorpay_order_id, "payment_id": razorpay_payment_id}


@app.get("/payment/success", response_class=HTMLResponse)
async def payment_success(request: Request, order_id: str = "", payment_id: str = ""):
    return templates.TemplateResponse("payment_success.html", {
        "request": request, "order_id": order_id, "payment_id": payment_id,
    })


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "base_parquet": BASE_PARQUET.exists(),
        "state_parquet": STATE_PARQUET.exists(),
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("WEB_PORT", 8000)))
