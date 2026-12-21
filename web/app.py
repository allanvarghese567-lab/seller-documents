#!/usr/bin/env python3
"""
Mobile-first Lead-Generation Web App
------------------------------------
FastAPI + Jinja2 + HTMX-friendly.
Bilingual (English + Malayalam) Kerala property registration checklist
with duty calculator and lead-capture gate.
"""
from __future__ import annotations
import os
import sys
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from workflows.kerala.duty_calculator import calculate_kerala_duty
from workflows.kerala.land_classification import check_land_classification
from workflows.kerala.village_records import check_village_records, missing_mandatory
from services.lead_router import capture_lead, list_service_tiers

app = FastAPI(title="Indian Registration Checklist – Kerala", version="1.0.0")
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


@app.get("/health")
async def health():
    return {"status": "ok", "base_parquet": BASE_PARQUET.exists(), "state_parquet": STATE_PARQUET.exists()}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("WEB_PORT", 8000)))
