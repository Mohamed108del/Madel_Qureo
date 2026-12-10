# TESTING

## Run Backend, Database, Security & Integrity Tests
```powershell
M_ADEL_NATIVE\.venv\Scripts\pytest.exe M_ADEL_NATIVE\tests -v
```

## Run Original Project Integrity Check
```powershell
M_ADEL_NATIVE\.venv\Scripts\python.exe M_ADEL_NATIVE\scripts\verify_integrity.py
```

## Run Flutter Tests (requires Flutter SDK)
```bash
cd M_ADEL_NATIVE/android_app
flutter test
```
