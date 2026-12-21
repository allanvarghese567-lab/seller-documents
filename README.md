# Indian Property Registration & Lead-Generation Platform

Production-oriented expansion of the seller-documents checklist into a **state-specific Indian property registration assistant**, with **Kerala (KL)** as the flagship reference implementation.

**Stack:** Python · Parquet · gRPC (TLS + Auth + Metering) · FastAPI · Jinja2 · modular state workflows

**Repo:** https://github.com/allanvarghese567-lab/seller-documents

---

## Architecture overview

| Layer | Path | Role |
|-------|------|------|
| Base checklist | `data/indian_registration_act.parquet` | 21-row Registration Act, 1908 foundation |
| State workflows | `data/state_workflows_master.parquet` | Hierarchical parent (`state_code` + `document_id`) |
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

# Regenerate gRPC stubs (after any .proto change)
cd grpc
python -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. seller_documents.proto

# gRPC server (local insecure; production uses TLS)
API_KEYS=demo-key-kerala-2026 python server.py

# Web app (another terminal)
cd ..
uvicorn web.app:app --host 0.0.0.0 --port 8000 --reload
# open http://localhost:8000
```

### Production TLS

```bash
export USE_TLS=true
export TLS_CERT_FILE=certs/server.crt
export TLS_KEY_FILE=certs/server.key
export API_KEYS=your-production-key
export JWT_SECRET=your-hs256-secret
python grpc/server.py
```

Self-signed certs for local testing are generated with:
```bash
openssl req -x509 -newkey rsa:2048 -keyout certs/server.key -out certs/server.crt -days 365 -nodes -subj "/CN=localhost"
```

### Auth for gRPC

Pass metadata:
- `x-api-key: demo-key-kerala-2026`
- or `Authorization: Bearer <JWT>` (requires `JWT_SECRET`)

---

## 1. Base checklist (Registration Act, 1908)

`data/indian_registration_act.parquet` — 21 rows covering ownership, tax, approvals, identity, registration day. Shared foundation for all states.

## 2. Hierarchical state dataset

`data/state_workflows_master.parquet` links state-specific requirements to the base via `state_code` + `document_id`.

**Kerala (KL) includes:**
- Thandaper, Possession Certificate, Location Sketch, Munnadharam, EC, BTR
- PEARL portal field mapping (`pearl_field`)
- Wetland / Dry land / Converted land (Paddy Land Act 2008) conditionals
- Schema ready for KA, TN, MH, …

## 3. Kerala workflow modules

```
workflows/kerala/
  duty_calculator.py      # 8% stamp duty + 2% registration fee
  land_classification.py  # Nilam / Purayidam / Converted compliance
  village_records.py      # Thandaper, PC, BTR, Location Sketch rules
  pearl_integration.py    # PEARL payload builder & readiness score
```

## 4. Production gRPC

- **TLS:** `USE_TLS=true` + cert/key env vars
- **Auth interceptor:** API key + optional JWT (`grpc/auth_interceptor.py`)
- **Metering:** per-tenant request counts (billing hook via `get_usage_snapshot()`)
- **RPCs:** `ListDocuments`, `StreamDocuments`, `CalculateDuty`, `CheckLandClassification`, `CheckVillageRecords`

## 5. Lead-generation web app

Mobile-first bilingual flow (`web/`):
1. User selects District, Land type, Property value
2. Sees personalised Kerala checklist + duty breakdown (free)
3. Lead-capture gate for PDF packet / verification
4. `/services` page for high-ticket tiers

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
|----------|--------|
| `API_KEYS` | Comma-separated valid API keys |
| `JWT_SECRET` | HS256 secret for Bearer tokens |
| `USE_TLS` | `true` to enable TLS |
| `TLS_CERT_FILE` / `TLS_KEY_FILE` | Certificate paths |
| `PARTNER_WEBHOOK_URL` | Lead routing webhook |
| `PORT` | gRPC port (default 50051) |

---

## Directory tree (production)

```
seller-documents/
├── README.md
├── requirements.txt
├── certs/                    # TLS certs (generate locally)
├── data/
│   ├── indian_registration_act.parquet
│   └── state_workflows_master.parquet
├── grpc/
│   ├── seller_documents.proto
│   ├── server.py             # TLS + Auth + Metering
│   ├── auth_interceptor.py
│   ├── client.py
│   └── *_pb2*.py             # generated stubs
├── scripts/
│   ├── make_parquet.py
│   ├── make_state_workflows.py
│   └── make_view.py
├── services/
│   └── lead_router.py
├── web/
│   ├── app.py                # FastAPI + Jinja2
│   └── templates/
└── workflows/
    └── kerala/
        ├── duty_calculator.py
        ├── land_classification.py
        ├── village_records.py
        └── pearl_integration.py
```

---

## Disclaimer

General guidance only. **Not legal advice.** Stamp duty rates, PEARL fields and SRO practices change; always confirm with the local Sub-Registrar Office and a qualified advocate.
