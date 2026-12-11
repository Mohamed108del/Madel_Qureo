"""حَلّها — خدمة الويب.

FastAPI صغيرة: بتخدم الواجهة الثابتة (مفيش build step) وبتشغّل محرّكات الحل
في خيوط منفصلة، والواجهة بتتابع التقدم بـ polling كل أقل من ثانية.

مفيش هنا أي لوحة تحكم ولا مستخدمين ولا صلاحيات ولا حدود استخدام:
أي طالب يفتح الصفحة ويبدأ على طول.
"""

import base64
import json
import os
import time
from pathlib import Path
from typing import List, Optional

import uvicorn
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, PlainTextResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

import catalog
import store
from jobs import MAX_RUNNING, JobManager, mask_student

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

manager = JobManager()

app = FastAPI(
    title="حَلّها",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)


class StartRequest(BaseModel):
    course_key: str = Field(..., min_length=1, max_length=40)
    student_id: str = Field("", max_length=64)
    password: str = Field("", max_length=256)
    demo: bool = False
    account_code: str = Field("", max_length=32)


class RedeemRequest(BaseModel):
    account_code: str = Field("", max_length=32)
    code: str = Field(..., min_length=2, max_length=64)
    chosen_items: Optional[List[str]] = None


class PayRequest(BaseModel):
    account_code: str = Field("", max_length=32)
    sender_phone: str = Field(..., min_length=8, max_length=24)
    package_title: str = Field(..., min_length=1, max_length=200)
    amount: int = Field(..., ge=1, le=10000)
    items: List[str] = Field(default_factory=list)
    note: str = Field("", max_length=300)
    screenshot_name: str = Field("", max_length=120)
    screenshot_data: str = Field("", max_length=9_000_000)


@app.middleware("http")
async def headers_middleware(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-Robots-Tag"] = "index, follow, max-image-preview:large, max-snippet:-1"
    path = request.url.path
    if path.startswith("/api/store/approve/"):
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; style-src 'unsafe-inline'; base-uri 'none'; frame-ancestors 'none'"
        )
    else:
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; script-src 'self'; style-src 'self'; "
            "img-src 'self' data:; font-src 'self'; connect-src 'self'; "
            "base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
        )
    if path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    elif path.startswith(("/static/fonts", "/static/css", "/static/js")):
        response.headers["Cache-Control"] = "public, max-age=86400"
    return response


@app.exception_handler(RequestValidationError)
async def validation_handler(request: Request, exc: RequestValidationError):
    return JSONResponse({"detail": "البيانات المرسلة ناقصة أو غير صحيحة."}, status_code=422)


@app.get("/api/catalog")
def get_catalog():
    return catalog.public_catalog()


@app.get("/api/store")
def get_store(account_code: str = Query("", max_length=32)):
    return store.public_store_config(account_code.strip() or None)


@app.post("/api/store/redeem")
def post_redeem(payload: RedeemRequest):
    try:
        return store.redeem_code(
            payload.account_code.strip() or None,
            payload.code,
            payload.chosen_items,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/store/pay")
def post_pay(payload: PayRequest, request: Request):
    phone = payload.sender_phone.strip()
    if len(phone) < 10:
        raise HTTPException(status_code=400, detail="اكتب رقم المحفظة المحوّل منها بشكل صحيح.")

    img_bytes = b""
    if payload.screenshot_data:
        raw = payload.screenshot_data
        if "," in raw:
            raw = raw.split(",", 1)[1]
        try:
            img_bytes = base64.b64decode(raw, validate=True)
        except Exception:
            raise HTTPException(status_code=400, detail="صورة الإيصال غير صالحة. جرّب ترفعها تاني.")
        if len(img_bytes) > 6 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="حجم الصورة كبير جدًا (الحد الأقصى 6 ميجا).")

    acc = store.get_or_create_account(payload.account_code.strip() or None)
    return store.submit_payment_order(
        account_code=acc["code"],
        sender_phone=phone,
        package_title=payload.package_title.strip(),
        amount=payload.amount,
        items=payload.items,
        note="",
        filename=payload.screenshot_name.strip() or "receipt.png",
        image_bytes=img_bytes,
        base_url=str(request.base_url),
    )


@app.get("/api/store/approve/{order_id}/{token}", response_class=HTMLResponse)
def approve_order(order_id: str, token: str):
    try:
        res = store.approve_payment_order(order_id, token)
    except ValueError as exc:
        return HTMLResponse(
            f"""<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>خطأ</title></head>
            <body style="margin:0;min-height:100vh;display:grid;place-items:center;background:#08070a;color:#fda4af;font-family:Tahoma,Arial,sans-serif;padding:20px;">
            <div style="max-width:420px;width:100%;background:#130e15;border:1px solid #5c1d2e;padding:24px;text-align:center;">
              <h2 style="margin:0 0 8px;">تعذّر التفعيل</h2>
              <p style="margin:0;color:#b8a5ad;">{exc}</p>
            </div></body></html>""",
            status_code=400,
        )

    titles = " + ".join(res["unlocked_titles"]) or "الباقة"
    heading = "الطلب مفعّل بالفعل ✓" if res["already_approved"] else "تم التفعيل تلقائيًا بنجاح ✓"
    return HTMLResponse(
        f"""<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>تفعيل الطلب</title></head>
        <body style="margin:0;min-height:100vh;display:grid;place-items:center;background:#08070a;color:#f5f0f2;font-family:Tahoma,Arial,sans-serif;padding:20px;">
          <div style="max-width:440px;width:100%;background:#110c11;border:1px solid #10b981;padding:26px;text-align:center;box-shadow:0 0 36px -12px rgba(16,185,129,0.75);">
            <div style="width:52px;height:52px;margin:0 auto 14px;display:grid;place-items:center;background:rgba(16,185,129,0.16);border:1px solid #34d399;color:#34d399;font-size:26px;font-weight:bold;">✓</div>
            <h1 style="margin:0 0 10px;font-size:21px;color:#34d399;">{heading}</h1>
            <p style="margin:0 0 14px;color:#b8a5ad;font-size:14px;">تم تفعيل <strong style="color:#fff;">{titles}</strong> على حساب الطالب تلقائيًا في الموقع.</p>
            <div style="background:#08070a;border:1px solid #2d1e25;padding:12px;margin-bottom:14px;font-size:13px;line-height:1.9;">
              <div>رقم الطلب: <strong style="color:#fff;">{res['order_id']}</strong></div>
              <div>حساب الطالب: <strong style="color:#fb7185;direction:ltr;display:inline-block;">{res['account_code']}</strong></div>
              <div>كود التفعيل: <strong style="color:#34d399;direction:ltr;display:inline-block;">{res['activation_code']}</strong></div>
            </div>
            <p style="margin:0;color:#7d6972;font-size:12px;">ستظهر شارة (مفعّل) للطالب فورًا في الموقع.</p>
          </div>
        </body></html>"""
    )


def _prepare_job(payload: StartRequest):
    if manager.running_count() >= MAX_RUNNING:
        raise HTTPException(
            status_code=429,
            detail="الخدمة مشغولة بعمليات تانية دلوقتي. استنى دقيقة وجرّب تاني.",
        )
    try:
        label, plan = catalog.build_plan(payload.course_key)
    except KeyError:
        raise HTTPException(status_code=400, detail="المادة المختارة غير معروفة.")

    account_code = (payload.account_code or "").strip()
    consumed_items = set()
    for task in plan:
        unlocked = store.is_course_unlocked(account_code, task["key"])
        task["unlocked"] = unlocked
        if unlocked:
            task["max_chapters"] = None
            if not payload.demo:
                iid = store.COURSE_KEY_TO_ITEM.get(task["key"])
                if iid and iid not in consumed_items:
                    store.consume_course_unlock(account_code, task["key"])
                    consumed_items.add(iid)
        else:
            task["max_chapters"] = (
                store.FREE_TOFAS_LIMIT if task["engine"] == "tofas" else store.FREE_CHAPTER_LIMIT
            )

    if payload.demo:
        return manager.create(plan, demo=True, label=label), None, None

    student_id = (payload.student_id or "").strip()
    password = payload.password or ""
    if len(student_id) < 4:
        raise HTTPException(status_code=400, detail="اكتب كود الطالب صح (٤ أرقام على الأقل).")
    if not password:
        raise HTTPException(status_code=400, detail="اكتب كلمة المرور.")

    job = manager.create(plan, demo=False, label=label, masked_student=mask_student(student_id))
    return job, student_id, password


@app.post("/api/jobs")
def start_job(payload: StartRequest):
    job, student_id, password = _prepare_job(payload)
    manager.start(job, student_id, password)
    return {"job_id": job.id, "demo": job.demo, "label": job.label}


@app.post("/api/jobs/stream")
def stream_job(payload: StartRequest):
    job, student_id, password = _prepare_job(payload)
    worker = manager.start(job, student_id, password)

    def _event_stream():
        last_sent = 0.0
        yield json.dumps(job.snapshot(), ensure_ascii=False) + "\n"
        while worker.is_alive() or job.status == "running":
            job._changed.wait(timeout=0.45)
            job._changed.clear()
            now = time.time()
            if job.status == "running" and now - last_sent < 0.25:
                continue
            last_sent = now
            yield json.dumps(job.snapshot(), ensure_ascii=False) + "\n"
            if job.status != "running":
                break
        if job.status == "running":
            worker.join(timeout=2)
        yield json.dumps(job.snapshot(), ensure_ascii=False) + "\n"

    return StreamingResponse(
        _event_stream(),
        media_type="application/x-ndjson",
        headers={
            "Cache-Control": "no-cache, no-transform",
            "X-Accel-Buffering": "no",
        },
    )


@app.get("/api/jobs/{job_id}")
def get_job(job_id: str):
    snap = manager.get_snapshot(job_id)
    if snap is None:
        raise HTTPException(status_code=404, detail="العملية مش موجودة أو انتهت صلاحيتها.")
    return snap


@app.post("/api/jobs/{job_id}/cancel")
def cancel_job(job_id: str):
    job = manager.get(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="العملية مش موجودة أو انتهت صلاحيتها.")
    if job.status == "running":
        job.cancel()
        job.log("warn", "تم إرسال طلب إيقاف، جاري الإنهاء…")
    return {"job_id": job.id, "status": job.status}


@app.get("/healthz")
def healthz():
    return {"ok": True, "running": manager.running_count()}


@app.get("/robots.txt", response_class=PlainTextResponse)
def robots(request: Request):
    base = str(request.base_url).rstrip("/")
    return f"User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n"


@app.get("/sitemap.xml", response_class=PlainTextResponse)
def sitemap(request: Request):
    base = str(request.base_url).rstrip("/")
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f'  <url><loc>{base}/</loc><changefreq>daily</changefreq><priority>1.0</priority></url>\n'
        "</urlset>\n"
    )
    return PlainTextResponse(xml, media_type="application/xml")


@app.get("/")
def index():
    return FileResponse(
        STATIC_DIR / "index.html",
        media_type="text/html; charset=utf-8",
        headers={"Cache-Control": "no-cache"},
    )


app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


if __name__ == "__main__":
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "8000")),
        log_level="info",
    )
