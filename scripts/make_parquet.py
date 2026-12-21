import pandas as pd

# columns: id, category, document, applies_to, original_required, notes
rows = [
    # Ownership and title
    ("Ownership and title", "Original title deed (seller's purchase deed)", "All sales", True,
     "Shows how the seller acquired the property; original, not a photocopy"),
    ("Ownership and title", "Earlier chain of deeds (sale, gift, partition, inheritance)", "All sales", False,
     "Needed to trace title back through previous owners"),
    ("Ownership and title", "Allotment or lease documents", "Development authority or leasehold property", True,
     "Where the seller got the property by allotment or lease"),
    ("Ownership and title", "Mutation and revenue or municipal records", "All sales", False,
     "Khata, patta, record of rights or equivalent, depending on state"),
    ("Ownership and title", "Encumbrance certificate", "All sales", True,
     "Shows no loans or legal dues registered against the property"),
    ("Ownership and title", "Possession certificate", "State-specific", False,
     "Required in some states, not all"),

    # Tax and dues
    ("Tax and dues", "Property tax receipts and no-dues proof", "All sales", False,
     "Latest paid receipts"),
    ("Tax and dues", "Recent utility bills (electricity, water)", "All sales", False,
     "Also helps confirm no pending dues"),
    ("Tax and dues", "Society or maintenance no-dues certificate", "Flats and apartments", False,
     "Issued by the housing society or association"),

    # Approvals
    ("Approvals", "Approved building plan", "Flats and new construction", False,
     "Sanctioned by the local authority"),
    ("Approvals", "Completion or occupancy certificate", "Flats and new construction", True,
     "Confirms the building was built as per approved plan"),
    ("Approvals", "NOC from society or builder", "Flats and apartments", True,
     "No-objection to the transfer"),
    ("Approvals", "Loan closure letter and release of original documents", "Property previously mortgaged", True,
     "From the bank or lender"),

    # Identity and authorisation
    ("Identity and authorisation", "Seller identity proof (Aadhaar, passport or similar)", "All sales", True,
     "Government-issued photo ID; seller attends in person"),
    ("Identity and authorisation", "Seller PAN card", "All sales", True,
     "Or Form 60 if no PAN"),
    ("Identity and authorisation", "Seller passport-size photographs", "All sales", False,
     "Usually required by the sub-registrar office"),
    ("Identity and authorisation", "Registered Power of Attorney", "If someone signs for the seller", True,
     "Attorney's identity proof is also needed"),
    ("Identity and authorisation", "Legal heir or succession documents", "Inherited property", True,
     "Will, succession or legal heir certificate"),
    ("Identity and authorisation", "Consent of co-owners (and spouse where applicable)", "Jointly owned property", False,
     "All co-owners must sign the deed"),

    # Registration day
    ("Registration day", "Two witnesses with identity proof", "All sales", True,
     "Both sign the deed with seller and buyer"),
    ("Registration day", "Stamped sale deed", "All sales", True,
     "Drafted on stamp paper or e-stamped; stamp duty is normally paid by the buyer"),
]

df = pd.DataFrame(
    rows,
    columns=["category", "document", "applies_to", "original_required", "notes"],
)
df.insert(0, "id", range(1, len(df) + 1))
df["id"] = df["id"].astype("int32")
df["original_required"] = df["original_required"].astype(bool)
for c in ["category", "document", "applies_to", "notes"]:
    df[c] = df[c].astype("string")

out = "data/seller_documents_sale_deed_registration.parquet"
df.to_parquet(out, index=False, compression="snappy", engine="pyarrow")

# verify round trip
back = pd.read_parquet(out)
print(back.dtypes)
print(len(back), "rows")
print(back[["id", "category", "document"]].to_string(index=False))
assert back.equals(df)
print("round trip OK")
