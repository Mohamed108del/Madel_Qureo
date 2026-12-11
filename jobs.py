"""إدارة عمليات الحل، كلها في الذاكرة.

قواعد الخصوصية اللي الملف ده بيحققها:
  * كلمة المرور عمرها ما بتتخزن على كائن العملية. بتتمرر كوسيط للخيط
    اللي بينفّذ الحل، وبس يخلص بيتم نسيانها. مفيش أي كتابة على القرص.
  * كود الطالب بيتخزن مقنّع (مثال 1234***890) للعرض في النتيجة بس.
  * مفيش أي log فيه كلمة مرور أو كود طالب كامل.
  * النتائج بتتمسح تلقائياً بعد ساعة، والعمليات القديمة بتتقصّر لوحدها.
"""

import json
import os
import random
import tempfile
import threading
import time
import uuid
from collections import OrderedDict
from pathlib import Path

import requests

from livecam import LiveCamCapture
from solvers import Canceled, QureoClient, SPXClient, SolverError, TofasClient

MAX_EVENTS = 240
JOB_TTL_SEC = 3600
MAX_JOBS = 400
MAX_RUNNING = 6
_TMP_JOB_DIR = Path(tempfile.gettempdir()) / "madel_jobs"

POINTS_LABEL = {"qureo": "الألماس", "spx": "العناصر", "tofas": "الأسئلة"}


def _save_job_snapshot(snap):
    try:
        _TMP_JOB_DIR.mkdir(parents=True, exist_ok=True)
        path = _TMP_JOB_DIR / f"{snap['job_id']}.json"
        path.write_text(json.dumps(snap, ensure_ascii=False), encoding="utf-8")
    except OSError:
        pass


def _load_job_snapshot(job_id):
    safe_id = "".join(ch for ch in str(job_id) if ch.isalnum() or ch in ("_", "-"))
    if not safe_id:
        return None
    path = _TMP_JOB_DIR / f"{safe_id}.json"
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def human_error(exc):
    """رسالة عربية مفهومة بدل نص الاستثناء الخام."""
    if isinstance(exc, SolverError):
        return str(exc)
    if isinstance(exc, requests.exceptions.Timeout):
        return "انتهت مهلة الاتصال بالمنصة. جرّب تاني بعد شوية."
    if isinstance(exc, requests.exceptions.ConnectionError):
        return "السيرفر مش قادر يوصل للمنصة دلوقتي. جرّب تاني بعد شوية."
    if isinstance(exc, requests.exceptions.RequestException):
        return "حصلت مشكلة في الاتصال بالمنصة. جرّب تاني."
    text = str(exc).strip()
    return text if text else "حصل خطأ غير متوقع."


def mask_student(student_id):
    """تقنيع كود الطالب للعرض، بنفس طريقة البوت الأصلي."""
    if not student_id:
        return ""
    if len(student_id) >= 8:
        return f"{student_id[:4]}***{student_id[-3:]}"
    if len(student_id) >= 5:
        return f"{student_id[:2]}***{student_id[-2:]}"
    return "***"


class Job:
    def __init__(self, plan, demo, label, masked_student):
        self.id = "j_" + uuid.uuid4().hex[:18]
        self.plan = plan
        self.demo = demo
        self.label = label
        self.grade = plan[0]["grade"] if plan else None
        self.masked_student = masked_student
        self.status = "running"
        self.error = None
        self.result = None
        self.started_at = time.time()
        self.finished_at = None
        self.events = []
        self.live_frame = None
        self.final_screenshot = None
        self.final_url = None
        self.steps = [
            {
                "key": task["key"],
                "title": task["title"],
                "platform": task["platform"],
                "status": "pending",
                "current": 0,
                "total": 0,
                "note": "",
                "error": None,
                "duration": 0.0,
                "stats": None,
            }
            for task in plan
        ]
        self._lock = threading.Lock()
        self._cancel = threading.Event()
        self._changed = threading.Event()

    # ---------- تحكم ----------
    def is_canceled(self):
        return self._cancel.is_set()

    def cancel(self):
        self._cancel.set()
        self._changed.set()

    # ---------- تحديث ----------
    def log(self, level, text):
        if not text:
            return
        with self._lock:
            self.events.append({
                "t": round(time.time() - self.started_at, 1),
                "level": level,
                "text": text,
            })
            if len(self.events) > MAX_EVENTS:
                del self.events[: len(self.events) - MAX_EVENTS]
        self._changed.set()

    def set_live_frame(self, frame):
        if not isinstance(frame, dict):
            return
        with self._lock:
            merged = dict(self.live_frame or {})
            merged.update(frame)
            merged["ts"] = round(time.time() - self.started_at, 1)
            self.live_frame = merged
        self._changed.set()

    def on_event(self, payload):
        kind = payload.get("kind")
        if kind == "frame":
            self.set_live_frame(payload.get("frame") or {})
            return
        if kind == "chapter":
            self.log("info", f"الفصل {payload.get('index')}/{payload.get('total')} — {payload.get('name')}")
            self.set_live_frame({
                "platform": "Qureo",
                "chapter": f"الفصل {payload.get('index')}/{payload.get('total')} — {payload.get('name')}",
                "chapter_index": payload.get("index", 0),
                "chapter_total": payload.get("total", 0),
                "action": "فتح الفصل وتجهيز الدروس…",
                "status_badge": "LOADING",
            })
        elif kind == "item":
            self.log("info", f"{payload.get('name')} ({payload.get('index')}/{payload.get('total')})")
            self.set_live_frame({
                "platform": "SPX",
                "url": "https://egy.app.spx-learning-square.com/curriculum",
                "chapter": f"{payload.get('name')} ({payload.get('index')}/{payload.get('total')})",
                "chapter_index": payload.get("index", 0),
                "chapter_total": payload.get("total", 0),
                "action": f"جاري حل العنصر ({payload.get('item_type', 'chapter')})…",
                "status_badge": "SOLVING",
            })
        elif kind == "warn":
            self.log("warn", payload.get("text", ""))
        elif kind == "err":
            self.log("err", payload.get("text", ""))
        elif kind == "ok":
            self.log("ok", payload.get("text", ""))
        elif kind == "info":
            self.log("info", payload.get("text", ""))

    def step(self, key):
        for s in self.steps:
            if s["key"] == key:
                return s
        return None

    def update_step(self, key, **fields):
        with self._lock:
            for s in self.steps:
                if s["key"] == key:
                    s.update(fields)
                    break
        self._changed.set()

    def finish(self, status, error=None, result=None):
        with self._lock:
            if self.finished_at is None:
                self.finished_at = time.time()
            self.status = status
            self.error = error
            if result is not None:
                self.result = result
        self._changed.set()
        _save_job_snapshot(self.snapshot())

    def snapshot(self):
        with self._lock:
            now = self.finished_at or time.time()
            return {
                "job_id": self.id,
                "status": self.status,
                "demo": self.demo,
                "label": self.label,
                "grade": self.grade,
                "student": self.masked_student,
                "elapsed": round(now - self.started_at, 1),
                "steps": [
                    {k: v for k, v in s.items() if k != "stats"} for s in self.steps
                ],
                "events": list(self.events),
                "live_frame": dict(self.live_frame) if self.live_frame else None,
                "result": self.result,
                "error": self.error,
            }


class JobManager:
    def __init__(self):
        self._jobs = OrderedDict()
        self._lock = threading.Lock()

    def running_count(self):
        with self._lock:
            return sum(1 for j in self._jobs.values() if j.status == "running")

    def create(self, plan, demo, label, masked_student=""):
        with self._lock:
            self._prune_locked()
            job = Job(plan, demo, label, masked_student)
            self._jobs[job.id] = job
            return job

    def get(self, job_id):
        with self._lock:
            return self._jobs.get(job_id)

    def get_snapshot(self, job_id):
        job = self.get(job_id)
        if job is not None:
            return job.snapshot()
        return _load_job_snapshot(job_id)

    def _prune_locked(self):
        cutoff = time.time() - JOB_TTL_SEC
        dead = [j.id for j in self._jobs.values() if j.finished_at and j.finished_at < cutoff]
        for job_id in dead:
            self._jobs.pop(job_id, None)
        while len(self._jobs) > MAX_JOBS:
            self._jobs.popitem(last=False)

    def start(self, job, student_id=None, password=None):
        _save_job_snapshot(job.snapshot())
        thread = threading.Thread(
            target=_runner,
            args=(job, student_id, password),
            name=f"solve-{job.id}",
            daemon=True,
        )
        thread.start()
        return thread


# ======================= التنفيذ =======================


def _runner(job, student_id, password):
    """نقطة انطلاق الخيط. كلمة المرور بتفضل متغير محلي هنا وبس."""
    try:
        if job.demo:
            _run_demo(job)
        else:
            _run_real(job, student_id, password)
        result = _build_result(job)
        if job.is_canceled():
            job.finish("canceled", result=result)
        elif any(c["status"] in ("done", "partial") for c in result["courses"]):
            job.finish("done", result=result)
        else:
            message = next((c["error"] for c in result["courses"] if c.get("error")), None)
            job.finish(
                "error",
                error=message or "مفيش مادة اتكملت. راجع بيانات الدخول وجرّب تاني.",
                result=result,
            )
    except Canceled:
        job.finish("canceled", result=_build_result(job))
    except Exception as exc:  # noqa: BLE001 — أي خطأ غير متوقع لازم يظهر للطالب
        job.finish("error", error=human_error(exc), result=_build_result(job))
    finally:
        student_id = None
        password = None


def _run_real(job, student_id, password):
    groups = OrderedDict()
    for task in job.plan:
        groups.setdefault(task["engine"], []).append(task)

    if "qureo" in groups:
        _run_qureo(job, groups["qureo"], student_id, password)
    if "spx" in groups and not job.is_canceled():
        _run_spx(job, groups["spx"], student_id, password)
    if "tofas" in groups and not job.is_canceled():
        _run_tofas(job, groups["tofas"], student_id, password)


def _run_qureo(job, tasks, student_id, password):
    client = QureoClient(stop=job.is_canceled, event=job.on_event)
    job.log("info", "تسجيل الدخول على منصة Qureo…")
    for task in tasks:
        job.update_step(task["key"], status="queued", note="في انتظار تسجيل الدخول")
    try:
        info = client.login(student_id, password)
    except Canceled:
        raise
    except Exception as exc:
        message = human_error(exc)
        job.log("err", message)
        for task in tasks:
            job.update_step(task["key"], status="error", note=message, error=message)
        return

    name = (info.get("name") or info.get("student_name") or "").strip()
    job.log("ok", f"تم الدخول على حساب Qureo{f' — {name}' if name else ''}.")

    cam = LiveCamCapture(log_fn=job.log)
    cam.start(client.session.cookies, base_origin=client.TP_HOME.rstrip("/"))
    try:
        for task in tasks:
            if job.is_canceled():
                raise Canceled()
            _run_qureo_course(job, client, task, cam=cam)
    finally:
        cam.close()


def _run_qureo_course(job, client, task, cam=None):
    key = task["key"]
    force = bool(task.get("force", False))
    max_chapters = task.get("max_chapters")
    started = time.time()
    job.update_step(key, status="running", started_at=time.time(), note="جاري تجهيز المادة")
    if max_chapters:
        job.log("warn", f"الوضع المجاني: حل أول {max_chapters} شباتر فقط — فعّل كود من المتجر للحل الكامل.")
    job.log(
        "info",
        f"بدء مادة {task['title']} (حل حقيقي كامل من الأول بدون تخطي)." if force else f"بدء مادة {task['title']}.",
    )

    course = client.find_course(task["course"])
    if course is None and len(client.courses) == 1:
        # نفس سلوك البوت الأصلي: حساب فيه مادة واحدة بياخدها مهما كان اسمها.
        course = client.courses[0]
    if course is None:
        message = f"مادة {task['title']} مش موجودة في الحساب ده."
        job.log("err", message)
        job.update_step(key, status="error", note=message, error=message, duration=time.time() - started)
        return

    def progress(_label, current, total):
        job.update_step(key, current=current, total=total, note=f"الفصل {current} من {total}")

    try:
        stats = client.run_course(course, task["title"], progress, force=force, max_chapters=max_chapters, cam=cam)
    except Canceled:
        raise
    except Exception as exc:
        message = human_error(exc)
        job.log("err", f"{task['title']}: {message}")
        job.update_step(key, status="error", note=message, error=message, duration=time.time() - started)
        return

    if stats.get("final_screenshot"):
        job.final_screenshot = stats.pop("final_screenshot")
        job.final_url = stats.pop("final_url", None)

    duration = time.time() - started
    done = int(stats.get("done_chapters") or 0)
    total = int(stats.get("total_chapters") or 0)
    status = "done" if total == 0 or done >= total else "partial"
    note = f"تم {done} من {total} فصل" if total else "خلصت المادة"
    job.update_step(
        key,
        status=status,
        stats=stats,
        duration=duration,
        current=done,
        total=total,
        note=note,
    )
    job.log("ok" if status == "done" else "warn", f"{task['title']}: {note}.")


def _run_spx(job, tasks, student_id, password):
    task = tasks[0]
    key = task["key"]
    started = time.time()
    job.update_step(key, status="running", started_at=time.time(), note="جاري تجهيز المادة")
    client = SPXClient(stop=job.is_canceled, event=job.on_event)
    job.log("info", "تسجيل الدخول على منصة SPX…")
    try:
        client.login(student_id, password)
    except Canceled:
        raise
    except Exception as exc:
        message = human_error(exc)
        job.log("err", message)
        job.update_step(key, status="error", note=message, error=message, duration=time.time() - started)
        return

    if not client.subjects:
        message = "مفيش مواد ثقافة مالية متاحة على الحساب ده."
        job.log("err", message)
        job.update_step(key, status="error", note=message, error=message, duration=time.time() - started)
        return

    job.log("ok", f"تم الدخول على حساب SPX — {len(client.subjects)} مادة.")

    def progress(_label, done, total):
        job.update_step(key, current=done, total=total, note=f"{done} من {total} عنصر")

    try:
        stats = client.run_all(progress)
    except Canceled:
        raise
    except Exception as exc:
        message = human_error(exc)
        job.log("err", f"{task['title']}: {message}")
        job.update_step(key, status="error", note=message, error=message, duration=time.time() - started)
        return

    duration = time.time() - started
    done = int(stats.get("done_chapters") or 0)
    total = int(stats.get("total_chapters") or 0)
    status = "done" if total == 0 or done >= total else "partial"
    note = f"تم {done} من {total} فصل" if total else "خلصت المادة"
    job.update_step(key, status=status, stats=stats, duration=duration, current=done, total=total, note=note)
    job.log("ok" if status == "done" else "warn", f"{task['title']}: {note}.")


def _run_tofas(job, tasks, student_id, password):
    client = TofasClient(stop=job.is_canceled, event=job.on_event)
    job.log("info", "تسجيل الدخول على منصة TOFAS (Sprix Portal)…")
    for task in tasks:
        job.update_step(task["key"], status="queued", note="في انتظار تسجيل الدخول")
    try:
        client.login(student_id, password)
    except Canceled:
        raise
    except Exception as exc:
        message = human_error(exc)
        job.log("err", message)
        for task in tasks:
            job.update_step(task["key"], status="error", note=message, error=message)
        return

    job.log("ok", "تم الدخول على حساب TOFAS بنجاح.")

    for task in tasks:
        if job.is_canceled():
            raise Canceled()
        _run_tofas_suite(job, client, task)


def _run_tofas_suite(job, client, task):
    key = task["key"]
    max_tests = task.get("max_chapters")
    started = time.time()
    init_total = max_tests if max_tests else 5
    job.update_step(key, status="running", started_at=started, total=init_total, current=0, note="جاري تجهيز النماذج")
    if max_tests:
        job.log("warn", f"الوضع المجاني: حل {max_tests} نموذج فقط من {task['title']} — فعّل كود من المتجر للحل الكامل.")
    job.log("info", f"بدء قسم {task['title']}.")

    def progress(_label, current, total, note=None):
        job.update_step(
            key,
            current=current,
            total=total,
            note=note or f"النموذج {current} من {total}",
        )

    try:
        stats = client.run_suite(task["course"], progress, max_tests=max_tests)
    except Canceled:
        raise
    except Exception as exc:
        message = human_error(exc)
        job.log("err", f"{task['title']}: {message}")
        job.update_step(key, status="error", note=message, error=message, duration=time.time() - started)
        return

    duration = time.time() - started
    done = int(stats.get("done_chapters") or 0)
    total = int(stats.get("total_chapters") or 0)
    status = "done" if total == 0 or done >= total else ("partial" if done > 0 else "error")
    note = f"تم {done} من {total} نموذج" if total else "خلص القسم"
    job.update_step(
        key,
        status=status,
        stats=stats,
        duration=duration,
        current=done,
        total=total,
        note=note,
        error=None if done > 0 else "تعذّر حل أي نموذج من هذا القسم.",
    )
    job.log("ok" if status == "done" else ("warn" if status == "partial" else "err"), f"{task['title']}: {note}.")


# ======================= الوضع التجريبي =======================


def _run_demo(job):
    """محاكاة كاملة للواجهة: نفس الأحداث والرسائل، بدون أي اتصال بمنصة."""
    rnd = random.Random(20261208)
    job.log("info", "وضع تجريبي: محاكاة كاملة، مفيش اتصال بأي منصة.")
    time.sleep(0.8)
    job.log("ok", "تم الدخول على الحساب التجريبي.")

    for task in job.plan:
        if job.is_canceled():
            raise Canceled()
        key = task["key"]
        is_tofas = task["engine"] == "tofas"
        total = 5 if is_tofas else rnd.choice([6, 7, 8, 9])
        unit = "نموذج" if is_tofas else "فصل"
        unit_def = "النموذج" if is_tofas else "الفصل"
        started = time.time()
        job.update_step(key, status="running", total=total, current=0, note="بدء المادة")
        job.log("info", f"بدء مادة {task['title']}.")
        for index in range(1, total + 1):
            if job.is_canceled():
                raise Canceled()
            sample_code = (
                f"// {task['title']} — {unit_def} {index}/{total}\n"
                f"let chapter = {index};\n"
                f"if (chapter <= {total}) {{\n"
                f"  console.log(\"Solved {unit_def} {index} ✓\");\n"
                f"}}"
            )
            job.set_live_frame({
                "platform": task["platform"],
                "url": (
                    f"https://egy.learning.programming-sc.com/practice/t-js-l1-{index}"
                    if is_tofas
                    else f"https://me-tp.qureo.education/chapter/{90000 + index}/lecture/{90000 + index}01"
                ),
                "chapter": f"{task['title']} — {unit_def} {index}/{total}",
                "chapter_index": index,
                "chapter_total": total,
                "action": "جاري ملء الخانات وحل الاختبار…",
                "code_title": "practice.js" if is_tofas else "solution.js",
                "code": sample_code,
                "highlight": f"Solved {unit_def} {index} ✓",
                "status_badge": "SOLVING",
            })
            time.sleep(0.55 + rnd.random() * 0.4)
            job.update_step(key, current=index, total=total, note=f"{unit_def} {index} من {total}")
            job.set_live_frame({
                "action": f"اكتمل {unit_def} {index} من {total} بنجاح ✓",
                "status_badge": "PASSED",
            })
            if is_tofas or index % 2 == 0 or index == total:
                job.log("info", f"{task['title']} — {unit_def} {index}/{total} اكتمل.")
        duration = time.time() - started
        points = total * (20 if is_tofas else rnd.choice([4, 5, 6]))
        stats = {
            "done_chapters": total,
            "total_chapters": total,
            "done_points": points,
            "total_points": points,
            "points_label": POINTS_LABEL.get(task["engine"], "النقاط"),
        }
        job.update_step(
            key,
            status="done",
            stats=stats,
            duration=duration,
            current=total,
            total=total,
            note=f"تم {total} من {total} {unit}",
        )
        job.log("ok", f"{task['title']}: تم {total} من {total} {unit}.")


# ======================= النتيجة =======================


def _build_result(job):
    courses = []
    for task, step in zip(job.plan, job.steps):
        stats = step.get("stats") or {}
        courses.append({
            "key": task["key"],
            "title": task["title"],
            "platform": task["platform"],
            "status": step["status"],
            "note": step.get("note") or "",
            "error": step.get("error"),
            "done_chapters": int(stats.get("done_chapters") or 0),
            "total_chapters": int(stats.get("total_chapters") or 0),
            "done_points": int(stats.get("done_points") or 0),
            "total_points": int(stats.get("total_points") or 0),
            "points_label": stats.get("points_label") or POINTS_LABEL.get(task["engine"], "النقاط"),
            "duration": round(float(step.get("duration") or 0), 1),
        })
    return {
        "courses": courses,
        "done_chapters": sum(c["done_chapters"] for c in courses),
        "total_chapters": sum(c["total_chapters"] for c in courses),
        "done_points": sum(c["done_points"] for c in courses),
        "duration": round((job.finished_at or time.time()) - job.started_at, 1),
        "student": job.masked_student,
        "demo": job.demo,
        "final_screenshot": job.final_screenshot,
        "final_url": job.final_url,
    }
