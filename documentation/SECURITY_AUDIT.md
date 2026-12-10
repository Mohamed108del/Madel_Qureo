# SECURITY AUDIT & COMPLIANCE REPORT

## 1. Original Project Findings (`qureo-web/`)
- **Good**: Strict CSP headers, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, student passwords never written to disk, `.env` gitignored.
- **Risks Addressed in `M_ADEL_NATIVE`**:
  1. `store.py` trusted client-supplied `amount` in `POST /api/store/pay` -> **Fixed in v2**: `amount_egp` is strictly computed server-side from product/bundle IDs.
  2. `store_data.json` lacked idempotency and multi-process transaction isolation -> **Fixed in v2**: SQLAlchemy transactions + unique `idempotency_key` on `payment_orders` + unique `(code_id, account_id)` on `code_redemptions`.
  3. No role-based Admin authentication or audit trail -> **Fixed in v2**: Admin JWT auth (`HS256` with env-provided secret, PBKDF2-HMAC-SHA256 salted password hashes) + immutable `audit_logs`.

## 2. Network & SSL/TLS Policy Compliance
- **Zero SSL bypasses**: No `verify=False`, no `badCertificateCallback`, no custom insecure `SecurityContext` anywhere in Python or Dart.
- **Android Network Security Config**: `android/app/src/main/res/xml/network_security_config.xml` enforces `cleartextTrafficPermitted="false"` globally (with explicit `localhost`/`10.0.2.2` debug-only exception for emulator development).
- **Secrets Management**: Zero hardcoded secrets or credentials extracted from `qureo-web/.env`. All secrets (`JWT_SECRET`, `ADMIN_PASSWORD`, `DATABASE_URL`) are loaded from environment variables with safe development defaults only for local testing.
- **Payment Integrity**: Uploading a screenshot NEVER activates an entitlement; only an authenticated Administrator calling `POST /api/v2/admin/orders/{id}/approve` can approve an order and grant entitlements.
