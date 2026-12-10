# FEATURE INVENTORY — Existing vs. Proposed (`M_ADEL_NATIVE`)

## A. Existing Features in `qureo-web` (Verified in Source)
| Area | Feature | Status in Original |
|---|---|---|
| Catalog | Grade 1 (JS), Grade 2 (JS, PY, SPX Financial), TOFAS (JAVA_AR 5, JAVA_EN 5), Real-Fix (force full solve) | Implemented |
| Solving | Qureo solver (`try_partial` + `/format` + tests), SPX solver, TOFAS solver, Demo simulation | Implemented |
| Progress | Circular progress ring, step bars, live console log polling, job cancellation | Implemented |
| Store | `M.Adel...` account code, 5 free diamonds, 5 free chapters / 1 free TOFAS test, 5 individual items, 4 bundles, 10% custom bundle discount | Implemented |
| Payments | Vodafone Cash (`01026672074`), screenshot upload, Gmail HTML email with 1-click approve link | Implemented |
| Codes | Activation code redemption (`POST /api/store/redeem`), 1-time full unlock with green `مفعّل` badge | Implemented |
| Themes | Red×Black default, 5 color themes (Red, Violet, Emerald, Cyan, Amber), Dark/Light mode, Settings modal | Implemented |
| Support | Developer contact icon tiles (WhatsApp, Mail, Website) | Implemented |

## B. New Features Added in `M_ADEL_NATIVE`
| Area | Feature | Layer |
|---|---|---|
| Native Android | Full Flutter Material 3 native app (Home, Start, Progress, Results, Store, Account, Settings) — zero WebView | `android_app/` |
| Localization | Full Arabic (RTL) & English (LTR) switching + 5 themes + Dark/Light mode persisted natively | `android_app/` |
| Database | Relational schema (Users, WalletTransactions, Products, Bundles, ActivationCodes, Orders, Entitlements, JobHistory, AuditLogs) + Alembic migrations | `database/` |
| Payment Security | Idempotency keys, duplicate-submission protection, server-side price/discount validation, mandatory admin verification | `backend_extensions/` |
| Admin System | JWT-protected Admin API + standalone Admin Panel (approve/reject orders, generate/revoke codes, inspect users & audit logs) | `backend_extensions/`, `admin_panel/` |
| Automated QA | Full pytest suite covering auth, store pricing, 10% discount, wallet, codes, orders, admin RBAC, duplicate protection, SSL policy | `tests/` |
