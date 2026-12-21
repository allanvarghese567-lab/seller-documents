"""
Kerala PEARL Portal Integration Helper
--------------------------------------
PEARL = Package for Effective Administration of Registration Laws

Builds the data payload / checklist mapping that an operator (or future
API connector) would use when submitting a token / template on the
Kerala PEARL portal. This is a sandbox mapper – no live PEARL credentials.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any


@dataclass
class PearlPayload:
    """Structured fields commonly required on PEARL for a sale deed."""
    seller_name: str = ""
    seller_id_type: str = "Aadhaar"
    seller_id_number: str = ""
    seller_pan: str = ""
    buyer_name: str = ""
    buyer_id_type: str = "Aadhaar"
    buyer_id_number: str = ""
    buyer_pan: str = ""

    district: str = ""
    sro_code: str = ""
    village: str = ""
    survey_no: str = ""
    re_survey_no: str = ""
    thandaper_no: str = ""
    land_type: str = "dryland"
    extent_are: float = 0.0
    extent_sqm: float = 0.0

    consideration_value: float = 0.0
    fair_value: float = 0.0

    has_thandaper: bool = False
    has_possession_cert: bool = False
    has_ec: bool = False
    has_btr: bool = False
    has_location_sketch: bool = False
    has_prior_deeds: bool = False
    has_conversion_order: bool = False

    notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "parties": {
                "seller": {
                    "name": self.seller_name,
                    "id_type": self.seller_id_type,
                    "id_number": self.seller_id_number,
                    "pan": self.seller_pan,
                },
                "buyer": {
                    "name": self.buyer_name,
                    "id_type": self.buyer_id_type,
                    "id_number": self.buyer_id_number,
                    "pan": self.buyer_pan,
                },
            },
            "property": {
                "district": self.district,
                "sro_code": self.sro_code,
                "village": self.village,
                "survey_no": self.survey_no,
                "re_survey_no": self.re_survey_no,
                "thandaper_no": self.thandaper_no,
                "land_type": self.land_type,
                "extent_are": self.extent_are,
                "extent_sqm": self.extent_sqm,
            },
            "valuation": {
                "consideration_value": self.consideration_value,
                "fair_value": self.fair_value,
            },
            "document_checklist": {
                "thandaper": self.has_thandaper,
                "possession_certificate": self.has_possession_cert,
                "encumbrance_certificate": self.has_ec,
                "basic_tax_receipt": self.has_btr,
                "location_sketch": self.has_location_sketch,
                "prior_deeds": self.has_prior_deeds,
                "conversion_order": self.has_conversion_order,
            },
            "notes": self.notes,
        }


def build_pearl_payload_from_checklist(
    state_docs: list[dict],
    form_data: dict[str, Any],
) -> PearlPayload:
    present = {d.get("pearl_field") for d in state_docs if d.get("is_present")}
    return PearlPayload(
        seller_name=form_data.get("seller_name", ""),
        seller_id_number=form_data.get("seller_id_number", ""),
        seller_pan=form_data.get("seller_pan", ""),
        buyer_name=form_data.get("buyer_name", ""),
        buyer_id_number=form_data.get("buyer_id_number", ""),
        buyer_pan=form_data.get("buyer_pan", ""),
        district=form_data.get("district", ""),
        sro_code=form_data.get("sro_code", ""),
        village=form_data.get("village", ""),
        survey_no=form_data.get("survey_no", ""),
        re_survey_no=form_data.get("re_survey_no", ""),
        thandaper_no=form_data.get("thandaper_no", ""),
        land_type=form_data.get("land_type", "dryland"),
        extent_are=float(form_data.get("extent_are") or 0),
        consideration_value=float(form_data.get("consideration_value") or 0),
        fair_value=float(form_data.get("fair_value") or 0),
        has_thandaper="thandaper_no" in present or form_data.get("has_thandaper", False),
        has_possession_cert="possession_cert_no" in present or form_data.get("has_possession_cert", False),
        has_ec="ec_no" in present or form_data.get("has_ec", False),
        has_btr="btr_no" in present or form_data.get("has_btr", False),
        has_location_sketch="location_sketch" in present or form_data.get("has_location_sketch", False),
        has_prior_deeds="prior_deed_nos" in present or form_data.get("has_prior_deeds", False),
        has_conversion_order="conversion_order_no" in present or form_data.get("has_conversion_order", False),
    )


def readiness_score(payload: PearlPayload) -> dict:
    """Simple readiness percentage for PEARL submission."""
    checks = [
        bool(payload.seller_name),
        bool(payload.buyer_name),
        bool(payload.district and payload.sro_code),
        bool(payload.survey_no or payload.re_survey_no or payload.thandaper_no),
        payload.has_thandaper,
        payload.has_possession_cert,
        payload.has_ec,
        payload.has_btr,
        payload.consideration_value > 0,
    ]
    score = int(100 * sum(1 for c in checks if c) / len(checks))
    return {"readiness_pct": score, "ready_for_token": score >= 80}
