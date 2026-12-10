# PROJECT STRUCTURE — Original Reference vs. M_ADEL_NATIVE

## 1. Original Project (Read-Only Reference — Untouched)
Baseline SHA-256 integrity manifest: `M_ADEL_NATIVE/documentation/BASELINE_MANIFEST.sha256.json` (31 files).

```text
qureo-web-main/
├── en.py                            # Standalone CLI TOFAS practice automator
└── qureo-web/                       # Existing FastAPI web app (UNMODIFIED)
    ├── app.py                       # FastAPI entrypoint, security headers, API routes
    ├── catalog.py                   # Grades (1, 2, tofas, real_fix), courses, bundles
    ├── jobs.py                      # In-memory threaded JobManager (Qureo/SPX/TOFAS/Demo)
    ├── solvers.py                   # QureoClient, SPXClient, TofasClient
    ├── store.py                     # File-backed store, M.Adel accounts, codes, cash orders, SMTP
    ├── requirements.txt             # fastapi, uvicorn, requests
    ├── Dockerfile                   # Container image definition
    └── static/
        ├── index.html               # Single-page RTL Arabic UI (home, start, progress, results, store)
        ├── css/styles.css           # Red×Black default theme, 5 color themes, dark/light modes
        ├── js/app.js                # Vanilla JS SPA router, polling, store, payment modal
        └── fonts/                   # Local Tajawal WOFF2 Arabic/Latin fonts
```

## 2. New Independent Workspace (`/M_ADEL_NATIVE/`)
All new engineering deliverables live exclusively inside `M_ADEL_NATIVE/`:

```text
M_ADEL_NATIVE/
├── android_app/                     # Native Flutter (Dart + Material 3) Android app
│   ├── pubspec.yaml                 # Dependencies, fonts, assets
│   ├── android/                     # Native Android Gradle & Manifest config (HTTPS-only)
│   ├── lib/
│   │   ├── main.dart                # App bootstrap, localization, RTL/LTR
│   │   ├── core/                    # Theme engine (5 themes + dark/light), API client, config
│   │   ├── data/                    # Typed models, repositories, local storage
│   │   ├── state/                   # App state controllers (ChangeNotifier)
│   │   └── presentation/            # Native screens (Home, Start, Progress, Results, Store, Account, Settings)
│   └── test/                        # Flutter unit & widget tests
├── backend_extensions/              # Modular FastAPI v2 API (SQLAlchemy + JWT + Admin + Transactions)
├── database/                        # SQLAlchemy models, Alembic migrations, schema DDL
├── admin_panel/                     # Dedicated Admin Dashboard UI (order review, codes, users, audit)
├── tests/                           # Automated pytest suite (API, DB, Store, Security, SSL, Concurrency)
├── documentation/                   # Audit, Architecture, API, DB, Security, Roadmap, Integrity manifest
├── deployment/                      # Docker Compose (PostgreSQL + FastAPI v2), GitHub Actions APK/AAB CI
└── scripts/                         # Integrity verifier, DB seed/migrate, release build helper
```
