"""M_ADEL_NATIVE Backend Extensions (FastAPI v2 + SQLAlchemy + JWT + Admin RBAC).

Completely isolated from the original qureo-web backend.
"""

import base64
import json
import os
import secrets
import sys
import time
from pathlib import Path
from typing import List, Optional

from fastapi import Depends, FastAPI, Header, HTTPException, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

ROOT_NATIVE = Path(__file__).resolve().parents[1]
if str(ROOT_NATIVE) not in sys.path:
    sys.path.insert(0, str(ROOT_NATIVE))

from database.models import (  # noqa: E402
    Account,
    ActivationCode,
    AdminUser,
    AuditLog,
    Base,
    CodeRedemption,
    Entitlement,
    JobRecord,
    PaymentOrder,
    WalletTransaction,
    create_db,
)
from backend_extensions.catalog_data import (  # noqa: E402
    COURSE_KEY_TO_ITEM,
    FREE_CHAPTER_LIMIT,
    FREE_DIAMONDS,
    FREE_TOFAS_LIMIT,
    GRADES_CATALOG,
    ITEM_BY_ID,
    STORE_BUNDLES,
    STORE_ITEMS,
    compute_authoritative_quote,
)
from backend_extensions.security import (  # noqa: E402
    create_token,
    decode_token,
    hash_password,
    verify_password,
)


class RegisterAccountReq(BaseModel):
    account_code: Optional[str] = Field(None, max_length=32)


class QuoteReq(BaseModel):
    items: List[str] = Field(default_factory=list)
    bundle_id: Optional[str] = None


class RedeemReq(BaseModel):
    code: str = Field(..., min_length=2, max_length=64)


class OrderCreateReq(BaseModel):
    idempotency_key: str = Field(..., min_length=6, max_length=96)
    sender_phone: str = Field(..., min_length=10, max_length=24)
    package_title: str = Field(..., min_length=1, max_length=200)
    items: List[str] = Field(default_factory=list)
    bundle_id: Optional[str] = None
    screenshot_name: str = Field("receipt.png", max_length=120)
    screenshot_data: str = Field(..., min_length=8, max_length=9_000_000)


class JobCreateReq(BaseModel):
    course_key: str = Field(..., min_length=1, max_length=48)
    demo: bool = False
    student_id: str = Field("", max_length=64)


class AdminLoginReq(BaseModel):
    username: str = Field(..., min_length=2, max_length=64)
    password: str = Field(..., min_length=4, max_length=128)


class AdminOrderDecisionReq(BaseModel):
    note: str = Field("", max_length=240)


class AdminCreateCodeReq(BaseModel):
    code: Optional[str] = Field(None, max_length=64)
    items: List[str] = Field(..., min_length=1, max_length=3)
    max_uses: int = Field(1, ge=1, le=500)


def _serialize_account(db: Session, acc: Account) -> dict:
    ents = db.scalars(select(Entitlement).where(Entitlement.account_id == acc.id)).all()
    ent_map = {e.item_id: e.remaining_uses for e in ents if e.remaining_uses > 0}
    return {
        "account_code": acc.account_code,
        "diamonds": acc.diamonds,
        "locale": acc.locale,
        "theme": acc.theme,
        "dark_mode": acc.dark_mode,
        "entitlements": ent_map,
        "created_at": acc.created_at,
    }


def _grant_entitlements(db: Session, account_id: int, item_ids: list[str], source: str):
    now = int(time.time())
    for iid in item_ids:
        if iid not in ITEM_BY_ID:
            continue
        ent = db.scalar(
            select(Entitlement).where(Entitlement.account_id == account_id, Entitlement.item_id == iid)
        )
        if ent:
            ent.remaining_uses += 1
            ent.source = source
            ent.updated_at = now
        else:
            db.add(Entitlement(account_id=account_id, item_id=iid, remaining_uses=1, source=source, updated_at=now))


def _audit(db: Session, actor: str, action: str, target_type: str, target_id: str, details: dict):
    db.add(
        AuditLog(
            actor=actor,
            action=action,
            target_type=target_type,
            target_id=target_id,
            details_json=json.dumps(details, ensure_ascii=False),
            created_at=int(time.time()),
        )
    )


def create_app(database_url: str | None = None, uploads_dir: Path | None = None) -> FastAPI:
    engine, SessionLocal = create_db(database_url)
    Base.metadata.create_all(bind=engine)
    upload_root = uploads_dir or (ROOT_NATIVE / "backend_extensions" / "uploads")
    upload_root.mkdir(parents=True, exist_ok=True)

    # Ensure default admin exists (credentials configurable via env)
    admin_user = os.environ.get("MADEL_ADMIN_USER", "admin")
    admin_pass = os.environ.get("MADEL_ADMIN_PASSWORD", "MadelAdmin@2026")
    with SessionLocal() as db:
        if not db.scalar(select(AdminUser).where(AdminUser.username == admin_user)):
            db.add(
                AdminUser(
                    username=admin_user,
                    password_hash=hash_password(admin_pass),
                    role="superadmin",
                    is_active=True,
                )
            )
            db.commit()

    app = FastAPI(title="M.ADEL Native Backend v2", version="2.5.0")

    def get_db():
        db = SessionLocal()
        try:
            yield db
        finally:
            db.close()

    def _bearer_payload(authorization: Optional[str] = Header(None)) -> dict:
        if not authorization or not authorization.lower().startswith("bearer "):
            raise HTTPException(status_code=401, detail="Missing bearer token.")
        token = authorization.split(" ", 1)[1].strip()
        try:
            return decode_token(token)
        except Exception:
            raise HTTPException(status_code=401, detail="Invalid or expired token.")

    def require_account(payload: dict = Depends(_bearer_payload), db: Session = Depends(get_db)) -> Account:
        if payload.get("role") != "user":
            raise HTTPException(status_code=403, detail="User token required.")
        acc = db.scalar(select(Account).where(Account.account_code == payload.get("sub")))
        if not acc:
            raise HTTPException(status_code=401, detail="Account not found.")
        return acc

    def require_admin(payload: dict = Depends(_bearer_payload), db: Session = Depends(get_db)) -> AdminUser:
        if payload.get("role") != "admin":
            raise HTTPException(status_code=403, detail="Administrator privileges required.")
        adm = db.scalar(select(AdminUser).where(AdminUser.username == payload.get("sub"), AdminUser.is_active == True))  # noqa: E712
        if not adm:
            raise HTTPException(status_code=401, detail="Admin account inactive.")
        return adm

    @app.get("/api/v2/health")
    def health(db: Session = Depends(get_db)):
        count = db.scalar(select(func.count(Account.id))) or 0
        return {"ok": True, "version": "2.5.0", "accounts": count}

    @app.get("/api/v2/catalog")
    def get_catalog():
        return {"grades": GRADES_CATALOG}

    @app.get("/api/v2/store")
    def get_store():
        return {
            "items": STORE_ITEMS,
            "bundles": STORE_BUNDLES,
            "custom_discount_pct": 10,
            "free_limits": {
                "diamonds": FREE_DIAMONDS,
                "chapters": FREE_CHAPTER_LIMIT,
                "tofas_tests": FREE_TOFAS_LIMIT,
            },
            "payment": {"cash_number": "01026672074"},
            "contact": {
                "whatsapp": "01020118437",
                "email": "mohamed0155for@gmail.com",
                "web": "https://profile-moo.mohamed0155for.workers.dev/",
            },
        }

    @app.post("/api/v2/accounts/register")
    def register_account(req: RegisterAccountReq, db: Session = Depends(get_db)):
        code = (req.account_code or "").strip()
        acc = db.scalar(select(Account).where(Account.account_code == code)) if code else None
        if not acc:
            while True:
                gen = f"M.Adel{secrets.randbelow(900000) + 100000}"
                if not db.scalar(select(Account).where(Account.account_code == gen)):
                    break
            acc = Account(account_code=gen, diamonds=FREE_DIAMONDS)
            db.add(acc)
            db.flush()
            db.add(WalletTransaction(account_id=acc.id, delta=FREE_DIAMONDS, reason="welcome_bonus"))
            db.commit()
            db.refresh(acc)
        token = create_token(acc.account_code, role="user")
        return {"access_token": token, "account": _serialize_account(db, acc)}

    @app.get("/api/v2/accounts/me")
    def get_me(acc: Account = Depends(require_account), db: Session = Depends(get_db)):
        txs = db.scalars(
            select(WalletTransaction)
            .where(WalletTransaction.account_id == acc.id)
            .order_by(WalletTransaction.id.desc())
            .limit(20)
        ).all()
        return {
            "account": _serialize_account(db, acc),
            "transactions": [
                {"delta": t.delta, "reason": t.reason, "reference_id": t.reference_id, "created_at": t.created_at}
                for t in txs
            ],
        }

    @app.post("/api/v2/store/quote")
    def store_quote(req: QuoteReq):
        try:
            return compute_authoritative_quote(req.items, req.bundle_id)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc))

    @app.post("/api/v2/store/redeem")
    def redeem(req: RedeemReq, acc: Account = Depends(require_account), db: Session = Depends(get_db)):
        code_str = req.code.strip().upper()
        ac = db.scalar(select(ActivationCode).where(ActivationCode.code == code_str, ActivationCode.is_active == True))  # noqa: E712
        if not ac:
            raise HTTPException(status_code=400, detail="كود التفعيل غير صحيح أو غير نشط.")
        if ac.used_count >= ac.max_uses:
            raise HTTPException(status_code=400, detail="تم استنفاد عدد مرات استخدام هذا الكود.")
        items = [i for i in json.loads(ac.items_json) if i in ITEM_BY_ID][:3]
        try:
            db.add(CodeRedemption(code_id=ac.id, account_id=acc.id))
            ac.used_count += 1
            _grant_entitlements(db, acc.id, items, source=f"code:{ac.code}")
            db.commit()
        except IntegrityError:
            db.rollback()
            raise HTTPException(status_code=409, detail="استخدمت هذا الكود بالفعل على حسابك.")
        return {
            "account": _serialize_account(db, acc),
            "unlocked_items": items,
            "unlocked_titles": [ITEM_BY_ID[i]["short"] for i in items],
        }

    @app.post("/api/v2/orders")
    def create_order(req: OrderCreateReq, acc: Account = Depends(require_account), db: Session = Depends(get_db)):
        existing = db.scalar(select(PaymentOrder).where(PaymentOrder.idempotency_key == req.idempotency_key))
        if existing:
            if existing.account_id != acc.id:
                raise HTTPException(status_code=409, detail="Duplicate idempotency key.")
            return {
                "order_id": existing.order_id,
                "status": existing.status,
                "amount_egp": existing.amount_egp,
                "duplicate": True,
            }

        try:
            quote = compute_authoritative_quote(req.items, req.bundle_id)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc))

        raw = req.screenshot_data.split(",", 1)[1] if "," in req.screenshot_data else req.screenshot_data
        try:
            img_bytes = base64.b64decode(raw, validate=True)
        except Exception:
            raise HTTPException(status_code=400, detail="Invalid screenshot base64 payload.")
        if len(img_bytes) > 6 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="Screenshot exceeds 6MB limit.")

        order_id = "ORD-" + secrets.token_hex(4).upper()
        ext = Path(req.screenshot_name).suffix.lower()
        if ext not in (".png", ".jpg", ".jpeg", ".webp"):
            ext = ".png"
        saved_name = f"{order_id}{ext}"
        (upload_root / saved_name).write_bytes(img_bytes)

        # NEVER auto-activate on screenshot upload: status is strictly "pending"
        order = PaymentOrder(
            order_id=order_id,
            idempotency_key=req.idempotency_key,
            account_id=acc.id,
            sender_phone=req.sender_phone.strip(),
            package_title=req.package_title.strip() or quote["title"],
            items_json=json.dumps(quote["items"]),
            amount_egp=quote["total"],
            screenshot_path=saved_name,
            status="pending",
        )
        db.add(order)
        db.commit()
        return {
            "order_id": order.order_id,
            "status": order.status,
            "amount_egp": order.amount_egp,
            "duplicate": False,
        }

    @app.get("/api/v2/orders/me")
    def my_orders(acc: Account = Depends(require_account), db: Session = Depends(get_db)):
        rows = db.scalars(
            select(PaymentOrder).where(PaymentOrder.account_id == acc.id).order_by(PaymentOrder.id.desc()).limit(50)
        ).all()
        return {
            "orders": [
                {
                    "order_id": o.order_id,
                    "package_title": o.package_title,
                    "amount_egp": o.amount_egp,
                    "status": o.status,
                    "review_note": o.review_note,
                    "created_at": o.created_at,
                }
                for o in rows
            ]
        }

    @app.post("/api/v2/jobs")
    def create_job(req: JobCreateReq, acc: Account = Depends(require_account), db: Session = Depends(get_db)):
        item_id = COURSE_KEY_TO_ITEM.get(req.course_key)
        mode = "demo" if req.demo else "free"
        if not req.demo and item_id:
            ent = db.scalar(
                select(Entitlement).where(
                    Entitlement.account_id == acc.id,
                    Entitlement.item_id == item_id,
                    Entitlement.remaining_uses > 0,
                )
            )
            if ent:
                ent.remaining_uses -= 1
                ent.updated_at = int(time.time())
                mode = "unlocked"

        job_id = "job_" + secrets.token_hex(6)
        rec = JobRecord(
            job_id=job_id,
            account_id=acc.id,
            course_key=req.course_key,
            label=req.course_key,
            mode=mode,
            status="queued",
            progress_pct=0,
            steps_json="[]",
            events_json=json.dumps([{"t": 0.0, "level": "info", "text": f"Job created ({mode})"}]),
        )
        db.add(rec)
        db.commit()
        return {"job_id": rec.job_id, "mode": rec.mode, "status": rec.status}

    @app.get("/api/v2/jobs")
    def list_jobs(acc: Account = Depends(require_account), db: Session = Depends(get_db)):
        rows = db.scalars(
            select(JobRecord).where(JobRecord.account_id == acc.id).order_by(JobRecord.id.desc()).limit(30)
        ).all()
        return {
            "jobs": [
                {"job_id": j.job_id, "course_key": j.course_key, "mode": j.mode, "status": j.status, "progress_pct": j.progress_pct}
                for j in rows
            ]
        }

    @app.post("/api/v2/jobs/{job_id}/cancel")
    def cancel_job(job_id: str, acc: Account = Depends(require_account), db: Session = Depends(get_db)):
        rec = db.scalar(select(JobRecord).where(JobRecord.job_id == job_id, JobRecord.account_id == acc.id))
        if not rec:
            raise HTTPException(status_code=404, detail="Job not found.")
        rec.status = "canceled"
        rec.finished_at = int(time.time())
        db.commit()
        return {"job_id": rec.job_id, "status": rec.status}

    # ======================= ADMIN API =======================

    @app.post("/api/v2/admin/login")
    def admin_login(req: AdminLoginReq, db: Session = Depends(get_db)):
        adm = db.scalar(select(AdminUser).where(AdminUser.username == req.username, AdminUser.is_active == True))  # noqa: E712
        if not adm or not verify_password(req.password, adm.password_hash):
            raise HTTPException(status_code=401, detail="Invalid administrator credentials.")
        token = create_token(adm.username, role="admin", ttl=3600 * 12)
        _audit(db, adm.username, "admin_login", "admin", adm.username, {})
        db.commit()
        return {"access_token": token, "username": adm.username, "role": adm.role}

    @app.get("/api/v2/admin/summary")
    def admin_summary(adm: AdminUser = Depends(require_admin), db: Session = Depends(get_db)):
        users = db.scalar(select(func.count(Account.id))) or 0
        pending = db.scalar(select(func.count(PaymentOrder.id)).where(PaymentOrder.status == "pending")) or 0
        approved = db.scalar(select(func.count(PaymentOrder.id)).where(PaymentOrder.status == "approved")) or 0
        revenue = db.scalar(select(func.coalesce(func.sum(PaymentOrder.amount_egp), 0)).where(PaymentOrder.status == "approved")) or 0
        return {"users": users, "pending_orders": pending, "approved_orders": approved, "revenue_egp": int(revenue)}

    @app.get("/api/v2/admin/orders")
    def admin_orders(
        status: Optional[str] = Query(None),
        adm: AdminUser = Depends(require_admin),
        db: Session = Depends(get_db),
    ):
        q = select(PaymentOrder).order_by(PaymentOrder.id.desc()).limit(100)
        if status:
            q = q.where(PaymentOrder.status == status)
        rows = db.scalars(q).all()
        out = []
        for o in rows:
            acc = db.get(Account, o.account_id)
            out.append({
                "order_id": o.order_id,
                "account_code": acc.account_code if acc else "",
                "sender_phone": o.sender_phone,
                "package_title": o.package_title,
                "items": json.loads(o.items_json),
                "amount_egp": o.amount_egp,
                "status": o.status,
                "created_at": o.created_at,
            })
        return {"orders": out}

    @app.post("/api/v2/admin/orders/{order_id}/approve")
    def admin_approve(
        order_id: str,
        req: AdminOrderDecisionReq,
        adm: AdminUser = Depends(require_admin),
        db: Session = Depends(get_db),
    ):
        order = db.scalar(select(PaymentOrder).where(PaymentOrder.order_id == order_id))
        if not order:
            raise HTTPException(status_code=404, detail="Order not found.")
        if order.status == "approved":
            raise HTTPException(status_code=409, detail="Order already approved.")
        items = json.loads(order.items_json)
        order.status = "approved"
        order.reviewed_by = adm.username
        order.review_note = req.note.strip() or "Approved"
        order.reviewed_at = int(time.time())
        _grant_entitlements(db, order.account_id, items, source=f"order:{order.order_id}")
        _audit(db, adm.username, "order_approve", "payment_order", order.order_id, {"items": items, "amount": order.amount_egp})
        db.commit()
        return {"order_id": order.order_id, "status": order.status, "unlocked_items": items}

    @app.post("/api/v2/admin/orders/{order_id}/reject")
    def admin_reject(
        order_id: str,
        req: AdminOrderDecisionReq,
        adm: AdminUser = Depends(require_admin),
        db: Session = Depends(get_db),
    ):
        order = db.scalar(select(PaymentOrder).where(PaymentOrder.order_id == order_id))
        if not order:
            raise HTTPException(status_code=404, detail="Order not found.")
        if order.status != "pending":
            raise HTTPException(status_code=409, detail="Only pending orders can be rejected.")
        order.status = "rejected"
        order.reviewed_by = adm.username
        order.review_note = req.note.strip() or "Rejected"
        order.reviewed_at = int(time.time())
        _audit(db, adm.username, "order_reject", "payment_order", order.order_id, {"reason": order.review_note})
        db.commit()
        return {"order_id": order.order_id, "status": order.status}

    @app.post("/api/v2/admin/codes")
    def admin_create_code(req: AdminCreateCodeReq, adm: AdminUser = Depends(require_admin), db: Session = Depends(get_db)):
        clean_items = [i for i in req.items if i in ITEM_BY_ID][:3]
        if not clean_items:
            raise HTTPException(status_code=400, detail="No valid items specified.")
        code_str = (req.code or f"MADEL-{secrets.token_hex(4).upper()}").strip().upper()
        ac = ActivationCode(
            code=code_str,
            items_json=json.dumps(clean_items),
            max_uses=req.max_uses,
            created_by=adm.username,
        )
        db.add(ac)
        try:
            _audit(db, adm.username, "code_create", "activation_code", code_str, {"items": clean_items, "max_uses": req.max_uses})
            db.commit()
        except IntegrityError:
            db.rollback()
            raise HTTPException(status_code=409, detail="Activation code already exists.")
        return {"code": ac.code, "items": clean_items, "max_uses": ac.max_uses}

    @app.get("/api/v2/admin/codes")
    def admin_list_codes(adm: AdminUser = Depends(require_admin), db: Session = Depends(get_db)):
        rows = db.scalars(select(ActivationCode).order_by(ActivationCode.id.desc()).limit(100)).all()
        return {
            "codes": [
                {"code": c.code, "items": json.loads(c.items_json), "used_count": c.used_count, "max_uses": c.max_uses, "is_active": c.is_active}
                for c in rows
            ]
        }

    @app.get("/api/v2/admin/audit")
    def admin_audit(adm: AdminUser = Depends(require_admin), db: Session = Depends(get_db)):
        rows = db.scalars(select(AuditLog).order_by(AuditLog.id.desc()).limit(100)).all()
        return {
            "logs": [
                {"actor": l.actor, "action": l.action, "target_type": l.target_type, "target_id": l.target_id, "details": json.loads(l.details_json), "created_at": l.created_at}
                for l in rows
            ]
        }

    admin_html = ROOT_NATIVE / "admin_panel" / "index.html"

    @app.get("/admin")
    def serve_admin():
        return FileResponse(admin_html, media_type="text/html; charset=utf-8")

    return app


app = create_app()
