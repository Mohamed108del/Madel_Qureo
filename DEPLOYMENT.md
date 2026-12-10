# DEPLOYMENT

## Backend + PostgreSQL (Docker Compose)
```bash
cd M_ADEL_NATIVE/deployment
export POSTGRES_PASSWORD="strong-db-password"
export MADEL_JWT_SECRET="strong-64-char-random-secret"
export MADEL_ADMIN_PASSWORD="strong-admin-password"
docker compose up -d
```

## Android Release APK & AAB
Use the included GitHub Actions workflow (`deployment/github-actions-android.yml`) or build locally on a machine with Flutter SDK + Android SDK + JDK 17:
```bash
cd M_ADEL_NATIVE/android_app
flutter build apk --release --dart-define=API_BASE_URL=https://api.yourdomain.com
flutter build appbundle --release --dart-define=API_BASE_URL=https://api.yourdomain.com
```
