#!/usr/bin/env python3
"""
Build the hierarchical parent dataset: state_workflows_master.parquet

Links state-specific requirements to the central indian_registration_act.parquet
via state_code + document_id. Kerala (KL) is the complete flagship reference.
"""
import pandas as pd
from pathlib import Path

KERALA_ROWS = [
    {
        "state_code": "KL", "document_id": 0,
        "local_name": "Thandaper Certificate", "local_name_ml": "തണ്ടപ്പേർ സർട്ടിഫിക്കറ്റ്",
        "category": "Village Office Records", "applies_to": "All sales", "land_types": "all",
        "original_required": True, "is_mandatory": True, "source_office": "Village Office",
        "pearl_field": "thandaper_no",
        "notes": "Primary ownership record maintained at Village Office. Mandatory for PEARL filing.",
        "sort_order": 10,
    },
    {
        "state_code": "KL", "document_id": 6,
        "local_name": "Possession Certificate", "local_name_ml": "കൈവശ സർട്ടിഫിക്കറ്റ്",
        "category": "Village Office Records", "applies_to": "All sales", "land_types": "all",
        "original_required": True, "is_mandatory": True, "source_office": "Village Office",
        "pearl_field": "possession_cert_no",
        "notes": "Confirms physical possession. Required by SRO in Kerala.",
        "sort_order": 20,
    },
    {
        "state_code": "KL", "document_id": 0,
        "local_name": "Location Sketch", "local_name_ml": "ലൊക്കേഷൻ സ്കെച്ച്",
        "category": "Village Office Records", "applies_to": "All sales", "land_types": "all",
        "original_required": True, "is_mandatory": True, "source_office": "Village Office / Survey",
        "pearl_field": "location_sketch",
        "notes": "Survey sketch showing boundaries and neighbouring properties.",
        "sort_order": 30,
    },
    {
        "state_code": "KL", "document_id": 2,
        "local_name": "Prior Deeds (Munnadharam)", "local_name_ml": "മുൻ ആധാരം",
        "category": "Ownership and title", "applies_to": "All sales", "land_types": "all",
        "original_required": False, "is_mandatory": True, "source_office": "SRO / Seller",
        "pearl_field": "prior_deed_nos",
        "notes": "Chain of previous title deeds (sale, gift, partition, inheritance).",
        "sort_order": 40,
    },
    {
        "state_code": "KL", "document_id": 5,
        "local_name": "Encumbrance Certificate (EC)", "local_name_ml": "ബാധ്യതാ സർട്ടിഫിക്കറ്റ്",
        "category": "Ownership and title", "applies_to": "All sales", "land_types": "all",
        "original_required": True, "is_mandatory": True, "source_office": "SRO",
        "pearl_field": "ec_no",
        "notes": "Shows registered encumbrances for the search period. Obtain from SRO.",
        "sort_order": 50,
    },
    {
        "state_code": "KL", "document_id": 0,
        "local_name": "Basic Tax Receipt (BTR)", "local_name_ml": "അടിസ്ഥാന നികുതി രസീത്",
        "category": "Tax and dues", "applies_to": "All sales", "land_types": "all",
        "original_required": False, "is_mandatory": True, "source_office": "Village Office",
        "pearl_field": "btr_no",
        "notes": "Latest basic land tax receipt. Confirms no arrears.",
        "sort_order": 60,
    },
    {
        "state_code": "KL", "document_id": 0,
        "local_name": "Paddy Land / Wetland Conversion Order", "local_name_ml": "നിലം / വയൽ ഭൂമി പരിവർത്തന ഉത്തരവ്",
        "category": "Land Classification", "applies_to": "Converted / Paddy land",
        "land_types": "wetland,converted",
        "original_required": True, "is_mandatory": True, "source_office": "Revenue / RDO",
        "pearl_field": "conversion_order_no",
        "notes": "Mandatory under Paddy Land Act 2008 for converted wetland / notified paddy land.",
        "sort_order": 70,
    },
    {
        "state_code": "KL", "document_id": 0,
        "local_name": "Nilam / Purayidam Classification Certificate",
        "local_name_ml": "നിലം / പുരയിടം വർഗീകരണ സർട്ടിഫിക്കറ്റ്",
        "category": "Land Classification", "applies_to": "All sales", "land_types": "all",
        "original_required": False, "is_mandatory": False, "source_office": "Village Office",
        "pearl_field": "classification_cert",
        "notes": "Confirms land type classification. Strongly recommended for wetland / converted parcels.",
        "sort_order": 80,
    },
    {
        "state_code": "KL", "document_id": 21,
        "local_name": "Stamped Sale Deed", "local_name_ml": "മുദ്രപത്രത്തിലെ ആധാരം",
        "category": "Registration day", "applies_to": "All sales", "land_types": "all",
        "original_required": True, "is_mandatory": True, "source_office": "SRO",
        "pearl_field": "sale_deed",
        "notes": "Drafted on stamp paper or e-stamped. Stamp duty normally paid by buyer.",
        "sort_order": 90,
    },
    {
        "state_code": "KL", "document_id": 20,
        "local_name": "Two Witnesses with ID", "local_name_ml": "തിരിച്ചറിയൽ രേഖയോടെ രണ്ട് സാക്ഷികൾ",
        "category": "Registration day", "applies_to": "All sales", "land_types": "all",
        "original_required": True, "is_mandatory": True, "source_office": "SRO",
        "pearl_field": "witness_ids",
        "notes": "Both witnesses must appear with government photo ID.",
        "sort_order": 100,
    },
    {
        "state_code": "KL", "document_id": 14,
        "local_name": "Seller Aadhaar / Passport", "local_name_ml": "വിൽപ്പനക്കാരന്റെ ആധാർ / പാസ്പോർട്ട്",
        "category": "Identity and authorisation", "applies_to": "All sales", "land_types": "all",
        "original_required": True, "is_mandatory": True, "source_office": "Seller",
        "pearl_field": "seller_id_proof",
        "notes": "Government photo ID. Seller must attend in person (or via registered PoA).",
        "sort_order": 110,
    },
    {
        "state_code": "KL", "document_id": 15,
        "local_name": "Seller PAN", "local_name_ml": "വിൽപ്പനക്കാരന്റെ പാൻ",
        "category": "Identity and authorisation", "applies_to": "All sales", "land_types": "all",
        "original_required": True, "is_mandatory": True, "source_office": "Seller",
        "pearl_field": "seller_pan",
        "notes": "PAN or Form 60.",
        "sort_order": 120,
    },
]

def build():
    df = pd.DataFrame(KERALA_ROWS)
    df["document_id"] = df["document_id"].astype("int32")
    df["original_required"] = df["original_required"].astype(bool)
    df["is_mandatory"] = df["is_mandatory"].astype(bool)
    df["sort_order"] = df["sort_order"].astype("int32")
    for c in ["state_code", "local_name", "local_name_ml", "category", "applies_to",
              "land_types", "source_office", "pearl_field", "notes"]:
        df[c] = df[c].astype("string")

    out = Path(__file__).resolve().parent.parent / "data" / "state_workflows_master.parquet"
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(out, index=False, compression="snappy", engine="pyarrow")
    print(f"Wrote {len(df)} Kerala rows → {out}")
    print("Schema ready for additional states (KA, TN, MH, …) via same columns.")
    return df

if __name__ == "__main__":
    build()
