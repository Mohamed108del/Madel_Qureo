"""Comprehensive automated test suite for M_ADEL_NATIVE."""

import hashlib
import json
import sys
from pathlib import Path
import pytest
from fastapi.testclient import TestClient

ROOT_NATIVE = Path(__file__).resolve().parents[1]
ROOT_WORKSPACE = ROOT_NATIVE.parent
if str(ROOT_NATIVE) not in sys.path:
    sys.path.insert(0, str(ROOT_NATIVE))

from backend_extensions.main import create_app  # noqa: E402

SAMPLE_PNG_B64 = (
    "data:image/png;base64,"
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="
)


@pytest.fixture()
def client(tmp_path):
    db_file = tmp_path / "test_madel.db"
    app = create_app(database_url=f"sqlite:///{db_file}", uploads_dir=tmp_path / "uploads")
    return TestClient(app)


def _register_user(client: TestClient):
    r = client.post("/api/v2/accounts/register", json={})
    assert r.status_code == 200
    data = r.json()
    return data["account"]["account_code"], {"Authorization": f"Bearer {data['access_token']}"}


def _login_admin(client: TestClient):
    r = client.post("/api/v2/admin/login", json={"username": "admin", "password": "MadelAdmin@2026"})
    assert r.status_code == 200
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_health_and_catalog(client):
    assert client.get("/api/v2/health").json()["ok"] is True
    grades = client.get("/api/v2/catalog").json()["grades"]
    ids = [g["id"] for g in grades]
    assert ids == ["1", "2", "tofas", "real_fix"]


def test_account_creation_and_wallet(client):
    code, headers = _register_user(client)
    assert code.startswith("M.Adel")
    me = client.get("/api/v2/accounts/me", headers=headers).json()
    assert me["account"]["diamonds"] == 5
    assert me["transactions"][0]["reason"] == "welcome_bonus"


def test_store_pricing_and_10_percent_custom_discount(client):
    q1 = client.post("/api/v2/store/quote", json={"items": ["js"]}).json()
    assert q1["subtotal"] == 70 and q1["discount"] == 0 and q1["total"] == 70

    q2 = client.post("/api/v2/store/quote", json={"items": ["js", "py"]}).json()
    assert q2["subtotal"] == 120 and q2["discount"] == 12 and q2["total"] == 108

    qb = client.post("/api/v2/store/quote", json={"bundle_id": "pack_all_g2"}).json()
    assert qb["total"] == 135 and qb["items"] == ["js", "py", "fin"]


def test_admin_rbac_and_unauthorized_rejection(client):
    _, user_headers = _register_user(client)
    assert client.get("/api/v2/admin/summary").status_code == 401
    assert client.get("/api/v2/admin/summary", headers=user_headers).status_code == 403
    assert client.post("/api/v2/admin/login", json={"username": "admin", "password": "wrong"}).status_code == 401


def test_activation_code_redemption_and_duplicate_block(client):
    _, user_headers = _register_user(client)
    admin_headers = _login_admin(client)

    created = client.post(
        "/api/v2/admin/codes",
        headers=admin_headers,
        json={"items": ["js", "py", "fin"], "max_uses": 2},
    )
    assert created.status_code == 200
    code_str = created.json()["code"]

    r1 = client.post("/api/v2/store/redeem", headers=user_headers, json={"code": code_str})
    assert r1.status_code == 200
    assert r1.json()["account"]["entitlements"] == {"js": 1, "py": 1, "fin": 1}

    # Duplicate redemption by same account must be blocked
    r2 = client.post("/api/v2/store/redeem", headers=user_headers, json={"code": code_str})
    assert r2.status_code == 409


def test_order_idempotency_manual_approval_and_entitlement_consumption(client):
    _, user_headers = _register_user(client)
    admin_headers = _login_admin(client)

    payload = {
        "idempotency_key": "idem_order_001",
        "sender_phone": "01012345678",
        "package_title": "TOFAS",
        "items": ["tofas"],
        "screenshot_name": "proof.png",
        "screenshot_data": SAMPLE_PNG_B64,
    }
    o1 = client.post("/api/v2/orders", headers=user_headers, json=payload)
    assert o1.status_code == 200
    body = o1.json()
    assert body["status"] == "pending"
    assert body["amount_egp"] == 70
    assert body["duplicate"] is False

    # Screenshot alone must NOT grant entitlement
    me_before = client.get("/api/v2/accounts/me", headers=user_headers).json()
    assert me_before["account"]["entitlements"] == {}

    # Duplicate idempotency key returns original order without creating a second one
    o2 = client.post("/api/v2/orders", headers=user_headers, json=payload)
    assert o2.status_code == 200 and o2.json()["duplicate"] is True and o2.json()["order_id"] == body["order_id"]

    # Admin approves order -> grants 1x entitlement & writes audit log
    ap = client.post(f"/api/v2/admin/orders/{body['order_id']}/approve", headers=admin_headers, json={"note": "verified"})
    assert ap.status_code == 200 and ap.json()["status"] == "approved"

    # First real job consumes 1x entitlement -> mode="unlocked"
    j1 = client.post("/api/v2/jobs", headers=user_headers, json={"course_key": "tofas_all", "demo": False})
    assert j1.status_code == 200 and j1.json()["mode"] == "unlocked"

    # Second real job falls back to free tier -> mode="free"
    j2 = client.post("/api/v2/jobs", headers=user_headers, json={"course_key": "tofas_all", "demo": False})
    assert j2.status_code == 200 and j2.json()["mode"] == "free"

    # Cancellation works
    c = client.post(f"/api/v2/jobs/{j2.json()['job_id']}/cancel", headers=user_headers)
    assert c.status_code == 200 and c.json()["status"] == "canceled"

    # Audit log recorded approval
    logs = client.get("/api/v2/admin/audit", headers=admin_headers).json()["logs"]
    assert any(l["action"] == "order_approve" and l["target_id"] == body["order_id"] for l in logs)


def test_ssl_tls_security_policy_compliance():
    """Static scan: ensure zero SSL bypasses exist anywhere in M_ADEL_NATIVE."""
    forbidden = ("verify=False", "verify = False", "badCertificateCallback", "CERT_NONE")
    for p in ROOT_NATIVE.rglob("*"):
        if not p.is_file() or ".venv" in p.parts or p.suffix not in (".py", ".dart"):
            continue
        if p.name == Path(__file__).name:
            continue
        txt = p.read_text(encoding="utf-8", errors="ignore")
        for needle in forbidden:
            assert needle not in txt, f"Forbidden TLS bypass '{needle}' found in {p}"


def test_original_project_integrity_manifest():
    """Verify all 31 original project files remain 100% untouched (SHA-256 match)."""
    manifest_path = ROOT_NATIVE / "documentation" / "BASELINE_MANIFEST.sha256.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    for rel, meta in manifest.items():
        target = ROOT_WORKSPACE / rel
        assert target.exists(), f"Original file missing: {rel}"
        digest = hashlib.sha256(target.read_bytes()).hexdigest()
        assert digest == meta["sha256"], f"Original file modified: {rel}"
