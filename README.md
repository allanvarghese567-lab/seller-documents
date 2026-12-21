# Indian Property Registration & Lead-Generation Platform

Production-oriented expansion of the seller-documents checklist into a **state-specific Indian property registration assistant**, with **Kerala (KL)** as the flagship reference implementation.

**Stack:** Python · Parquet · gRPC (TLS + Auth + Metering) · FastAPI · Jinja2 · Razorpay · modular state workflows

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
| Payments | `services/payments.py` | Razorpay orders + demo mode + verification |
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

### Production TLS (gRPC)

```bash
export USE_TLS=true
export TLS_CERT_FILE=certs/server.crt
export TLS_KEY_FILE=certs/server.key
export API_KEYS=your-production-key
export JWT_SECRET=your-hs256-secret
python grpc/server.py
```

### Auth for gRPC

- `x-api-key: demo-key-kerala-2026`
- or `Authorization: Bearer <JWT>` (requires `JWT_SECRET`)

---

## Payments (Razorpay)

| Mode | Behaviour |
|------|-----------|
| **Demo** (default) | No keys needed. `/api/create-order` returns a demo order; user is sent to `/pay/demo/{order_id}` and can simulate success. |
| **Live / Test** | Set `RAZORPAY_KEY_ID` + `RAZORPAY_KEY_SECRET`. Checkout.js opens real Razorpay modal; signature verified server-side. |

```bash
export RAZORPAY_KEY_ID=rzp_test_xxxx
export RAZORPAY_KEY_SECRET=your_secret
export APP_BASE_URL=https://yourdomain.com   # used in demo checkout links
uvicorn web.app:app --host 0.0.0.0 --port 8000
```

**Flow**
1. User fills form on `/services` → **Pay ₹…**
2. `POST /api/create-order` creates lead + Razorpay (or demo) order
3. Checkout (live) or `/pay/demo/...` (demo)
4. `POST /api/verify-payment` validates signature / demo
5. Redirect to `/payment/success`

Orders are appended to `data/orders.jsonl`.

---

## Service tiers

| Tier | Service | Price (₹) |
|------|---------|-----------|
| 1 | Online EC & Thandaper Audit | 2,999 |
| 2 | Sale Deed Drafting + PEARL Filing | 9,999 |
| 3 | NRI / High-Value SRO Liaison & Title Scrutiny | 25,000+ |

Leads → `data/leads.jsonl` and optional `PARTNER_WEBHOOK_URL`.

---

## Environment variables

| Variable | Purpose |
|----------|--------|
| `API_KEYS` | Comma-separated gRPC API keys |
| `JWT_SECRET` | HS256 secret for Bearer tokens |
| `USE_TLS` / `TLS_CERT_FILE` / `TLS_KEY_FILE` | gRPC TLS |
| `RAZORPAY_KEY_ID` / `RAZORPAY_KEY_SECRET` | Payments (omit for demo mode) |
| `APP_BASE_URL` | Base URL for demo checkout links |
| `PARTNER_WEBHOOK_URL` | Lead routing webhook |
| `PORT` / `WEB_PORT` | gRPC / web ports |

---

## Disclaimer

General guidance only. **Not legal advice.** Stamp duty rates, PEARL fields and SRO practices change; always confirm with the local Sub-Registrar Office and a qualified advocate.
