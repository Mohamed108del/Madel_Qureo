# ARCHITECTURE ANALYSIS

## 1. Existing System Analysis (`qureo-web/`)
- **Runtime**: Python 3.14 + FastAPI + Uvicorn (single-process ASGI).
- **Frontend**: Vanilla HTML/CSS/JS SPA using hash routing (`#/`, `#/start`, `#/progress/:id`, `#/results/:id`, `#/store`).
- **Background Jobs**: `jobs.py` uses Python `threading.Thread` with in-memory `OrderedDict` (TTL 1h, max 6 concurrent jobs). Student credentials exist only as thread-local arguments and are cleared in `finally`.
- **Store Persistence**: `store.py` uses a local JSON file (`store_data.json`) guarded by a single `threading.Lock`, with screenshots stored in `uploads/` and notifications via Gmail SMTP SSL (`smtp.gmail.com:465`).
- **Strengths**: Zero external JS dependencies, strict CSP headers, clear separation of `catalog.py`, `jobs.py`, `solvers.py`, and `store.py`.
- **Limitations Addressed in `M_ADEL_NATIVE`**:
  1. JSON file persistence is not ACID-compliant under multi-worker deployment -> Upgraded to **SQLAlchemy + Alembic** (PostgreSQL in production, SQLite for local/CI tests) with row-level idempotency & transaction locks.
  2. No dedicated Admin authentication or audit log -> Added **JWT-authenticated Admin API** (`PBKDF2-HMAC-SHA256` password hashing) + dedicated **Admin Panel** + `audit_logs` table.
  3. No native Android client -> Built a **Clean Architecture Flutter (Dart + Material 3)** native Android app replicating the exact visual identity (Red×Black default, 5 themes, Dark/Light, RTL Arabic + LTR English, native animations).

## 2. Target Architecture (`M_ADEL_NATIVE`)
```mermaid
flowchart LR
  Flutter["Flutter Native Android App\n(Material 3 · RTL/LTR · HTTPS)"] -->|REST JSON + JWT| API["Backend Extensions\n(FastAPI v2 · Pydantic)"]
  Admin["Admin Panel\n(Orders · Codes · Audit)"] -->|REST JSON + Admin JWT| API
  API --> DB["Database Layer\n(SQLAlchemy · Alembic · PostgreSQL/SQLite)"]
  API -->|Authorized Proxy / Adapter| Legacy["Existing qureo-web Backend\n(Untouched Reference)"]
```

- **Strict Separation of Concerns**:
  - `database/`: Schema, ORM models, migrations.
  - `backend_extensions/`: Auth/JWT, Store/Orders/Codes, Jobs/History, Admin routes, Security middleware.
  - `android_app/`: Presentation -> State -> Repositories -> Network Client (standard TLS only, no SSL bypass).
  - `admin_panel/`: Isolated administrator UI communicating strictly via Admin JWT endpoints.
