# INSTALLATION & LOCAL SETUP

## 1. Backend Extensions & Admin Panel (Python)
```powershell
cd M_ADEL_NATIVE
.\.venv\Scripts\python.exe -m uvicorn backend_extensions.main:app --host 127.0.0.1 --port 8090
```
- API Docs: `http://127.0.0.1:8090/docs`
- Admin Panel: `http://127.0.0.1:8090/admin` (default dev credentials: `admin` / `MadelAdmin@2026` — override via `MADEL_ADMIN_USER` and `MADEL_ADMIN_PASSWORD`).

## 2. Database Migrations (Alembic)
```powershell
cd M_ADEL_NATIVE\database
..\.venv\Scripts\alembic.exe upgrade head
```

## 3. Native Android App (Flutter)
Requires Flutter SDK 3.24+ and Android SDK + JDK 17 installed on the build machine:
```bash
cd M_ADEL_NATIVE/android_app
flutter pub get
flutter test
flutter build apk --release --dart-define=API_BASE_URL=https://your-domain.com
flutter build appbundle --release --dart-define=API_BASE_URL=https://your-domain.com
```
