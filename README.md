# Indian Property Registration & Lead-Generation Platform

Production-oriented expansion of the seller-documents checklist into a **state-specific Indian property registration assistant**, with Kerala (KL) as the flagship reference implementation.

**Stack:** Python · Parquet · gRPC (TLS + Auth) · FastAPI · Jinja2 · modular state workflows

---

## Architecture overview

| Layer | Path | Role |
|-------|------|------|
| Base checklist | `data/indian_registration_act.parquet` | 21-row Registration Act, 1908 foundation |
| State workflows | `data/state_workflows_master.parquet` | Hierarchical parent dataset (`state_code` + `document_id`) |
| Kerala modules | `workflows/kerala/` | PEARL mapper, Village records, land classification, duty calculator |
| gRPC API | `grpc/` | Secure server (TLS, API-key/JWT interceptor, metering) |
| Web app | `web/` | Mobile-first bilingual lead-gen frontend + duty estimate |
| Monetisation | `services/lead_router.py` | Lead capture, tiered services, partner webhook routing |

---

## Quick start

```bash
pip install -r requirements.txt

# Build datasets
python scripts/make_parquet.py          # → data/indian_registration_act.parquet
python scripts/make_state_workflows.py  # → data/state_workflows_master.parquet

# gRPC server (insecure local; set USE_TLS=true + certs for production)
cd grpc
python -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. seller_documents.proto
API_KEYS=demo-key-kerala-2026 python server.py

# Web app (another terminal)
cd ..
uvicorn web.app:app --host 0.0.0.0 --port 8000 --reload
# open http://localhost:8000
```

### Auth for gRPC

Pass metadata:
- `x-api-key: demo-key-kerala-2026`  
  or
- `Authorization: Bearer <JWT>` (set `JWT_SECRET` env)

---

## 1. Base checklist (Registration Act, 1908)

`data/indian_registration_act.parquet` – 21 rows covering ownership, tax, approvals, identity, registration day. Shared by all states.

## 2. Hierarchical state dataset

`data/state_workflows_master.parquet` links state-specific requirements to the base via `state_code` + `document_id`.

**Kerala (KL) includes:**
- Thandaper, Possession Certificate, Location Sketch, Munnadharam, EC, BTR
- PEARL portal field mapping
- Wetland / Dry land / Converted land (Paddy Land Act 2008) conditionals
- Ready schema for KA, TN, MH, …

## 3. Kerala workflow modules

```
workflows/kerala/
  duty_calculator.py      # 8% stamp duty + 2% registration fee
  land_classification.py  # Nilam / Purayidam / Converted compliance
  village_records.py      # Thandaper, PC, BTR, Location Sketch rules
  pearl_integration.py    # PEARL payload builder & readiness score
```

## 4. Production gRPC

- **TLS:** `USE_TLS=true` + `TLS_CERT_FILE` / `TLS_KEY_FILE`
- **Auth interceptor:** API key + optional JWT
- **Metering:** per-tenant request counts (billing hook)
- **RPCs:** `ListDocuments`, `StreamDocuments`, `CalculateDuty`, `CheckLandClassification`, `CheckVillageRecords`

## 5. Lead-generation web app

Mobile-first flow:
1. User selects District, Land type, Property value
2. Sees personalised Kerala checklist + duty breakdown (free)
3. Lead-capture gate for PDF packet / verification
4. Services page for high-ticket tiers

## 6. High-ticket services & partner routing

| Tier | Service | Price (₹) |
|------|---------|-----------|
| 1 | Online EC & Thandaper Audit | 2,999 |
| 2 | Sale Deed Drafting + PEARL Filing | 9,999 |
| 3 | NRI / High-Value SRO Liaison & Title Scrutiny | 25,000+ |

Leads are appended to `data/leads.jsonl` and optionally POSTed to `PARTNER_WEBHOOK_URL` (n8n / Make / custom) with status `Lead → Consultation → Closed Deal`.

---

## Environment variables

| Variable | Purpose |
|----------|---------|
| `API_KEYS` | Comma-separated valid API keys |
| `JWT_SECRET` | HS256 secret for Bearer tokens |
| `USE_TLS` | `true` to enable TLS |
| `TLS_CERT_FILE` / `TLS_KEY_FILE` | Certificate paths |
| `PARTNER_WEBHOOK_URL` | Lead routing webhook |
| `PORT` / `WEB_PORT` | gRPC / web ports |

---

## Disclaimer

General guidance only. **Not legal advice.** Stamp duty rates, PEARL fields and SRO practices change; always confirm with the local Sub-Registrar Office and a qualified advocate.
