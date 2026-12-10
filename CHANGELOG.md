# CHANGELOG

## v2.5.0 — M_ADEL_NATIVE Initial Release
- Established SHA-256 baseline manifest preserving all 31 original files untouched.
- Created native Flutter Android app (`android_app/`) with Material 3, Red×Black default + 5 themes, Dark/Light mode, RTL Arabic + LTR English, Store, Custom 10%-off builder, and strict HTTPS network security config.
- Built isolated FastAPI v2 backend (`backend_extensions/`) with SQLAlchemy 2.x models and Alembic migration `0001_initial_schema`.
- Implemented server-side pricing, idempotent payment orders, manual administrator approval workflow, PBKDF2-SHA256 + JWT Admin RBAC, audit logs, and standalone Admin Panel (`/admin`).
- Added automated `pytest` suite covering API, DB, Store, Admin RBAC, TLS policy compliance, and original project SHA-256 integrity.
