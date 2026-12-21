import json
import pandas as pd

SRC = "data/seller_documents_sale_deed_registration.parquet"
df = pd.read_parquet(SRC)  # read-only: the file is never written to

ml_cat = {
    "Ownership and title": "ഉടമസ്ഥതയും ആധാരവും",
    "Tax and dues": "നികുതിയും കുടിശ്ശികയും",
    "Approvals": "അനുമതികൾ",
    "Identity and authorisation": "തിരിച്ചറിയലും അധികാരപത്രവും",
    "Registration day": "രജിസ്ട്രേഷൻ ദിവസം",
}
ml_doc = {
    1: "ആധാരത്തിന്റെ അസ്സൽ (വിൽപ്പനക്കാരൻ വാങ്ങിയ ആധാരം)",
    2: "മുൻ ആധാരങ്ങളുടെ പരമ്പര (വിൽപ്പന, ദാനം, ഭാഗപത്രം, അനന്തരാവകാശം)",
    3: "അലോട്ട്മെന്റ് / പാട്ടം രേഖകൾ",
    4: "പോക്കുവരവ്, റവന്യൂ / തദ്ദേശ സ്ഥാപന രേഖകൾ",
    5: "ബാധ്യതാ സർട്ടിഫിക്കറ്റ്",
    6: "കൈവശ സർട്ടിഫിക്കറ്റ്",
    7: "വസ്തു നികുതി രസീതുകളും കുടിശ്ശികയില്ലെന്ന രേഖയും",
    8: "സമീപകാല വൈദ്യുതി, വെള്ളം ബില്ലുകൾ",
    9: "സൊസൈറ്റി / അസോസിയേഷൻ കുടിശ്ശികയില്ലാ സർട്ടിഫിക്കറ്റ്",
    10: "അംഗീകൃത കെട്ടിട പ്ലാൻ",
    11: "പൂർത്തീകരണ / താമസയോഗ്യതാ സർട്ടിഫിക്കറ്റ്",
    12: "സൊസൈറ്റി / ബിൽഡറുടെ നിരാക്ഷേപ പത്രം (NOC)",
    13: "വായ്പ അടച്ചുതീർത്ത കത്തും അസ്സൽ രേഖകളുടെ വിടുതലും",
    14: "വിൽപ്പനക്കാരന്റെ തിരിച്ചറിയൽ രേഖ (ആധാർ, പാസ്പോർട്ട് തുടങ്ങിയവ)",
    15: "വിൽപ്പനക്കാരന്റെ പാൻ കാർഡ്",
    16: "വിൽപ്പനക്കാരന്റെ പാസ്പോർട്ട് സൈസ് ഫോട്ടോ",
    17: "രജിസ്റ്റർ ചെയ്ത മുക്ത്യാർ (പവർ ഓഫ് അറ്റോർണി)",
    18: "അനന്തരാവകാശ / നിയമപരമായ അവകാശി രേഖകൾ",
    19: "കൂട്ടുടമകളുടെ (ബാധകമെങ്കിൽ ജീവിതപങ്കാളിയുടെയും) സമ്മതം",
    20: "തിരിച്ചറിയൽ രേഖയോടെ രണ്ട് സാക്ഷികൾ",
    21: "മുദ്രപത്രത്തിലെ ആധാരം",
}

rows = []
for r in df.itertuples():
    rows.append({
        "cat": r.category, "cat_ml": ml_cat[r.category],
        "doc": r.document, "doc_ml": ml_doc[r.id],
        "applies": r.applies_to, "orig": bool(r.original_required), "notes": r.notes,
    })

html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Seller documents for sale deed registration</title>
<meta name="description" content="Bilingual English and Malayalam checklist of documents usually needed from the seller for sale deed registration in India.">
<style>
  :root { --bg: #0a0a0b; --fg: #e8e6e3; --muted: #9a9690; --accent: #5ec4a0; --card: #141416; --border: #2a2a2e; }
  * { box-sizing: border-box; }
  body { margin: 0; font-family: system-ui, -apple-system, sans-serif; background: var(--bg); color: var(--fg); line-height: 1.5; }
  header { padding: 2rem 1.5rem 1rem; border-bottom: 1px solid var(--border); }
  h1 { margin: 0 0 0.25rem; font-size: 1.5rem; font-weight: 600; }
  .sub { color: var(--muted); font-size: 0.9rem; }
  main { max-width: 900px; margin: 0 auto; padding: 1.5rem; }
  section { margin-bottom: 2rem; }
  h2 { font-size: 1.1rem; color: var(--accent); margin: 0 0 0.75rem; border-bottom: 1px solid var(--border); padding-bottom: 0.35rem; }
  .doc { background: var(--card); border: 1px solid var(--border); border-radius: 8px; padding: 0.85rem 1rem; margin-bottom: 0.6rem; }
  .doc-title { font-weight: 500; }
  .doc-ml { color: var(--muted); font-size: 0.95rem; margin-top: 0.15rem; }
  .meta { font-size: 0.8rem; color: var(--muted); margin-top: 0.4rem; display: flex; flex-wrap: wrap; gap: 0.75rem; }
  .orig { color: var(--accent); }
  footer { text-align: center; padding: 2rem; color: var(--muted); font-size: 0.8rem; border-top: 1px solid var(--border); }
</style>
</head>
<body>
<header>
  <h1>Seller documents for sale deed registration</h1>
  <p class="sub">India · Registration Act, 1908 · General guidance only, not legal advice · Rules vary by state</p>
</header>
<main>
"""

from collections import defaultdict
by_cat = defaultdict(list)
for row in rows:
    by_cat[row["cat"]].append(row)

for cat, items in by_cat.items():
    cat_ml = items[0]["cat_ml"]
    html += f"  <section>\n    <h2>{cat} · {cat_ml}</h2>\n"
    for it in items:
        orig = '<span class="orig">Original required</span>' if it["orig"] else "Copy usually enough"
        html += f"""    <div class="doc">
      <div class="doc-title">{it['doc']}</div>
      <div class="doc-ml">{it['doc_ml']}</div>
      <div class="meta"><span>Applies to: {it['applies']}</span><span>{orig}</span></div>
      <div class="meta">{it['notes']}</div>
    </div>\n"""
    html += "  </section>\n"

html += """</main>
<footer>
  Malayalam is a working translation — have a native speaker verify legal terms before relying on it.
</footer>
</body>
</html>
"""

out = "view/seller_documents_bilingual_view.html"
with open(out, "w", encoding="utf-8") as f:
    f.write(html)
print("Wrote", out, "(", len(html), "chars)")
