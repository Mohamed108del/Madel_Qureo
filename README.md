# M.ADEL Native Android Project (`/M_ADEL_NATIVE/`)

Production-oriented native Android (Flutter + Material 3) + FastAPI v2 + SQLAlchemy/Alembic + Admin Panel workspace, built in complete isolation from the original `qureo-web/` reference project.

## Directory Layout
- `android_app/` — Native Flutter Android application (RTL Arabic + LTR English, Red×Black default + 5 color themes, Dark/Light mode, Store, Custom 10% Builder, Vodafone Cash proof upload, Account).
- `backend_extensions/` — FastAPI v2 API (`/api/v2/*`) with JWT auth, server-side pricing, idempotent orders, 1x entitlements, and Admin RBAC.
- `database/` — SQLAlchemy 2.x relational models + Alembic migration `0001_initial_schema`.
- `admin_panel/` — Standalone Admin Dashboard (`/admin`) for order approval/rejection, code generation, and audit logs.
- `tests/` — Automated pytest suite (API, DB, Store, Admin RBAC, SSL policy, SHA-256 preservation).
- `documentation/` — Complete audit, architecture, API, database, security, and roadmap docs + SHA-256 baseline manifest.
- `deployment/` — Docker Compose (PostgreSQL + FastAPI v2) & GitHub Actions CI for Android APK/AAB release builds.
- `scripts/` — Integrity verification script (`verify_integrity.py`).

## Documentation Index
- [INSTALLATION.md](INSTALLATION.md)
- [ARCHITECTURE.md](ARCHITECTURE.md)
- [API_REFERENCE.md](API_REFERENCE.md)
- [SECURITY.md](SECURITY.md)
- [TESTING.md](TESTING.md)
- [DEPLOYMENT.md](DEPLOYMENT.md)
- [CHANGELOG.md](CHANGELOG.md)
