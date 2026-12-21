"""
Kerala Village Office Records – verification rules
--------------------------------------------------
Thandaper, Possession Certificate, Basic Tax Receipt (BTR), Location Sketch.
"""
from __future__ import annotations
from dataclasses import dataclass, field


@dataclass
class VillageRecordStatus:
    record_name: str
    is_present: bool
    is_mandatory: bool
    source_office: str
    notes: str = ""
    verification_hints: list[str] = field(default_factory=list)

    def as_dict(self) -> dict:
        return {
            "record_name": self.record_name,
            "is_present": self.is_present,
            "is_mandatory": self.is_mandatory,
            "source_office": self.source_office,
            "notes": self.notes,
            "verification_hints": self.verification_hints,
        }


MANDATORY_VILLAGE_RECORDS = [
    {
        "key": "thandaper",
        "name": "Thandaper Certificate",
        "name_ml": "തണ്ടപ്പേർ സർട്ടിഫിക്കറ്റ്",
        "source": "Village Office",
        "hints": [
            "Must match the survey number / re-survey number of the property.",
            "Check for any pending mutation or partition entries.",
        ],
    },
    {
        "key": "possession",
        "name": "Possession Certificate",
        "name_ml": "കൈവശ സർട്ടിഫിക്കറ്റ്",
        "source": "Village Office",
        "hints": [
            "Confirms physical possession by the seller.",
            "Should be recent (typically within 1 year for SRO acceptance).",
        ],
    },
    {
        "key": "btr",
        "name": "Basic Tax Receipt (BTR)",
        "name_ml": "അടിസ്ഥാന നികുതി രസീത്",
        "source": "Village Office",
        "hints": [
            "Latest receipt – no arrears should be outstanding.",
            "Name on BTR should match seller or previous title holder with proper chain.",
        ],
    },
    {
        "key": "location_sketch",
        "name": "Location Sketch",
        "name_ml": "ലൊക്കേഷൻ സ്കെച്ച്",
        "source": "Village Office / Survey",
        "hints": [
            "Boundaries and neighbouring properties must be clearly marked.",
            "Useful for PEARL portal property description fields.",
        ],
    },
]


def check_village_records(present_keys: set[str] | list[str] | None = None) -> list[VillageRecordStatus]:
    present = set(present_keys or [])
    results = []
    for rec in MANDATORY_VILLAGE_RECORDS:
        results.append(
            VillageRecordStatus(
                record_name=rec["name"],
                is_present=rec["key"] in present,
                is_mandatory=True,
                source_office=rec["source"],
                notes=rec.get("name_ml", ""),
                verification_hints=rec["hints"],
            )
        )
    return results


def missing_mandatory(present_keys: set[str] | list[str] | None = None) -> list[str]:
    return [r.record_name for r in check_village_records(present_keys) if not r.is_present]
