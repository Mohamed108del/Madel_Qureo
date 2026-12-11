"""كتالوج المواد: اللي الموقع بيعرضه للطالب، وإزاي بيتحول لخطة تنفيذ.

كل مادة مربوطة بمحرّك (qureo أو spx) وباسم المادة داخل المحرّك.
مفيش هنا أي حد أو صلاحية: أي طالب يقدر يختار أي مادة.
"""

GRADES = [
    {"id": 1, "name": "أولى ثانوي", "tag": "الصف الأول الثانوي"},
    {"id": 2, "name": "تانية ثانوي", "tag": "الصف الثاني الثانوي"},
    {"id": "tofas", "name": "TOFAS / الحل التجريبي", "tag": "الصف الأول الثانوي", "is_new": True, "is_solo": True},
    {
        "id": "real_fix",
        "name": "حل امتحان محلول وهمي من بوت (حل حقيقي)",
        "tag": "إعادة حل كل الدروس والخانات والاختبارات من الأول بدون تخطي",
        "theme": "danger",
        "is_solo": True,
    },
]

COURSES = {
    "qureo_g1_js": {
        "key": "qureo_g1_js",
        "grade": 1,
        "engine": "qureo",
        "course": "javascript",
        "title": "جافا اسكريبت",
        "platform": "Qureo",
        "desc": "منهج أولى ثانوي كامل: دروس واختبارات ومراجعات.",
    },
    "qureo_g2_js": {
        "key": "qureo_g2_js",
        "grade": 2,
        "engine": "qureo",
        "course": "javascript",
        "title": "جافا اسكريبت",
        "platform": "Qureo",
        "desc": "منهج تانية ثانوي كامل.",
    },
    "qureo_g2_py": {
        "key": "qureo_g2_py",
        "grade": 2,
        "engine": "qureo",
        "course": "python",
        "title": "بايثون",
        "platform": "Qureo",
        "desc": "منهج تانية ثانوي كامل.",
    },
    "spx_g2_fin": {
        "key": "spx_g2_fin",
        "grade": 2,
        "engine": "spx",
        "course": "financial",
        "title": "ثقافة مالية",
        "platform": "SPX",
        "desc": "كل مواد الثقافة المالية على منصة SPX.",
    },
    "tofas_java_ar": {
        "key": "tofas_java_ar",
        "grade": "tofas",
        "engine": "tofas",
        "course": "java_ar",
        "title": "JAVA_AR — 5",
        "platform": "Sprix",
        "platforms": ["Sprix", "portal"],
        "desc": "٥ نماذج تجريبية جافا اسكريبت (عربي) على منصة TOFAS.",
    },
    "tofas_java_en": {
        "key": "tofas_java_en",
        "grade": "tofas",
        "engine": "tofas",
        "course": "java_en",
        "title": "JAVA_EN — 5",
        "platform": "Sprix",
        "platforms": ["Sprix", "portal"],
        "desc": "٥ نماذج تجريبية جافا اسكريبت (إنجليزي) على منصة TOFAS.",
    },
    "qureo_real_js": {
        "key": "qureo_real_js",
        "grade": "real_fix",
        "engine": "qureo",
        "course": "javascript",
        "force": True,
        "title": "جافا اسكريبت (حل حقيقي)",
        "platform": "Qureo",
        "platforms": ["Qureo", "FULL"],
        "desc": "حل حقيقي كامل لكل الدروس والخانات الفارغة والاختبارات من الأول بدون skip.",
    },
    "qureo_real_py": {
        "key": "qureo_real_py",
        "grade": "real_fix",
        "engine": "qureo",
        "course": "python",
        "force": True,
        "title": "بايثون (حل حقيقي)",
        "platform": "Qureo",
        "platforms": ["Qureo", "FULL"],
        "desc": "حل حقيقي كامل لكل الدروس والخانات الفارغة والاختبارات من الأول بدون skip.",
    },
}

BUNDLES = {
    "bundle_g1": {
        "key": "bundle_g1",
        "grade": 1,
        "title": "كل مواد أولى ثانوي",
        "desc": "كل المواد المتاحة لصفك في عملية واحدة.",
        "tasks": ["qureo_g1_js"],
    },
    "bundle_g2": {
        "key": "bundle_g2",
        "grade": 2,
        "title": "كل مواد تانية ثانوي",
        "desc": "جافا وبايثون وثقافة مالية في عملية واحدة.",
        "tasks": ["qureo_g2_js", "qureo_g2_py", "spx_g2_fin"],
    },
    "tofas_all": {
        "key": "tofas_all",
        "grade": "tofas",
        "title": "حل الكل",
        "desc": "JAVA_AR و JAVA_EN (١٠ نماذج) في عملية واحدة.",
        "tasks": ["tofas_java_ar", "tofas_java_en"],
    },
    "bundle_real_all": {
        "key": "bundle_real_all",
        "grade": "real_fix",
        "title": "حل الكل (حقيقي بدون تخطي)",
        "desc": "إعادة حل جافا اسكريبت وبايثون من الأول بدون skip.",
        "tasks": ["qureo_real_js", "qureo_real_py"],
    },
}


def _task(key):
    c = COURSES[key]
    return {
        "key": c["key"],
        "title": c["title"],
        "platform": c["platform"],
        "engine": c["engine"],
        "course": c["course"],
        "grade": c["grade"],
        "force": bool(c.get("force", False)),
    }


def public_catalog():
    """الشكل اللي بيتبعت للواجهة عشان تبني اختيار الصف والمادة."""
    grades = []
    for grade in GRADES:
        items = []
        bundle = next(
            (b for b in BUNDLES.values() if b["grade"] == grade["id"] and len(b["tasks"]) > 1),
            None,
        )
        if bundle:
            b_platforms = []
            for t in bundle["tasks"]:
                for p in COURSES[t].get("platforms", [COURSES[t]["platform"]]):
                    if p not in b_platforms:
                        b_platforms.append(p)
            items.append({
                "key": bundle["key"],
                "title": bundle["title"],
                "desc": bundle["desc"],
                "kind": "bundle",
                "platforms": b_platforms,
                "courses": [COURSES[t]["title"] for t in bundle["tasks"]],
                "tasks": len(bundle["tasks"]),
            })
        for course in COURSES.values():
            if course["grade"] != grade["id"]:
                continue
            items.append({
                "key": course["key"],
                "title": course["title"],
                "desc": course["desc"],
                "kind": "course",
                "platforms": list(course.get("platforms", [course["platform"]])),
                "courses": [],
                "tasks": 1,
            })
        grades.append({
            "id": grade["id"],
            "name": grade["name"],
            "tag": grade["tag"],
            "is_new": bool(grade.get("is_new", False)),
            "is_solo": bool(grade.get("is_solo", False)),
            "theme": grade.get("theme", ""),
            "items": items,
        })
    return {"grades": grades}


def build_plan(key):
    """يرجّع (عنوان العملية، قائمة المهام). يرفع KeyError لو المفتاح غير معروف."""
    if key in BUNDLES:
        bundle = BUNDLES[key]
        return bundle["title"], [_task(k) for k in bundle["tasks"]]
    if key in COURSES:
        return COURSES[key]["title"], [_task(key)]
    raise KeyError(key)


def grade_of(key):
    if key in BUNDLES:
        return BUNDLES[key]["grade"]
    if key in COURSES:
        return COURSES[key]["grade"]
    raise KeyError(key)
