"""
Lead capture + high-ticket service routing
-----------------------------------------
Stores leads (JSONL for demo) and routes to partner webhooks / WhatsApp.
"""
from __future__ import annotations
import json
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
LEADS_FILE = ROOT / "data" / "leads.jsonl"
PARTNER_WEBHOOK = os.environ.get("PARTNER_WEBHOOK_URL", "")

SERVICE_TIERS = [
    {
        "id": "tier1",
        "name": "Online EC & Thandaper Document Audit",
        "name_ml": "ഓൺലൈൻ EC & തണ്ടപ്പേർ ഡോക്യുമെന്റ് ഓഡിറ്റ്",
        "price_inr": 2999,
        "description": "Remote verification of Encumbrance Certificate, Thandaper and basic title chain.",
        "sla": "48 hours",
    },
    {
        "id": "tier2",
        "name": "Complete Sale Deed Drafting & PEARL Portal Filing",
        "name_ml": "പൂർണ്ണ സെയിൽ ഡീഡ് ഡ്രാഫ്റ്റിംഗ് & PEARL ഫയലിംഗ്",
        "price_inr": 9999,
        "description": "Draft sale deed, prepare PEARL payload, guide token booking and document packing.",
        "sla": "5–7 working days",
    },
    {
        "id": "tier3",
        "name": "End-to-End NRI / High-Value SRO Liaison & Title Scrutiny",
        "name_ml": "NRI / ഹൈ-വാല്യൂ SRO ലിയാസൺ & ടൈറ്റിൽ സ്ക്രൂട്ടിനി",
        "price_inr": 25000,
        "description": "Full title diligence, SRO coordination, NRI PoA handling, registration day support.",
        "sla": "Case-by-case",
    },
]


def list_service_tiers() -> list[dict]:
    return SERVICE_TIERS


def capture_lead(
    name: str,
    whatsapp: str,
    nri_status: str = "resident",
    timeline: str = "",
    district: str = "",
    land_type: str = "",
    property_value: float = 0,
    service_tier: str = "tier1",
) -> dict[str, Any]:
    lead = {
        "id": str(uuid.uuid4()),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "name": name.strip(),
        "whatsapp": whatsapp.strip(),
        "nri_status": nri_status,
        "timeline": timeline,
        "district": district,
        "land_type": land_type,
        "property_value": property_value,
        "service_tier": service_tier,
        "status": "Lead",
        "commission_status": "pending",
    }
    LEADS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(LEADS_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(lead, ensure_ascii=False) + "\n")

    if PARTNER_WEBHOOK:
        try:
            import urllib.request
            req = urllib.request.Request(
                PARTNER_WEBHOOK,
                data=json.dumps(lead).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            urllib.request.urlopen(req, timeout=5)
        except Exception:
            pass

    return lead
