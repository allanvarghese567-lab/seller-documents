"""
Kerala Land Classification Compliance Checker
---------------------------------------------
Handles Wetland (Nilam) vs Dry Land (Purayidam) vs Converted land
under the Kerala Conservation of Paddy Land and Wetland Act, 2008,
plus CRZ / NDZ / ESZ buffer-zone diligence flags.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Literal

LandType = Literal["wetland", "dryland", "converted", "unknown"]


@dataclass
class ClassificationResult:
    land_type: LandType
    is_compliant: bool
    required_documents: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    blocking_issues: list[str] = field(default_factory=list)

    def as_dict(self) -> dict:
        return {
            "land_type": self.land_type,
            "is_compliant": self.is_compliant,
            "required_documents": self.required_documents,
            "warnings": self.warnings,
            "blocking_issues": self.blocking_issues,
        }


def check_land_classification(
    land_type: LandType,
    has_conversion_order: bool = False,
    has_classification_certificate: bool = False,
    is_paddy_land_notified: bool = False,
    near_crz: bool = False,
    near_esz_or_forest: bool = False,
    has_crz_clearance: bool = False,
    has_databank_certificate: bool = False,
) -> ClassificationResult:
    required: list[str] = []
    warnings: list[str] = []
    blocking: list[str] = []

    if land_type == "wetland":
        required.append("Nilam / Wetland Classification Certificate")
        required.append("Basic Tax Receipt (BTR)")
        if is_paddy_land_notified:
            warnings.append(
                "Land appears in Paddy Land / Wetland data bank. "
                "Sale for non-agricultural use may be restricted."
            )
            if not has_conversion_order:
                blocking.append(
                    "Conversion Order under Paddy Land Act 2008 is required "
                    "before change of use or certain transfers."
                )
    elif land_type == "converted":
        required.append("Paddy Land / Wetland Conversion Order")
        required.append("Nilam / Purayidam Classification Certificate")
        if not has_conversion_order:
            blocking.append(
                "Converted land without a valid Conversion Order cannot be "
                "registered for the intended use."
            )
    elif land_type == "dryland":
        required.append("Purayidam Classification Certificate (recommended)")
    else:
        warnings.append("Land type unknown – request Village Office classification certificate.")
        required.append("Nilam / Purayidam Classification Certificate")

    if not has_classification_certificate and land_type in ("wetland", "converted", "unknown"):
        warnings.append("Classification certificate not yet obtained from Village Office.")

    # Buffer zones (CRZ / NDZ / ESZ) – sale often allowed; use & finance restricted
    if near_crz:
        required.append("CRZ Status / CZMP Map Extract")
        warnings.append(
            "Plot may fall under Coastal Regulation Zone (CRZ Notification 2019). "
            "Verify survey number on approved CZMP maps. NDZ and mangrove buffers restrict construction."
        )
        if not has_crz_clearance:
            warnings.append(
                "No CRZ / KCZMA clearance on file. Obtain KCZMA recommendation via Parivesh "
                "before construction or change of use in regulated CRZ areas."
            )
    if near_esz_or_forest:
        required.append("Eco-Sensitive Zone (ESZ) / Forest Buffer Check")
        warnings.append(
            "Plot may be near notified ESZ, sanctuary, or reserved forest. "
            "Confirm boundary status with Forest Dept / Village Office; ESZ rules can limit commercial use."
        )
    if land_type in ("wetland", "converted") and not has_databank_certificate:
        required.append("Paddy / Wetland Data Bank Status Certificate")
        warnings.append(
            "Obtain written confirmation whether the survey number is in the paddy/wetland data bank. "
            "Data-bank listing survives sale and affects building permits and bank loans."
        )

    is_compliant = len(blocking) == 0

    return ClassificationResult(
        land_type=land_type,
        is_compliant=is_compliant,
        required_documents=required,
        warnings=warnings,
        blocking_issues=blocking,
    )
