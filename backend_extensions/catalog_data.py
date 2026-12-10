"""Authoritative server-side catalog, pricing, and 10% custom discount logic."""

FREE_DIAMONDS = 5
FREE_CHAPTER_LIMIT = 5
FREE_TOFAS_LIMIT = 1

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
    {"id": "pack_all_g2", "title": "JS + PY + ثقافة مالية", "items": ["js", "py", "fin"], "price": 135, "original_price": 160, "badge": "الأوفر"},
    {"id": "pack_js_tofas", "title": "JS + تجريبي (TOFAS)", "items": ["js", "tofas"], "price": 120, "original_price": 140, "badge": "أولى ثانوي"},
    {"id": "pack_real_tofas", "title": "حل وهمي ← حقيقي + تجريبي (TOFAS)", "items": ["real_fix", "tofas"], "price": 90, "original_price": 120, "badge": "خصم قوي"},
    {"id": "pack_py_fin", "title": "PY + ثقافة مالية", "items": ["py", "fin"], "price": 70, "original_price": 90, "badge": "تانية ثانوي"},
]

ITEM_BY_ID = {it["id"]: it for it in STORE_ITEMS}
BUNDLE_BY_ID = {b["id"]: b for b in STORE_BUNDLES}
COURSE_KEY_TO_ITEM = {ck: it["id"] for it in STORE_ITEMS for ck in it["course_keys"]}

GRADES_CATALOG = [
    {
        "id": "1",
        "name": "أولى ثانوي",
        "tag": "الصف الأول الثانوي",
        "is_new": False,
        "is_solo": False,
        "theme": "",
        "items": [{"key": "qureo_g1_js", "title": "جافا اسكريبت", "desc": "منهج أولى ثانوي كامل.", "kind": "course", "platforms": ["Qureo"]}],
    },
    {
        "id": "2",
        "name": "تانية ثانوي",
        "tag": "الصف الثاني الثانوي",
        "is_new": False,
        "is_solo": False,
        "theme": "",
        "items": [
            {"key": "bundle_g2", "title": "كل مواد تانية ثانوي", "desc": "جافا وبايثون وثقافة مالية.", "kind": "bundle", "platforms": ["Qureo", "SPX"]},
            {"key": "qureo_g2_js", "title": "جافا اسكريبت", "desc": "منهج تانية ثانوي كامل.", "kind": "course", "platforms": ["Qureo"]},
            {"key": "qureo_g2_py", "title": "بايثون", "desc": "منهج تانية ثانوي كامل.", "kind": "course", "platforms": ["Qureo"]},
            {"key": "spx_g2_fin", "title": "ثقافة مالية", "desc": "منصة SPX للثقافة المالية.", "kind": "course", "platforms": ["SPX"]},
        ],
    },
    {
        "id": "tofas",
        "name": "TOFAS / الحل التجريبي",
        "tag": "الصف الأول الثانوي",
        "is_new": True,
        "is_solo": True,
        "theme": "",
        "items": [
            {"key": "tofas_all", "title": "حل الكل", "desc": "JAVA_AR و JAVA_EN (١٠ نماذج).", "kind": "bundle", "platforms": ["Sprix", "portal"]},
            {"key": "tofas_java_ar", "title": "JAVA_AR — 5", "desc": "٥ نماذج جافا اسكريبت عربي.", "kind": "course", "platforms": ["Sprix", "portal"]},
            {"key": "tofas_java_en", "title": "JAVA_EN — 5", "desc": "٥ نماذج جافا اسكريبت إنجليزي.", "kind": "course", "platforms": ["Sprix", "portal"]},
        ],
    },
    {
        "id": "real_fix",
        "name": "حل امتحان محلول وهمي من بوت (حل حقيقي)",
        "tag": "إعادة حل كل الدروس والخانات والاختبارات من الأول بدون تخطي",
        "is_new": False,
        "is_solo": True,
        "theme": "danger",
        "items": [
            {"key": "bundle_real_all", "title": "حل الكل (حقيقي بدون تخطي)", "desc": "إعادة حل جافا وبايثون بدون skip.", "kind": "bundle", "platforms": ["Qureo", "FULL"]},
            {"key": "qureo_real_js", "title": "جافا اسكريبت (حل حقيقي)", "desc": "حل حقيقي كامل بدون skip.", "kind": "course", "platforms": ["Qureo", "FULL"]},
            {"key": "qureo_real_py", "title": "بايثون (حل حقيقي)", "desc": "حل حقيقي كامل بدون skip.", "kind": "course", "platforms": ["Qureo", "FULL"]},
        ],
    },
]


def compute_authoritative_quote(item_ids: list[str], bundle_id: str | None = None) -> dict:
    if bundle_id and bundle_id in BUNDLE_BY_ID:
        b = BUNDLE_BY_ID[bundle_id]
        return {
            "items": list(b["items"]),
            "subtotal": b["original_price"],
            "discount": b["original_price"] - b["price"],
            "total": b["price"],
            "title": b["title"],
        }
    unique = []
    for iid in item_ids:
        if iid in ITEM_BY_ID and iid not in unique:
            unique.append(iid)
    if not unique:
        raise ValueError("يجب اختيار مادة واحدة على الأقل.")
    subtotal = sum(ITEM_BY_ID[i]["price"] for i in unique)
    discount = round(subtotal * 0.10) if len(unique) >= 2 else 0
    return {
        "items": unique,
        "subtotal": subtotal,
        "discount": discount,
        "total": subtotal - discount,
        "title": " + ".join(ITEM_BY_ID[i]["short"] for i in unique),
    }
