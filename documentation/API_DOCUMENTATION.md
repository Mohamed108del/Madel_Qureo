# API DOCUMENTATION (`backend_extensions` v2)

Base URL (local dev): `http://127.0.0.1:8090/api/v2` (HTTPS required in production).

## 1. Health & Catalog
- `GET /api/v2/health` — Returns service status and DB connectivity.
- `GET /api/v2/catalog` — Returns grades, courses, bundles, and pricing metadata.

## 2. Accounts & Wallet
- `POST /api/v2/accounts/register` — Creates or retrieves a `M.Adel...` account with 5 free diamonds; returns JWT access token.
- `GET /api/v2/accounts/me` *(Bearer JWT)* — Returns account profile, diamonds, active entitlements, and recent wallet transactions.

## 3. Store, Custom Pricing & Activation Codes
- `GET /api/v2/store` — Returns products, ready bundles, free limits, payment details, and contact info.
- `POST /api/v2/store/quote` — Server-side calculation of subtotal, 10% multi-item discount (2+ items), and final total.
- `POST /api/v2/store/redeem` *(Bearer JWT)* — Validates and redeems an activation code (1–3 items, 1x entitlement each) atomically.

## 4. Payment Orders (Manual Verification Required)
- `POST /api/v2/orders` *(Bearer JWT)* — Submits a payment order with `idempotency_key`, `sender_phone`, `items`/`bundle_id`, and base64 screenshot. Price is ALWAYS calculated server-side; status starts as `pending` (never auto-activated by screenshot).
- `GET /api/v2/orders/me` *(Bearer JWT)* — Lists the user's purchase history and statuses (`pending`, `approved`, `rejected`).

## 5. Job History & Execution Tracking
- `POST /api/v2/jobs` *(Bearer JWT)* — Creates a tracked job record, enforces server-side free-tier limits vs. 1x entitlement consumption, and returns job snapshot.
- `GET /api/v2/jobs` *(Bearer JWT)* — Lists persistent job history for the account.
- `GET /api/v2/jobs/{job_id}` *(Bearer JWT)* — Returns current job status, steps, and logs.
- `POST /api/v2/jobs/{job_id}/cancel` *(Bearer JWT)* — Requests job cancellation.

## 6. Administrator API (Admin JWT Required)
- `POST /api/v2/admin/login` — Authenticates admin credentials (PBKDF2-SHA256) and returns Admin JWT.
- `GET /api/v2/admin/summary` — Analytics summary (users, orders, revenue, active entitlements).
- `GET /api/v2/admin/orders` — Lists orders with status filter (`pending`, `approved`, `rejected`).
- `POST /api/v2/admin/orders/{order_id}/approve` — Approves payment, grants 1x entitlements atomically, writes `audit_logs`.
- `POST /api/v2/admin/orders/{order_id}/reject` — Rejects payment with reason, writes `audit_logs`.
- `POST /api/v2/admin/codes` — Generates new activation codes (1–3 items, max uses).
- `GET /api/v2/admin/codes` — Lists activation codes and usage counts.
- `GET /api/v2/admin/audit` — Lists immutable administrator audit log entries.
