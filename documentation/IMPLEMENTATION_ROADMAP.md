# IMPLEMENTATION ROADMAP (`M_ADEL_NATIVE`)

| Phase | Scope | Status |
|---|---|---|
| Phase 1 — Discovery | Full file inventory & source audit of `qureo-web/` and `en.py` | Completed |
| Phase 2 — Preservation | Isolated `/M_ADEL_NATIVE/` workspace + SHA-256 baseline manifest | Completed |
| Phase 3 — Architecture | 7 engineering design & audit documents | Completed |
| Phase 4 — UI/UX (Flutter) | Material 3 theme engine (Red×Black + 5 themes + Dark/Light), RTL/LTR, native screens | In Progress |
| Phase 5 — Implementation | Backend v2 (FastAPI + SQLAlchemy + Alembic + JWT + Admin), Flutter app, Admin Panel | Next |
| Phase 6 — Integration | Typed HTTP client, state controllers, authorized API contracts | Next |
| Phase 7 — Security | Static SSL/TLS audit, server-side pricing, RBAC, idempotency verification | Next |
| Phase 8 — Testing | Automated pytest suite (API, DB, Store, Admin, Concurrency, Security) + Flutter tests | Next |
| Phase 9 — Optimization | Responsive layouts, lazy lists, connection pooling, caching | Next |
| Phase 10 — Delivery | Deployment configs, GitHub Actions APK/AAB CI, SHA-256 integrity verification | Final |
