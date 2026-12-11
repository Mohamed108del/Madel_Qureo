"""متجر حَلّها: الرصيد، أكواد الحسابات (M.Adel...)، أكواد التفعيل، وطلبات الدفع كاش + إرسال الإيميل."""

import json
import mimetypes
import os
import secrets
import smtplib
import threading
import time
from email.message import EmailMessage
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
_WRITABLE_DIR = Path("/tmp/madel_qureo") if os.environ.get("VERCEL") else BASE_DIR
_WRITABLE_DIR.mkdir(parents=True, exist_ok=True)
DATA_PATH = _WRITABLE_DIR / "store_data.json"
UPLOADS_DIR = _WRITABLE_DIR / "uploads"
ENV_PATH = BASE_DIR / ".env"

_LOCK = threading.Lock()

CASH_NUMBER = "01026672074"
ADMIN_EMAIL = "mohamed0155for@gmail.com"
SUPPORT_WHATSAPP = "01020118437"
SUPPORT_WEB = "https://profile-moo.mohamed0155for.workers.dev/"

FREE_DIAMONDS = 5
FREE_CHAPTER_LIMIT = 5
FREE_TOFAS_LIMIT = 1
WEEKLY_DURATION_SEC = 7 * 24 * 3600
WEEKLY_SOLVE_LIMIT = 10000
WEEKLY_PRICE = 1000

STORE_ITEMS = [
    {
        "id": "js",
        "title": "مادة JavaScript — حل حقيقي",
        "short": "JS",
        "price": 70,
        "course_keys": ["qureo_g1_js", "qureo_g2_js"],
        "desc": "حل كامل وحقيقي لكل فصول واختبارات ومراجعات جافا اسكريبت.",
    },
    {
        "id": "py",
        "title": "مادة Python — حل حقيقي",
        "short": "PY",
        "price": 50,
        "course_keys": ["qureo_g2_py"],
        "desc": "حل كامل وحقيقي لكل فصول واختبارات بايثون.",
    },
    {
        "id": "fin",
        "title": "مادة الثقافة المالية — حل حقيقي",
        "short": "ثقافة مالية",
        "price": 40,
        "course_keys": ["spx_g2_fin"],
        "desc": "حل كامل وحقيقي لكل عناصر الثقافة المالية على SPX.",
    },
    {
        "id": "tofas",
        "title": "امتحان TOFAS التجريبي (عربي + إنجليزي)",
        "short": "TOFAS",
        "price": 70,
        "course_keys": ["tofas_all", "tofas_java_ar", "tofas_java_en"],
        "desc": "حل كل نماذج JAVA_AR (5) و JAVA_EN (5) بالكامل.",
    },
    {
        "id": "real_fix",
        "title": "حل اختبار محلول ببوت وهمي ← حل حقيقي",
        "short": "حل حقيقي",
        "price": 50,
        "course_keys": ["bundle_real_all", "qureo_real_js", "qureo_real_py"],
        "desc": "إعادة حل كل الدروس والخانات الفارغة والاختبارات من الأول بدون skip.",
    },
]

STORE_BUNDLES = [
    {
        "id": "pack_all_g2",
        "title": "JS + PY + ثقافة مالية",
        "items": ["js", "py", "fin"],
        "price": 135,
        "original_price": 160,
        "badge": "الأوفر",
    },
    {
        "id": "pack_js_tofas",
        "title": "JS + تجريبي (TOFAS)",
        "items": ["js", "tofas"],
        "price": 120,
        "original_price": 140,
        "badge": "أولى ثانوي",
    },
    {
        "id": "pack_real_tofas",
        "title": "حل وهمي ← حقيقي + تجريبي (TOFAS)",
        "items": ["real_fix", "tofas"],
        "price": 90,
        "original_price": 120,
        "badge": "خصم قوي",
    },
    {
        "id": "pack_py_fin",
        "title": "PY + ثقافة مالية",
        "items": ["py", "fin"],
        "price": 70,
        "original_price": 90,
        "badge": "تانية ثانوي",
    },
    {
        "id": "pack_weekly_vip",
        "title": "الباقة الأسبوعية VIP — حل أي امتحان +10,000 مرة",
        "items": ["weekly_vip"],
        "price": WEEKLY_PRICE,
        "original_price": 1500,
        "badge": "VIP · 7 أيام",
        "is_weekly": True,
        "duration_days": 7,
        "solve_limit": WEEKLY_SOLVE_LIMIT,
    },
]

ITEM_BY_ID = {it["id"]: it for it in STORE_ITEMS}
BUNDLE_BY_ID = {b["id"]: b for b in STORE_BUNDLES}
COURSE_KEY_TO_ITEM = {}
for _it in STORE_ITEMS:
    for _ck in _it["course_keys"]:
        COURSE_KEY_TO_ITEM[_ck] = _it["id"]


def _load_dotenv():
    """تحميل ملف .env اختيارياً لقراءة GMAIL_APP_PASSWORD بدون مكتبات إضافية."""
    if not ENV_PATH.exists():
        return
    try:
        for raw in ENV_PATH.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            k = k.strip()
            v = v.strip().strip('"').strip("'")
            if k and k not in os.environ:
                os.environ[k] = v
    except OSError:
        pass


_load_dotenv()


def _default_data():
    return {
        "accounts": {},
        "codes": {
            # أكواد تجريبية/افتراضية للمطور (يمكن إضافة أي أكواد جديدة في store_data.json)
            "MADEL-DEMO-JS": {"items": ["js"], "max_uses": 5, "used_by": []},
            "MADEL-DEMO-ALL3": {"items": ["js", "py", "fin"], "max_uses": 5, "used_by": []},
            "MADEL-DEMO-TOFAS": {"items": ["tofas"], "max_uses": 5, "used_by": []},
            "MADEL-DEMO-WEEKLY": {"items": ["weekly_vip"], "max_uses": 5, "used_by": []},
        },
        "orders": [],
    }


def _read_locked():
    if DATA_PATH.exists():
        try:
            d = json.loads(DATA_PATH.read_text(encoding="utf-8"))
            if isinstance(d, dict):
                d.setdefault("accounts", {})
                d.setdefault("codes", {})
                d.setdefault("orders", [])
                return d
        except (json.JSONDecodeError, OSError):
            pass
    d = _default_data()
    _write_locked(d)
    return d


def _write_locked(data):
    try:
        DATA_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    except OSError:
        pass


def _new_account_code(existing):
    while True:
        code = f"M.Adel{secrets.randbelow(900000) + 100000}"
        if code not in existing:
            return code


def _is_weekly_active(acc):
    if not acc:
        return False
    until = int(acc.get("weekly_pass_until") or 0)
    rem = int(acc.get("weekly_remaining") or 0)
    return until > int(time.time()) and rem > 0


def _activate_weekly_pass(acc):
    now = int(time.time())
    current_until = int(acc.get("weekly_pass_until") or 0)
    base_ts = current_until if current_until > now else now
    acc["weekly_pass_until"] = base_ts + WEEKLY_DURATION_SEC
    acc["weekly_remaining"] = int(acc.get("weekly_remaining") or 0) + WEEKLY_SOLVE_LIMIT


def get_or_create_account(account_code=None):
    with _LOCK:
        data = _read_locked()
        accounts = data["accounts"]
        if account_code and account_code in accounts:
            acc = accounts[account_code]
            out = dict(acc)
            out["weekly_active"] = _is_weekly_active(acc)
            out["server_now"] = int(time.time())
            return out
        code = (
            account_code
            if (account_code and account_code.startswith("M.Adel") and 8 <= len(account_code) <= 24)
            else _new_account_code(accounts)
        )
        acc = {
            "code": code,
            "diamonds": FREE_DIAMONDS,
            "unlocks": {},  # item_id -> remaining_uses (e.g. 1)
            "weekly_pass_until": 0,
            "weekly_remaining": 0,
            "created_at": int(time.time()),
        }
        accounts[code] = acc
        _write_locked(data)
        out = dict(acc)
        out["weekly_active"] = False
        out["server_now"] = int(time.time())
        return out


def public_store_config(account_code=None):
    acc = get_or_create_account(account_code)
    return {
        "account": acc,
        "items": STORE_ITEMS,
        "bundles": STORE_BUNDLES,
        "custom_discount_pct": 10,
        "free_limits": {
            "diamonds": FREE_DIAMONDS,
            "chapters": FREE_CHAPTER_LIMIT,
            "tofas_tests": FREE_TOFAS_LIMIT,
        },
        "payment": {
            "cash_number": CASH_NUMBER,
            "email": ADMIN_EMAIL,
        },
        "contact": {
            "whatsapp": SUPPORT_WHATSAPP,
            "email": ADMIN_EMAIL,
            "web": SUPPORT_WEB,
        },
    }


def calculate_custom_price(item_ids):
    unique = []
    for iid in item_ids:
        if iid in ITEM_BY_ID and iid not in unique:
            unique.append(iid)
    subtotal = sum(ITEM_BY_ID[i]["price"] for i in unique)
    discount = round(subtotal * 0.10) if len(unique) >= 2 else 0
    return {
        "items": unique,
        "subtotal": subtotal,
        "discount": discount,
        "total": subtotal - discount,
    }


def redeem_code(account_code, raw_code, chosen_items=None):
    """تفعيل كود (مادة واحدة أو حتى 3 مواد بكود واحد — حل مرة واحدة)."""
    code_key = (raw_code or "").strip().upper()
    if not code_key:
        raise ValueError("اكتب كود التفعيل الأول.")

    with _LOCK:
        data = _read_locked()
        acc = data["accounts"].get(account_code)
        if not acc:
            account_code = _new_account_code(data["accounts"])
            acc = {
                "code": account_code,
                "diamonds": FREE_DIAMONDS,
                "unlocks": {},
                "created_at": int(time.time()),
            }
            data["accounts"][account_code] = acc

        entry = data["codes"].get(code_key)
        linked_order = None
        for o in data["orders"]:
            if (o.get("activation_code") or "").upper() == code_key:
                linked_order = o
                break

        if not entry and linked_order:
            entry = {
                "items": [i for i in (linked_order.get("items") or []) if i in ITEM_BY_ID],
                "max_uses": 1,
                "used_by": [linked_order["account_code"]] if linked_order.get("status") == "approved" else [],
                "order_id": linked_order.get("order_id"),
            }
            data["codes"][code_key] = entry

        if not entry:
            raise ValueError("كود التفعيل غير صحيح أو منتهي الصلاحية.")

        used_by = entry.setdefault("used_by", [])
        max_uses = int(entry.get("max_uses", 1))
        if account_code in used_by:
            # إذا كان الطلب تم تفعيله تلقائيًا بالفعل لنفس الحساب من الإيميل
            if linked_order and linked_order.get("account_code") == account_code and linked_order.get("status") == "approved":
                items = [i for i in (entry.get("items") or []) if i in ITEM_BY_ID]
                return {
                    "account": dict(acc),
                    "unlocked_items": items,
                    "unlocked_titles": [ITEM_BY_ID[i]["short"] for i in items],
                }
            raise ValueError("استخدمت الكود ده قبل كده على حسابك.")
        if len(used_by) >= max_uses:
            raise ValueError("الكود ده تم استخدامه بالكامل.")

        # الكود يفتح المواد المحددة فيه، أو حتى 3 مواد يختارها المستخدم لو كان كود مفتوح ("any")
        raw_items = entry.get("items") or []
        if "weekly_vip" in raw_items:
            _activate_weekly_pass(acc)
            used_by.append(account_code)
            if linked_order and linked_order.get("status") != "approved":
                linked_order["status"] = "approved"
                linked_order["approved_at"] = int(time.time())
            _write_locked(data)
            out_acc = dict(acc)
            out_acc["weekly_active"] = True
            out_acc["server_now"] = int(time.time())
            return {
                "account": out_acc,
                "unlocked_items": ["weekly_vip"],
                "unlocked_titles": ["الباقة الأسبوعية VIP (+10,000 حل · 7 أيام)"],
            }

        items = raw_items
        if items == ["any"] or items == "any":
            picked = [i for i in (chosen_items or []) if i in ITEM_BY_ID][:3]
            if not picked:
                raise ValueError("اختار من ١ إلى ٣ مواد لتفعيلها بالكود.")
            items = picked
        else:
            items = [i for i in items if i in ITEM_BY_ID][:3]

        unlocks = acc.setdefault("unlocks", {})
        for iid in items:
            unlocks[iid] = int(unlocks.get(iid, 0)) + 1

        used_by.append(account_code)
        if linked_order and linked_order.get("status") != "approved":
            linked_order["status"] = "approved"
            linked_order["approved_at"] = int(time.time())
        _write_locked(data)
        out_acc = dict(acc)
        out_acc["weekly_active"] = _is_weekly_active(acc)
        out_acc["server_now"] = int(time.time())
        return {
            "account": out_acc,
            "unlocked_items": items,
            "unlocked_titles": [ITEM_BY_ID[i]["short"] for i in items],
        }


def is_course_unlocked(account_code, course_key):
    if not account_code:
        return False
    with _LOCK:
        data = _read_locked()
        acc = data["accounts"].get(account_code)
        if not acc:
            return False
        if _is_weekly_active(acc):
            return True
        item_id = COURSE_KEY_TO_ITEM.get(course_key)
        if not item_id:
            return False
        return int((acc.get("unlocks") or {}).get(item_id, 0)) > 0


def consume_course_unlock(account_code, course_key):
    """خصم استخدام واحد بعد بدء الحل المفعّل (من الباقة الأسبوعية أو الاستخدام الفردي)."""
    if not account_code:
        return False
    with _LOCK:
        data = _read_locked()
        acc = data["accounts"].get(account_code)
        if not acc:
            return False
        if _is_weekly_active(acc):
            acc["weekly_remaining"] = max(0, int(acc.get("weekly_remaining") or 0) - 1)
            _write_locked(data)
            return True
        item_id = COURSE_KEY_TO_ITEM.get(course_key)
        if not item_id:
            return False
        unlocks = acc.setdefault("unlocks", {})
        rem = int(unlocks.get(item_id, 0))
        if rem <= 0:
            return False
        if rem == 1:
            unlocks.pop(item_id, None)
        else:
            unlocks[item_id] = rem - 1
        _write_locked(data)
        return True


def _send_payment_email(order, image_path=None, base_url=""):
    _load_dotenv()
    gmail_user = os.environ.get("GMAIL_USER", ADMIN_EMAIL).strip()
    gmail_pass = os.environ.get("GMAIL_APP_PASSWORD", "").strip()
    if not gmail_pass:
        return False, "GMAIL_APP_PASSWORD غير مضبوط في السيرفر (تم حفظ الطلب محليًا)."

    public_base = (os.environ.get("PUBLIC_BASE_URL") or base_url or "http://127.0.0.1:8085").rstrip("/")
    approve_url = f"{public_base}/api/store/approve/{order['order_id']}/{order['approve_token']}"

    msg = EmailMessage()
    msg["Subject"] = f"[حَلّها — طلب دفع كاش] {order['order_id']} — {order['amount']} ج"
    msg["From"] = gmail_user
    msg["To"] = ADMIN_EMAIL

    plain_body = (
        f"طلب دفع جديد على موقع حَلّها:\n"
        f"──────────────────────────\n"
        f"رقم الطلب: {order['order_id']}\n"
        f"كود الحساب: {order['account_code']}\n"
        f"الرقم المحوّل منه: {order['sender_phone']}\n"
        f"المبلغ: {order['amount']} ج\n"
        f"الباقة / المواد: {order['package_title']}\n"
        f"كود التفعيل المجهّز: {order['activation_code']}\n"
        f"الوقت: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(order['created_at']))}\n\n"
        f"للتفعيل التلقائي الفوري في الموقع اضغط الرابط:\n{approve_url}\n"
    )
    msg.set_content(plain_body)

    html_body = f"""<!doctype html>
<html lang="ar" dir="rtl">
<body style="margin:0;padding:24px;background:#0a090d;color:#f5f0f2;font-family:Tahoma,Arial,sans-serif;">
  <div style="max-width:520px;margin:0 auto;background:#130e15;border:1px solid #5c1d2e;padding:22px;">
    <p style="margin:0 0 6px;color:#fb7185;font-size:12px;font-weight:bold;">// حَلّها — طلب دفع فودافون كاش</p>
    <h2 style="margin:0 0 16px;color:#ffffff;font-size:20px;">طلب جديد #{order['order_id']}</h2>
    <table style="width:100%;border-collapse:collapse;font-size:14px;margin-bottom:18px;">
      <tr><td style="padding:8px 0;color:#b8a5ad;border-bottom:1px solid #261a21;">كود الحساب</td><td style="padding:8px 0;color:#ffffff;font-weight:bold;border-bottom:1px solid #261a21;direction:ltr;text-align:left;">{order['account_code']}</td></tr>
      <tr><td style="padding:8px 0;color:#b8a5ad;border-bottom:1px solid #261a21;">الرقم المحوّل منه</td><td style="padding:8px 0;color:#ffffff;font-weight:bold;border-bottom:1px solid #261a21;direction:ltr;text-align:left;">{order['sender_phone']}</td></tr>
      <tr><td style="padding:8px 0;color:#b8a5ad;border-bottom:1px solid #261a21;">الباقة / المواد</td><td style="padding:8px 0;color:#ffffff;font-weight:bold;border-bottom:1px solid #261a21;">{order['package_title']}</td></tr>
      <tr><td style="padding:8px 0;color:#b8a5ad;border-bottom:1px solid #261a21;">المبلغ</td><td style="padding:8px 0;color:#fbbf24;font-weight:bold;font-size:16px;border-bottom:1px solid #261a21;">{order['amount']} ج</td></tr>
      <tr><td style="padding:8px 0;color:#b8a5ad;">كود التفعيل المجهّز</td><td style="padding:8px 0;color:#34d399;font-weight:bold;direction:ltr;text-align:left;">{order['activation_code']}</td></tr>
    </table>
    <div style="text-align:center;margin:20px 0 12px;">
      <a href="{approve_url}" style="display:inline-block;padding:13px 26px;background:#10b981;color:#031910;text-decoration:none;font-weight:bold;font-size:15px;border:1px solid #bbf7d0;">
        ✓ إرسال الكود وتفعيله تلقائيًا في الموقع
      </a>
    </div>
    <p style="margin:12px 0 0;color:#8e7d86;font-size:12px;text-align:center;">
      بمجرد الضغط على الزر سيتم تفعيل الباقة تلقائيًا على حساب الطالب <strong>{order['account_code']}</strong> وتظهر له شارة (مفعّل) فورًا.
    </p>
  </div>
</body>
</html>"""
    msg.add_alternative(html_body, subtype="html")

    if image_path and Path(image_path).exists():
        raw = Path(image_path).read_bytes()
        ctype, _ = mimetypes.guess_type(str(image_path))
        maintype, subtype = (ctype.split("/", 1) if ctype and "/" in ctype else ("image", "png"))
        msg.add_attachment(raw, maintype=maintype, subtype=subtype, filename=Path(image_path).name)

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=20) as smtp:
            smtp.login(gmail_user, gmail_pass)
            smtp.send_message(msg)
        return True, "تم إرسال الطلب وصورة الإيصال إلى الإيميل بنجاح."
    except Exception as exc:
        return False, f"تم حفظ الطلب، لكن تعذّر إرسال الإيميل: {exc}"


def submit_payment_order(account_code, sender_phone, package_title, amount, items, note, filename, image_bytes, base_url=""):
    UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
    order_id = "ORD-" + secrets.token_hex(4).upper()
    approve_token = secrets.token_urlsafe(18)
    activation_code = "MADEL-" + secrets.token_hex(3).upper()
    saved_path = None
    if image_bytes:
        ext = Path(filename or "receipt.png").suffix.lower()
        if ext not in (".png", ".jpg", ".jpeg", ".webp"):
            ext = ".png"
        saved_path = UPLOADS_DIR / f"{order_id}{ext}"
        saved_path.write_bytes(image_bytes)

    clean_items = [i for i in (items or []) if i in ITEM_BY_ID or i == "weekly_vip"][:3]
    order = {
        "order_id": order_id,
        "approve_token": approve_token,
        "activation_code": activation_code,
        "status": "pending",
        "account_code": account_code,
        "sender_phone": sender_phone,
        "package_title": package_title,
        "amount": amount,
        "items": clean_items,
        "note": note,
        "screenshot": str(saved_path.name) if saved_path else None,
        "created_at": int(time.time()),
        "email_sent": False,
    }

    email_ok, email_msg = _send_payment_email(order, saved_path, base_url=base_url)
    order["email_sent"] = email_ok

    with _LOCK:
        data = _read_locked()
        data["orders"].append(order)
        data["codes"][activation_code] = {
            "items": clean_items,
            "max_uses": 1,
            "used_by": [],
            "order_id": order_id,
        }
        if len(data["orders"]) > 500:
            del data["orders"][: len(data["orders"]) - 500]
        _write_locked(data)

    return {
        "ok": True,
        "order_id": order_id,
        "email_sent": email_ok,
        "message": (
            "تم إرسال طلب الدفع وصورة الإيصال للمطور! سيتم التفعيل تلقائيًا على حسابك فور المراجعة."
            if email_ok
            else "تم استلام طلب الدفع وحفظ الإيصال بنجاح. تواصل معنا على واتساب لتسريع التفعيل."
        ),
        "email_note": email_msg,
    }


def approve_payment_order(order_id, token):
    """تأكيد طلب الدفع من رابط الإيميل وتفعيل المواد تلقائيًا على حساب الطالب."""
    with _LOCK:
        data = _read_locked()
        target = None
        for o in data["orders"]:
            if o.get("order_id") == order_id:
                target = o
                break
        if not target:
            raise ValueError("الطلب غير موجود.")
        if not token or target.get("approve_token") != token:
            raise ValueError("رابط التفعيل غير صالح.")
        if target.get("status") == "approved":
            return {
                "already_approved": True,
                "order_id": order_id,
                "account_code": target["account_code"],
                "activation_code": target.get("activation_code", ""),
                "unlocked_titles": [ITEM_BY_ID[i]["short"] for i in target.get("items", []) if i in ITEM_BY_ID],
            }

        account_code = target["account_code"]
        acc = data["accounts"].get(account_code)
        if not acc:
            acc = {
                "code": account_code,
                "diamonds": FREE_DIAMONDS,
                "unlocks": {},
                "created_at": int(time.time()),
            }
            data["accounts"][account_code] = acc

        raw_items = target.get("items", [])
        if "weekly_vip" in raw_items:
            _activate_weekly_pass(acc)
            unlocked_titles = ["الباقة الأسبوعية VIP (+10,000 حل · 7 أيام)"]
            code_items = ["weekly_vip"]
        else:
            unlocks = acc.setdefault("unlocks", {})
            items = [i for i in raw_items if i in ITEM_BY_ID]
            for iid in items:
                unlocks[iid] = int(unlocks.get(iid, 0)) + 1
            unlocked_titles = [ITEM_BY_ID[i]["short"] for i in items]
            code_items = items

        code_str = target.get("activation_code")
        if code_str:
            data["codes"][code_str] = {
                "items": code_items,
                "max_uses": 1,
                "used_by": [account_code],
                "order_id": order_id,
            }

        target["status"] = "approved"
        target["approved_at"] = int(time.time())
        _write_locked(data)
        return {
            "already_approved": False,
            "order_id": order_id,
            "account_code": account_code,
            "activation_code": code_str or "",
            "unlocked_titles": unlocked_titles,
        }
