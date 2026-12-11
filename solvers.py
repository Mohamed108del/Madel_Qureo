"""محرّكات الحل: Qureo و SPX.

هذا الملف منقول من ملف البوت كما هو من ناحية المنطق: نفس نقاط النهاية،
نفس ترتيب الطلبات، نفس إعادة المحاولة، نفس طريقة استخراج الإجابات.
لم يُحذف أي شيء من الحل نفسه.

الإضافات الوحيدة:
  * stop: دالة تُسأل بين الفصول لإيقاف العملية بطلب من الطالب.
  * event: دالة تُبلّغ الواجهة بما يحدث (اسم الفصل، الاختبار، المراجعة).
  * حدّ أقصى لدورات SPX حتى لا تدخل العملية في حلقة لا نهائية.
"""

import difflib
import json
import os
import re
import tempfile
import threading
import time
from pathlib import Path
from urllib.parse import urlparse

import requests

_BASE_DIR = Path(__file__).resolve().parent


def _load_dotenv():
    env_path = _BASE_DIR / ".env"
    if not env_path.exists():
        return
    try:
        for raw in env_path.read_text(encoding="utf-8").splitlines():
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

try:
    TIMEOUT = max(5, int(os.environ.get("SOLVER_TIMEOUT", "20") or 20))
except ValueError:
    TIMEOUT = 20


def _apply_proxy(session):
    """تطبيق بروكسي اختياري من SOLVER_PROXY_URL عند التشغيل من سيرفرات خارج مصر."""
    proxy_url = (os.environ.get("SOLVER_PROXY_URL") or "").strip()
    if proxy_url:
        session.proxies.update({"http": proxy_url, "https": proxy_url})


def _is_geo_or_waf_block(resp):
    """اكتشاف حظر CloudFront/WAF أو استبدال استجابة API بصفحة HTML."""
    if resp is None:
        return False
    ctype = (resp.headers.get("content-type") or "").lower()
    head = (getattr(resp, "text", "") or "").lstrip()[:200].lower()
    is_html = "text/html" in ctype or head.startswith("<!doctype html") or head.startswith("<html")
    if resp.status_code == 403 and (is_html or "cloudfront" in head):
        return True
    return is_html


def _short_err(resp):
    """مقتطف قصير وآمن من استجابة الخطأ لأغراض السجل بدون كشف أسرار."""
    if resp is None:
        return "no response"
    body = safe_json(resp)
    if isinstance(body, dict):
        for key in ("message", "error", "error_description", "detail"):
            val = body.get(key)
            if isinstance(val, str) and val.strip():
                return f"HTTP {resp.status_code}: {val.strip()[:140]}"
    text = (getattr(resp, "text", "") or "").strip().replace("\n", " ")
    if text:
        return f"HTTP {resp.status_code}: {text[:120]}"
    return f"HTTP {resp.status_code}"

UA_CHROME = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/156.0.0.0 Safari/537.36"
)
UA_FIREFOX = "Mozilla/5.0 (X11; Linux x86_64; rv:159.0) Gecko/20100101 Firefox/159.0"

# سقف أمان لدورات SPX: كل دورة تكمل عنصراً واحداً على الأقل،
# فبلوغ هذا الرقم يعني أن المنصة تعيد نفس العنصر بلا تقدم.
MAX_SPX_LOOPS = 400


class SolverError(RuntimeError):
    """خطأ مقروء للطالب، يُعرض في الواجهة كما هو."""


class Canceled(Exception):
    """أوقف الطالب العملية."""


def safe_json(response):
    try:
        return response.json()
    except Exception:
        return None


def _title(obj, fallback=""):
    if not isinstance(obj, dict):
        return fallback
    for key in ("name", "title", "label"):
        value = obj.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return fallback


class _Hooks:
    """الإيقاف والإبلاغ، مشتركة بين المحرّكين."""

    def __init__(self, stop=None, event=None):
        self._stop = stop
        self._event = event

    def check(self):
        if self._stop is not None and self._stop():
            raise Canceled()

    def emit(self, kind, **data):
        if self._event is None:
            return
        payload = {"kind": kind}
        payload.update(data)
        try:
            self._event(payload)
        except Exception:
            pass


# ======================= محرك Qureo =======================


class QureoClient(_Hooks):
    BASE = os.environ.get("QUREO_BASE_URL", "https://me-tp.qureo.education/api/study").rstrip("/")
    LOGIN = os.environ.get("QUREO_LOGIN_URL", "https://me-portal.qureo.education/oauth2/password-login")
    USERINFO = os.environ.get("QUREO_USERINFO_URL", "https://me-portal.qureo.education/oauth2/userinfo")
    TP_HOME = os.environ.get("QUREO_TP_HOME", "https://me-tp.qureo.education").rstrip("/") + "/"
    PORTAL_ORIGIN = os.environ.get("QUREO_PORTAL_ORIGIN", "https://me-portal.qureo.education").rstrip("/")

    def __init__(self, stop=None, event=None):
        super().__init__(stop=stop, event=event)
        self.session = requests.Session()
        _apply_proxy(self.session)
        self.session.headers.update({
            "User-Agent": UA_CHROME,
            "Content-Type": "application/json",
            "origin": self.PORTAL_ORIGIN,
            "referer": f"{self.PORTAL_ORIGIN}/login",
            "accept-language": "en-US,en;q=0.9,ar;q=0.8",
        })
        self.userinfo = {}
        self.courses = []

    def login(self, student_id, password):
        self.emit("info", text=f"POST {self.LOGIN}")
        r = self.session.post(
            self.LOGIN,
            data=json.dumps({"student_id": student_id, "password": password}),
            allow_redirects=False,
            timeout=TIMEOUT,
        )
        self.emit("info", text=f"استجابة بوابة Qureo: HTTP {r.status_code}")
        if _is_geo_or_waf_block(r):
            self.emit("err", text="منصة Qureo رفضت الاتصال من السيرفر الخارجي (CloudFront/HTML Block) — يتطلب IP مصري أو SOLVER_PROXY_URL.")
            raise SolverError("منصة Qureo محظورة على السيرفرات الخارجية (مطلوب تشغيل محلي من مصر أو SOLVER_PROXY_URL مصري في .env).")
        if r.status_code not in (200, 302, 303):
            detail = _short_err(r)
            self.emit("err", text=f"فشل دخول Qureo ({detail})")
            raise SolverError(f"كود الطالب أو كلمة المرور غير صحيحة (منصة Qureo — HTTP {r.status_code}).")
        self.emit("info", text=f"GET {self.USERINFO}")
        u = self.session.get(self.USERINFO, timeout=TIMEOUT)
        self.emit("info", text=f"استجابة بيانات الطالب Qureo: HTTP {u.status_code}")
        if _is_geo_or_waf_block(u):
            self.emit("err", text="منصة Qureo أعادت صفحة HTML بدل JSON (قيود منطقة CloudFront) — شغّل من مصر أو أضف SOLVER_PROXY_URL مصري في .env.")
            raise SolverError("منصة Qureo محظورة جغرافياً على السيرفر الخارجي (مطلوب تشغيل محلي من مصر أو SOLVER_PROXY_URL مصري في .env).")
        self.userinfo = safe_json(u) or {}
        if not self.userinfo.get("id"):
            detail = _short_err(u)
            self.emit("err", text=f"تعذّر قراءة بيانات الطالب Qureo ({detail})")
            raise SolverError(f"بيانات الطالب غير صحيحة أو الحساب غير مفعّل ({detail}).")
        raw = self.userinfo.get("available_courses") or []
        real = [
            c for c in raw
            if "trial" not in (c.get("course_code") or "").lower()
            and "trial" not in (c.get("content_id") or "").lower()
        ]
        self.courses = real or raw
        self.emit("info", text=f"المقررات المتاحة على Qureo: {len(self.courses)} مادة.")
        return self.userinfo

    def is_grade_two(self):
        has_python = any(
            "python" in ((c.get("course_code") or c.get("content_id") or "").lower())
            for c in self.courses
        )
        return len(self.courses) >= 2 or has_python

    def find_course(self, keyword):
        kw = keyword.lower()
        for c in self.courses:
            text = f"{c.get('course_code', '')} {c.get('content_id', '')}".lower()
            if kw == "javascript" and ("javascript" in text or ("java" in text and "python" not in text)):
                return c
            if kw == "python" and "python" in text:
                return c
        return None

    def _select_course(self, content_id):
        parsed_tp = urlparse(self.TP_HOME)
        tp_origin = f"{parsed_tp.scheme}://{parsed_tp.netloc}" if parsed_tp.netloc else "https://me-tp.qureo.education"
        self.session.headers.update({
            "origin": tp_origin,
            "referer": self.TP_HOME,
        })
        if parsed_tp.netloc:
            self.session.cookies.set(
                "student_selected_content_id", content_id, domain=parsed_tp.netloc
            )
        r_tp = self.session.get(
            f"{self.TP_HOME}?content_id={content_id}", allow_redirects=False, timeout=TIMEOUT
        )
        r_me = self.session.get(f"{self.BASE}/students/me", allow_redirects=True, timeout=TIMEOUT)
        self.emit("info", text=f"تفعيل المقرر {content_id}: TP HTTP {r_tp.status_code}, ME HTTP {r_me.status_code}")

    def _get_section_id(self, content_id):
        data = safe_json(self.session.get(f"{self.BASE}/courses/{content_id}", timeout=TIMEOUT)) or {}
        basic = data.get("basic_section")
        if isinstance(basic, dict) and basic.get("id") is not None:
            return basic["id"]
        sections = data.get("sections")
        if isinstance(sections, list) and sections:
            if isinstance(sections[0], dict) and sections[0].get("id") is not None:
                return sections[0]["id"]
        return 5 if content_id == "javascript_ar" else None

    def _get_test_result(self, cid, is_review):
        path = "review/result" if is_review else "test/result"
        data = safe_json(
            self.session.get(f"{self.BASE}/students/chapters/{cid}/{path}", timeout=TIMEOUT)
        )
        if isinstance(data, dict) and "result" in data:
            return data["result"]
        return data or {}

    def _extract_answers(self, result):
        answers = {}
        for c in result.get("choice_results", []):
            correct = next(
                (ch["choice"]["id"] for ch in c.get("choices", []) if ch.get("correct")), None
            )
            if correct:
                answers[c["question_id"]] = ("choice", correct)
        for d in result.get("description_results", []):
            if d.get("model_answer"):
                answers[d["question_id"]] = ("desc", d["model_answer"])
        return answers

    def _format_code(self, content_id, code_str, lang):
        if not content_id or not code_str:
            return code_str
        try:
            r = self.session.post(
                f"{self.BASE}/students/courses/{content_id}/format",
                json={"code": code_str, "lang": lang},
                timeout=TIMEOUT,
            )
            if r.status_code == 200:
                d = safe_json(r)
                if isinstance(d, dict) and isinstance(d.get("code"), str):
                    return d["code"]
        except requests.RequestException:
            pass
        return code_str

    def _extract_partial_answers(self, code, body):
        """استخراج إجابات الخانات الفارغة (fitbBlock1, fitbBlock2, ...) بكل أشكالها."""
        placeholders = (
            code.get("placeholders")
            or code.get("blocks")
            or code.get("blanks")
            or body.get("placeholders")
            or body.get("blocks")
            or []
        )
        template = code.get("code") or ""
        model_answer = code.get("model_answer") or body.get("model_answer") or ""

        # 1) إذا كانت الإجابات موجودة مباشرة داخل placeholders
        if placeholders:
            direct = []
            all_filled = True
            for idx, p in enumerate(placeholders, 1):
                if not isinstance(p, dict):
                    all_filled = False
                    break
                name = p.get("name") or p.get("id") or f"fitbBlock{idx}"
                ans = None
                for k in ("model_answer", "answer", "correct_answer", "solution", "expected", "value"):
                    if p.get(k) is not None and str(p.get(k)) != "":
                        ans = str(p.get(k))
                        break
                if ans is None and p.get("code") not in (None, ""):
                    ans = str(p.get("code"))
                if ans is None:
                    all_filled = False
                    break
                direct.append({"name": name, "code": ans})
            if direct and all_filled:
                return direct

        names = [
            (p.get("name") or p.get("id") or f"fitbBlock{idx}")
            for idx, p in enumerate(placeholders, 1)
            if isinstance(p, dict)
        ]

        # 2) استخراج من العلامات المدمجة داخل القالب ومطابقتها مع model_answer
        if template and model_answer:
            marker_re = re.compile(
                r"(?:\{\{\{?\s*(fitbBlock\d+)\s*\}?\}\}|\[\[\s*(fitbBlock\d+)\s*\]\]|/\*\s*(fitbBlock\d+)\s*\*/|<\s*(fitbBlock\d+)\s*>|\$\{\s*(fitbBlock\d+)\s*\}|__(fitbBlock\d+)__|(?<!\w)(fitbBlock\d+)(?!\w))"
            )
            matches = list(marker_re.finditer(template))
            if matches:
                pattern_parts = []
                found_names = []
                last = 0
                for m in matches:
                    bname = next(g for g in m.groups() if g is not None)
                    found_names.append(bname)
                    literal = template[last:m.start()]
                    pattern_parts.append(re.sub(r"\\\s+", r"\\s+", re.escape(literal)))
                    pattern_parts.append(f"(?P<{bname}>.*?)")
                    last = m.end()
                tail = template[last:]
                pattern_parts.append(re.sub(r"\\\s+", r"\\s+", re.escape(tail)))
                full_re = "^" + "".join(pattern_parts) + "$"
                matched = re.match(full_re, model_answer.strip(), re.DOTALL) or re.match(
                    full_re, model_answer, re.DOTALL
                )
                if matched:
                    return [{"name": n, "code": matched.group(n)} for n in found_names]

            # 3) مقارنة القالب مع الإجابة النموذجية (SequenceMatcher) لاستخراج الخانات الفارغة
            sm = difflib.SequenceMatcher(None, template, model_answer)
            diffs = []
            for tag, i1, i2, j1, j2 in sm.get_opcodes():
                if tag in ("insert", "replace"):
                    chunk = model_answer[j1:j2]
                    if chunk.strip():
                        diffs.append(chunk.strip("\r\n"))
            if diffs:
                result = []
                for idx, chunk in enumerate(diffs, 1):
                    bname = names[idx - 1] if idx - 1 < len(names) else f"fitbBlock{idx}"
                    result.append({"name": bname, "code": chunk})
                return result

        # 4) احتياطي إذا كانت placeholders موجودة بقيم فارغة فقط
        if placeholders:
            return [
                {
                    "name": (p.get("name") or p.get("id") or f"fitbBlock{idx}") if isinstance(p, dict) else f"fitbBlock{idx}",
                    "code": (p.get("model_answer") or p.get("answer") or p.get("code") or "") if isinstance(p, dict) else "",
                }
                for idx, p in enumerate(placeholders, 1)
            ]
        return []

    def _solve_try_talk(self, talk, default_lang, content_id=None):
        talk_type = talk.get("type", "try")
        body = talk.get("body") or {}
        codes = body.get("codes", [])
        if not codes:
            return
        code = next(
            (c for c in codes if c.get("placeholders") or c.get("blocks") or c.get("blanks")),
            next((c for c in codes if c.get("editable")), codes[0]),
        )
        editor_type = (body.get("editor_type") or "code").lower()
        lang = code.get("lang") or default_lang
        url = f"{self.BASE}/students/lecture-talks/{talk['id']}"

        if editor_type == "demo":
            self.session.put(
                url,
                json={"value": {f"{talk_type}_demo": {"lang": lang, "answer": code.get("code") or ""}}},
                timeout=TIMEOUT,
            )
            return

        has_placeholders = bool(
            code.get("placeholders")
            or code.get("blocks")
            or code.get("blanks")
            or body.get("placeholders")
            or body.get("blocks")
            or "fitbBlock" in (code.get("code") or "")
        )
        is_partial = (
            editor_type in ("part", "line", "partial", "fitb", "fill_in_the_blank", "blank")
            or talk_type.endswith("_partial")
            or has_placeholders
        )

        if is_partial:
            partial = self._extract_partial_answers(code, body)
            if not partial:
                answer = code.get("model_answer") or ""
                if answer:
                    answer = self._format_code(content_id, answer, lang) or answer
                    self.session.put(
                        url, json={"value": {talk_type: {"lang": lang, "answer": answer}}}, timeout=TIMEOUT
                    )
                return

            if code.get("model_answer"):
                self._format_code(content_id, code.get("model_answer"), lang)

            self.emit(
                "frame",
                frame={
                    "platform": "Qureo",
                    "action": f"ملء {len(partial)} خانة فارغة (try_partial)…",
                    "code_title": f"talk_{talk['id']}.{ 'py' if 'py' in lang else 'js' }",
                    "code": (code.get("model_answer") or "\n".join(f"{p['name']} = {p['code']}" for p in partial))[:420],
                    "highlight": ", ".join(p["code"] for p in partial)[:120],
                    "status_badge": "FILLING",
                },
            )

            partial_key = talk_type if talk_type.endswith("_partial") else f"{talk_type}_partial"
            r = self.session.put(
                url,
                json={"value": {partial_key: {"lang": lang, "answers": partial}}},
                timeout=TIMEOUT,
            )
            if r.status_code != 200 and partial_key != "try_partial":
                r = self.session.put(
                    url,
                    json={"value": {"try_partial": {"lang": lang, "answers": partial}}},
                    timeout=TIMEOUT,
                )
            if r.status_code != 200:
                values = [item["code"] for item in partial]
                r2 = self.session.put(
                    url,
                    json={
                        "value": {
                            talk_type: {"lang": lang, "answer": json.dumps({"parts": values})}
                        }
                    },
                    timeout=TIMEOUT,
                )
                if r2.status_code != 200 and code.get("model_answer"):
                    ans = self._format_code(content_id, code.get("model_answer"), lang) or code.get("model_answer")
                    self.session.put(
                        url, json={"value": {talk_type: {"lang": lang, "answer": ans}}}, timeout=TIMEOUT
                    )
            return

        answer = code.get("model_answer") or ""
        if answer:
            answer = self._format_code(content_id, answer, lang) or answer
            self.emit(
                "frame",
                frame={
                    "platform": "Qureo",
                    "action": "كتابة الكود وإرساله للمنصة…",
                    "code_title": f"talk_{talk['id']}.{ 'py' if 'py' in lang else 'js' }",
                    "code": answer[:420],
                    "highlight": "",
                    "status_badge": "SUBMITTING",
                },
            )
            r = self.session.put(
                url, json={"value": {talk_type: {"lang": lang, "answer": answer}}}, timeout=TIMEOUT
            )
            if r.status_code != 200 and code.get("code"):
                partial = self._extract_partial_answers(code, body)
                if partial:
                    self.session.put(
                        url,
                        json={"value": {"try_partial": {"lang": lang, "answers": partial}}},
                        timeout=TIMEOUT,
                    )

    def _solve_talk(self, talk, default_lang, content_id=None):
        ttype = talk.get("type")
        body = talk.get("body") or {}
        url = f"{self.BASE}/students/lecture-talks/{talk['id']}"

        if ttype in ("choice_question", "choice_survey"):
            choices = body.get("choices", [])
            if choices:
                self.session.put(
                    url, json={"value": {ttype: {"value": choices[0]["value"]}}}, timeout=TIMEOUT
                )
        elif ttype == "puzzle":
            model = body.get("model_answer") or [
                c.get("id", "") for c in (body.get("cards") or []) if isinstance(c, dict) and c.get("id")
            ]
            if model:
                self.session.put(url, json={"value": {"puzzle": {"answer": model}}}, timeout=TIMEOUT)
        elif ttype in ("try", "try_large", "try_partial"):
            self._solve_try_talk(talk, default_lang, content_id=content_id)

    def _solve_lectures(self, lectures, default_lang, cid=None, content_id=None, cam=None):
        for l_idx, lec in enumerate(lectures, 1):
            self.check()
            lid = lec["id"]
            lec_url = None
            if cid is not None:
                lec_url = f"https://me-tp.qureo.education/chapter/{cid}/lecture/{lid}"
                self.session.headers.update({
                    "origin": "https://me-tp.qureo.education",
                    "referer": lec_url,
                })
                self.emit(
                    "frame",
                    frame={
                        "platform": "Qureo",
                        "url": lec_url,
                        "action": f"فتح المحاضرة {lid} وحل التمارين…",
                        "status_badge": "SOLVING",
                    },
                )
            self.session.put(f"{self.BASE}/students/lectures/{lid}", timeout=TIMEOUT)
            lec_data = safe_json(self.session.get(f"{self.BASE}/lectures/{lid}", timeout=TIMEOUT)) or {}
            for talk in lec_data.get("talks", []):
                self._solve_talk(talk, default_lang, content_id=content_id)
            self.session.put(f"{self.BASE}/students/lectures/{lid}/complete", timeout=TIMEOUT)
            if cam is not None and lec_url and (l_idx == 1 or l_idx % 2 == 0 or l_idx == len(lectures)):
                shot = cam.capture_url(lec_url, wait_sec=0.9)
                if shot:
                    self.emit(
                        "frame",
                        frame={
                            "platform": "Qureo",
                            "url": lec_url,
                            "screenshot": shot,
                            "action": f"حل المحاضرة {l_idx}/{len(lectures)} داخل الفصل {cid}…",
                            "status_badge": "LIVE CAM",
                        },
                    )
            time.sleep(0.05)

    def _answer_question(self, qid, typ, val, is_review):
        path = "review-questions" if is_review else "test-questions"
        if typ == "choice":
            self.session.put(
                f"{self.BASE}/students/{path}/{qid}/answer/choice",
                json={"choice_id": val},
                timeout=TIMEOUT,
            )
        else:
            self.session.put(
                f"{self.BASE}/students/{path}/{qid}/answer/description",
                json={"answer_code": val},
                timeout=TIMEOUT,
            )

    def _fill_dummy(self, questions, is_review, default_lang):
        for q in questions:
            if not isinstance(q, dict) or "question" not in q:
                continue
            qid = q["question"]["id"]
            choices = q.get("choices")
            if choices:
                self._answer_question(qid, "choice", choices[0]["id"], is_review)
            elif q.get("descriptions") is not None:
                descs = q.get("descriptions") or []
                editable = next(
                    (d for d in descs if isinstance(d, dict) and d.get("editable")),
                    descs[0] if descs else {},
                )
                lang = (editable.get("lang") if isinstance(editable, dict) else None) or default_lang
                dummy = "print()" if "python" in lang.lower() else "console.log();"
                self._answer_question(qid, "desc", dummy, is_review)

    def _submit_answers(self, questions, answers, is_review):
        for q in questions:
            if not isinstance(q, dict) or "question" not in q:
                continue
            qid = q["question"]["id"]
            if qid in answers:
                typ, val = answers[qid]
                self._answer_question(qid, typ, val, is_review)

    def _solve_chapter(self, cid, is_review, default_lang, content_id=None, force=False, cam=None):
        ch = safe_json(self.session.get(f"{self.BASE}/chapters/{cid}", timeout=TIMEOUT)) or {}
        if not ch:
            return
        lectures = sorted(ch.get("lectures", []), key=lambda x: x["seq"])
        total = (ch.get("chapter") or {}).get("question_count", 0)
        state = safe_json(
            self.session.get(f"{self.BASE}/students/chapters/{cid}/test", timeout=TIMEOUT)
        ) or {}
        result = self._get_test_result(cid, is_review)
        correct = result.get("correct_count", 0) or 0

        if not force and not state.get("work_in_process") and state.get("visible_result") and correct >= total:
            return

        self._solve_lectures(lectures, default_lang, cid=cid, content_id=content_id, cam=cam)

        if total == 0 or (not force and correct >= total):
            return

        self.session.put(f"{self.BASE}/students/chapters/{cid}/test", timeout=TIMEOUT)
        time.sleep(0.3)

        questions = safe_json(self.session.get(f"{self.BASE}/chapters/{cid}/test", timeout=TIMEOUT))
        if not isinstance(questions, list) or not questions:
            return

        answers = self._extract_answers(result)
        if len(answers) < len(questions):
            self._fill_dummy(questions, is_review, default_lang)
            time.sleep(1.2)
            result = self._get_test_result(cid, is_review)
            correct = result.get("correct_count", 0) or 0
            answers = self._extract_answers(result)
            if not force and correct >= total:
                return
            self.session.put(f"{self.BASE}/students/chapters/{cid}/test", timeout=TIMEOUT)
            time.sleep(0.5)
            questions = safe_json(
                self.session.get(f"{self.BASE}/chapters/{cid}/test", timeout=TIMEOUT)
            )
            if not isinstance(questions, list) or not questions:
                return

        self._submit_answers(questions, answers, is_review)
        time.sleep(1.2)

        result = self._get_test_result(cid, is_review)
        correct = result.get("correct_count", 0) or 0
        if 0 < correct < total:
            answers = self._extract_answers(result)
            if len(answers) >= total:
                self.session.put(f"{self.BASE}/students/chapters/{cid}/test", timeout=TIMEOUT)
                time.sleep(0.5)
                questions = safe_json(
                    self.session.get(f"{self.BASE}/chapters/{cid}/test", timeout=TIMEOUT)
                )
                if isinstance(questions, list) and questions:
                    self._submit_answers(questions, answers, is_review)
                    time.sleep(1.2)

    def _get_course_stats(self, section_id, total_chapters):
        sec_data = safe_json(self.session.get(f"{self.BASE}/sections/{section_id}", timeout=TIMEOUT)) or {}
        chapters = sec_data.get("chapters", [])
        done_ch = 0
        done_pts = 0
        total_pts = 0

        for ch in chapters:
            q_cnt = ch.get("question_count") or 0
            total_pts += q_cnt
            is_rev = ch.get("test_type", "review") == "review"
            res = self._get_test_result(ch["id"], is_rev)
            c_cnt = res.get("correct_count") or 0
            done_pts += min(c_cnt, q_cnt) if q_cnt else c_cnt
            is_done = bool(
                ch.get("is_cleared")
                or ch.get("completed")
                or ch.get("is_completed")
                or (q_cnt > 0 and c_cnt >= q_cnt)
            )
            if is_done:
                done_ch += 1

        return {
            "done_chapters": done_ch,
            "total_chapters": len(chapters) if chapters else total_chapters,
            "done_points": done_pts,
            "total_points": total_pts,
            "points_label": "الألماس",
        }

    def run_course(self, course, label, progress_cb, delay_sec=0, force=False, max_chapters=None, cam=None):
        content_id = course["content_id"]
        default_lang = "python" if "python" in content_id.lower() else "javascript"
        self._select_course(content_id)
        section_id = self._get_section_id(content_id)
        if section_id is None:
            raise SolverError(f"لم يتم العثور على أقسام لمادة {label}")

        chapters = (
            safe_json(self.session.get(f"{self.BASE}/sections/{section_id}", timeout=TIMEOUT)) or {}
        ).get("chapters", [])
        if not chapters:
            raise SolverError(f"لا توجد فصول متاحة لمادة {label}")

        chapters.sort(key=lambda c: c.get("seq", 0))
        if max_chapters and max_chapters > 0:
            chapters = chapters[:max_chapters]
        total = len(chapters)
        per_ch_wait = (delay_sec / max(total, 1)) if delay_sec > 0 else 0.1

        for idx, ch in enumerate(chapters, 1):
            self.check()
            progress_cb(label, idx, total)
            ch_id = ch["id"]
            ch_url = f"{self.TP_HOME}chapter/{ch_id}"
            self.emit(
                "chapter",
                label=label,
                index=idx,
                total=total,
                name=_title(ch, f"الفصل {idx}"),
                kind_hint="review" if ch.get("test_type", "review") == "review" else "test",
            )
            if cam is not None:
                shot = cam.capture_url(ch_url, wait_sec=1.2)
                if shot:
                    self.emit("frame", frame={"url": ch_url, "screenshot": shot, "status_badge": "LIVE CAM"})
            is_review = ch.get("test_type", "review") == "review"
            try:
                self._solve_chapter(ch_id, is_review, default_lang, content_id=content_id, force=force, cam=cam)
            except Canceled:
                raise
            except Exception as exc:
                self.emit("warn", text=f"تنبيه في الفصل {idx} ({_title(ch, str(ch_id))}): {exc}")
            if cam is not None:
                shot_after = cam.capture_url(ch_url, wait_sec=1.0)
                if shot_after:
                    self.emit(
                        "frame",
                        frame={
                            "url": ch_url,
                            "screenshot": shot_after,
                            "action": f"اكتمل الفصل {idx}/{total} ✓",
                            "status_badge": "SOLVED",
                        },
                    )
            time.sleep(per_ch_wait)

        stats = self._get_course_stats(section_id, total)
        if cam is not None:
            course_url = f"{self.TP_HOME}course/{content_id}"
            final_shot = cam.capture_url(course_url, wait_sec=2.2)
            if final_shot:
                stats["final_screenshot"] = final_shot
                stats["final_url"] = course_url
                self.emit(
                    "frame",
                    frame={
                        "url": course_url,
                        "screenshot": final_shot,
                        "action": "تم التقاط صورة النتيجة النهائية للمنهج ✓",
                        "status_badge": "DONE",
                    },
                )
        return stats


# ======================= محرك SPX (الثقافة المالية) =======================


class SPXClient(_Hooks):
    BASE = os.environ.get("SPX_BASE_URL", "https://egy.app.spx-learning-square.com/api/v1").rstrip("/")
    ORIGIN = os.environ.get("SPX_ORIGIN", "https://egy.app.spx-learning-square.com").rstrip("/")

    def __init__(self, stop=None, event=None):
        super().__init__(stop=stop, event=event)
        self.session = requests.Session()
        _apply_proxy(self.session)
        self.session.headers.update({
            "User-Agent": UA_FIREFOX,
            "Accept": "application/json, text/plain, */*",
            "Content-Type": "application/json",
            "Origin": self.ORIGIN,
            "Referer": f"{self.ORIGIN}/login",
            "Accept-Language": "en-US,en;q=0.9,ar;q=0.8",
        })
        self.subjects = []

    def login(self, login_id, password):
        url = f"{self.BASE}/auth/login"
        self.emit("info", text=f"POST {url}")
        r = self.session.post(
            url,
            json={"login_id": login_id, "password": password},
            timeout=TIMEOUT,
        )
        body = safe_json(r) or {}
        self.emit("info", text=f"استجابة SPX Login: HTTP {r.status_code}")
        if _is_geo_or_waf_block(r):
            self.emit("err", text="حماية CloudFront على SPX حظرت اتصال السيرفر الأجنبي (HTTP 403) — شغّل من مصر أو أضف SOLVER_PROXY_URL مصري في .env.")
            raise SolverError("منصة SPX محظورة على السيرفرات الخارجية (مطلوب تشغيل محلي من مصر أو SOLVER_PROXY_URL مصري في .env).")
        if r.status_code != 200 or not body.get("success"):
            detail = _short_err(r)
            self.emit("err", text=f"فشل دخول SPX ({detail})")
            raise SolverError(f"تعذّر تسجيل الدخول إلى منصة الثقافة المالية ({detail}).")
        me_r = self.session.get(f"{self.BASE}/auth/me", timeout=TIMEOUT)
        me = safe_json(me_r) or {}
        userinfo = me.get("data") or body.get("data") or {}
        if not userinfo.get("id"):
            detail = _short_err(me_r)
            self.emit("err", text=f"تعذّر قراءة بيانات SPX ({detail})")
            raise SolverError("بيانات الثقافة المالية غير متوفرة لهذا الحساب.")
        subj_r = self.session.get(f"{self.BASE}/subjects", timeout=TIMEOUT)
        raw = (safe_json(subj_r) or {}).get("data") or []
        valid = [s for s in raw if s.get("kind") != "game" and (s.get("total_items") or 0) > 0]
        self.subjects = valid or [s for s in raw if s.get("kind") != "game"]
        self.emit("info", text=f"مواد SPX المتاحة: {len(self.subjects)}")
        return userinfo

    def _get_curriculum(self, subject_id):
        data = (
            safe_json(self.session.get(f"{self.BASE}/subjects/{subject_id}/curriculum", timeout=TIMEOUT))
            or {}
        ).get("data")
        return data if isinstance(data, list) else []

    def _solve_chapter(self, subject_id, chapter_id):
        r = self.session.get(f"{self.BASE}/chapters/{chapter_id}/blocks", timeout=TIMEOUT)
        if r.status_code != 200:
            return False
        data = (safe_json(r) or {}).get("data") or {}
        chapter_info = data.get("chapter") or {}
        if chapter_info.get("is_completed"):
            return True

        cleared = set(chapter_info.get("cleared_block_ids") or [])
        q_blocks = [
            b for b in (data.get("blocks") or [])
            if b.get("type") == "question" and b.get("id") not in cleared
        ]

        for block in q_blocks:
            self.check()
            for opt in (block.get("options") or []):
                ans_r = self.session.post(
                    f"{self.BASE}/chapters/{chapter_id}/answer",
                    json={"block_id": block["id"], "selected_option_id": opt["id"], "hint_used": 0},
                    timeout=TIMEOUT,
                )
                ans_data = (safe_json(ans_r) or {}).get("data") or {}
                if ans_r.status_code == 200 and ans_data.get("is_correct"):
                    break
                time.sleep(0.03)

        comp_r = self.session.post(f"{self.BASE}/chapters/{chapter_id}/complete", json={}, timeout=TIMEOUT)
        comp_body = safe_json(comp_r) or {}
        if comp_r.status_code == 200 and comp_body.get("success"):
            self.session.post(
                f"{self.BASE}/subjects/{subject_id}/achievements/unlock", json={}, timeout=TIMEOUT
            )
            return True
        return False

    def _complete_review(self, review_id):
        self.session.get(f"{self.BASE}/reviews/{review_id}/items", timeout=TIMEOUT)
        r = self.session.post(f"{self.BASE}/reviews/{review_id}/complete", json={}, timeout=TIMEOUT)
        return r.status_code == 200 and bool((safe_json(r) or {}).get("success"))

    def _solve_test(self, test_id):
        known_correct = {}
        tried_wrong = {}
        best_passed = False

        for _ in range(1, 11):
            self.check()
            start_r = self.session.post(f"{self.BASE}/tests/{test_id}/start", json={}, timeout=TIMEOUT)
            if start_r.status_code != 200:
                return best_passed

            data = (safe_json(start_r) or {}).get("data") or {}
            test_questions = data.get("test_questions") or []
            options_dict = data.get("options") or {}
            if not test_questions:
                return False

            chosen_map = {}
            for tq in test_questions:
                tq_id = tq["id"]
                q_id = str(tq["question_id"])
                opts = options_dict.get(q_id) or []
                if not opts:
                    continue
                if q_id in known_correct:
                    selected_id = known_correct[q_id]
                else:
                    bad = tried_wrong.get(q_id, set())
                    selected_id = next((o["id"] for o in opts if o["id"] not in bad), opts[0]["id"])
                chosen_map[tq_id] = (q_id, selected_id)
                self.session.put(
                    f"{self.BASE}/tests/{test_id}/questions/{tq_id}/answer",
                    json={"selected_option_id": selected_id},
                    timeout=TIMEOUT,
                )

            sub_r = self.session.post(f"{self.BASE}/tests/{test_id}/submit", json={}, timeout=TIMEOUT)
            sub_body = safe_json(sub_r) or {}
            if sub_r.status_code != 200 or not sub_body.get("success"):
                return best_passed

            sub_data = sub_body.get("data") or {}
            resp_info = sub_data.get("response") or {}
            score = resp_info.get("total_score", 0) or 0
            if resp_info.get("passed"):
                best_passed = True

            for qr in sub_data.get("question_responses") or []:
                tq_id = qr.get("test_question_id")
                if tq_id not in chosen_map:
                    continue
                q_id, opt_id = chosen_map[tq_id]
                if qr.get("correct_option_id") is not None:
                    known_correct[q_id] = qr["correct_option_id"]
                elif qr.get("is_correct"):
                    known_correct[q_id] = opt_id
                else:
                    tried_wrong.setdefault(q_id, set()).add(opt_id)

            if score >= 100:
                return True
            time.sleep(0.3)

        return best_passed

    def run_all(self, progress_cb, delay_sec=0):
        total_chapters_all = 0
        done_chapters_all = 0
        total_items_all = 0
        done_items_all = 0

        for sub in self.subjects:
            self.check()
            sid = sub["id"]
            label = sub.get("name") or "ثقافة مالية"
            self.session.headers.update({"Referer": f"{self.ORIGIN}/subjects/{sid}/curriculum"})
            self.session.post(f"{self.BASE}/subjects/{sid}/media-cookie", json={}, timeout=TIMEOUT)

            loops = 0
            while True:
                self.check()
                loops += 1
                if loops > MAX_SPX_LOOPS:
                    self.emit("warn", text=f"توقف طويل في مادة {label}، تم تجاوزها.")
                    break
                curriculum = self._get_curriculum(sid)
                if not curriculum:
                    break
                all_items = [item for unit in curriculum for item in (unit.get("items") or [])]
                done_count = sum(1 for item in all_items if item.get("is_completed"))
                total = max(len(all_items), 1)
                progress_cb(label, done_count, total)
                per_item_wait = (delay_sec / total) if delay_sec > 0 else 0.1

                next_item = None
                for unit in curriculum:
                    for item in unit.get("items") or []:
                        if item.get("is_unlocked") and not item.get("is_completed"):
                            next_item = item
                            break
                    if next_item:
                        break

                if not next_item:
                    break

                item_id = next_item["id"]
                item_type = next_item.get("item_type", "")
                self.emit(
                    "item",
                    label=label,
                    index=done_count + 1,
                    total=total,
                    name=_title(next_item, f"عنصر {done_count + 1}"),
                    item_type=item_type,
                )
                try:
                    if item_type == "chapter":
                        ok = self._solve_chapter(sid, item_id)
                    elif item_type == "review":
                        ok = self._complete_review(item_id)
                    elif item_type == "test":
                        ok = self._solve_test(item_id)
                    else:
                        break
                except requests.exceptions.Timeout:
                    self.emit("warn", text=f"مهلة الاتصال انتهت في {item_type} {item_id}، إعادة محاولة…")
                    time.sleep(1)
                    continue
                except Canceled:
                    raise
                except Exception as exc:
                    self.emit("err", text=f"خطأ أثناء حل عنصر SPX ({item_type} {item_id}): {exc}")
                    break

                if not ok:
                    self.emit("warn", text=f"توقّف العنصر {item_type} ({item_id}) بدون إكمال.")
                    break
                time.sleep(per_item_wait)

            final_curr = self._get_curriculum(sid)
            final_items = [item for unit in final_curr for item in (unit.get("items") or [])]
            ch_items = [i for i in final_items if i.get("item_type") == "chapter"]
            total_chapters_all += len(ch_items)
            done_chapters_all += sum(1 for i in ch_items if i.get("is_completed"))
            total_items_all += len(final_items)
            done_items_all += sum(1 for i in final_items if i.get("is_completed"))

        return {
            "done_chapters": done_chapters_all,
            "total_chapters": total_chapters_all,
            "done_points": done_items_all,
            "total_points": total_items_all,
            "points_label": "العناصر",
        }


# ======================= محرك TOFAS (Sprix Portal) =======================

_TOFAS_CACHE_LOCK = threading.Lock()
_TOFAS_CACHE_PATH = Path(__file__).resolve().parent / ".tofas_cache"
_TOFAS_TMP_CACHE_PATH = Path(tempfile.gettempdir()) / "madel_tofas_cache.json"

TOFAS_TESTS = {
    "java_ar": [f"t-js-l1-ar-{i}" for i in range(1, 6)],
    "java_en": [f"t-js-l1-en-{i}" for i in range(1, 6)],
}


def _read_tofas_cache():
    with _TOFAS_CACHE_LOCK:
        merged = {}
        for p in (_TOFAS_CACHE_PATH, _TOFAS_TMP_CACHE_PATH):
            if p.exists():
                try:
                    data = json.loads(p.read_text(encoding="utf-8"))
                    if isinstance(data, dict):
                        merged.update(data)
                except (json.JSONDecodeError, OSError):
                    pass
        return merged


def _write_tofas_cache(data):
    with _TOFAS_CACHE_LOCK:
        existing = {}
        for p in (_TOFAS_CACHE_PATH, _TOFAS_TMP_CACHE_PATH):
            if p.exists():
                try:
                    cur = json.loads(p.read_text(encoding="utf-8"))
                    if isinstance(cur, dict):
                        existing.update(cur)
                except (json.JSONDecodeError, OSError):
                    pass
        existing.update(data)
        payload = json.dumps(existing, ensure_ascii=False, indent=2)
        for p in (_TOFAS_CACHE_PATH, _TOFAS_TMP_CACHE_PATH):
            try:
                p.write_text(payload, encoding="utf-8")
                break
            except OSError:
                continue


class TofasClient(_Hooks):
    API = os.environ.get("TOFAS_API_URL", "https://egy.learning.programming-sc.com").rstrip("/")
    MODE = os.environ.get("TOFAS_MODE", "practice")
    UA_MOBILE = (
        "Mozilla/5.0 (Linux; Android 14; Infinix X6531B) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/158.0.0.0 Mobile Safari/537.36"
    )

    def __init__(self, stop=None, event=None):
        super().__init__(stop=stop, event=event)
        self.session = requests.Session()
        _apply_proxy(self.session)
        self.session.headers.update({
            "accept": "application/json, text/plain, */*",
            "content-type": "application/json",
            "origin": self.API,
            "user-agent": self.UA_MOBILE,
        })

    def login(self, student_id, password):
        self.check()
        self.session.headers["referer"] = f"{self.API}/login"
        url = f"{self.API}/api/auth/login"
        self.emit("info", text=f"POST {url}")
        r = self.session.post(
            url,
            json={"username": student_id, "password": password},
            timeout=TIMEOUT,
        )
        self.emit("info", text=f"استجابة TOFAS Login: HTTP {r.status_code}")
        if _is_geo_or_waf_block(r):
            self.emit("err", text="حماية CloudFront على TOFAS حظرت اتصال السيرفر الأجنبي (HTTP 403) — شغّل من مصر أو أضف SOLVER_PROXY_URL مصري في .env.")
            raise SolverError("منصة TOFAS محظورة على السيرفرات الخارجية (مطلوب تشغيل محلي من مصر أو SOLVER_PROXY_URL مصري في .env).")
        if r.status_code != 200:
            detail = _short_err(r)
            self.emit("err", text=f"فشل دخول TOFAS ({detail})")
            raise SolverError(f"كود الطالب أو كلمة المرور غير صحيحة (منصة TOFAS — HTTP {r.status_code}).")
        data = safe_json(r) if r.headers.get("content-type", "").startswith("application/json") else None
        tok = self.session.cookies.get("auth_token") or (data.get("token") if isinstance(data, dict) else None)
        if not tok:
            self.emit("err", text="منصة TOFAS لم تُرجع auth_token أو token بعد الدخول.")
            raise SolverError("تعذّر الحصول على جلسة الدخول من منصة TOFAS.")
        self.session.headers["cookie"] = f"auth_token={tok}"
        return data if isinstance(data, dict) else {}

    def _try_end(self, aid):
        for ep in (f"/api/attempts/{aid}/cancel", f"/api/attempts/{aid}/submit"):
            try:
                if self.session.post(f"{self.API}{ep}", timeout=TIMEOUT).status_code == 200:
                    return True
            except requests.RequestException:
                pass
        return False

    def begin(self, tid):
        self.check()
        try:
            r = self.session.get(
                f"{self.API}/api/attempts/current?test_id={tid}&mode={self.MODE}",
                timeout=TIMEOUT,
            )
            cur = safe_json(r) if r.status_code == 200 else None
            if isinstance(cur, dict) and cur.get("id"):
                self._try_end(cur["id"])
        except requests.RequestException:
            pass

        self.session.headers["referer"] = f"{self.API}/practice/{tid}?mode={self.MODE}&questionIndex=0"
        try:
            r = self.session.post(
                f"{self.API}/api/attempts/start",
                json={"test_id": tid, "mode": self.MODE},
                timeout=TIMEOUT,
            )
            if r.status_code == 200:
                d = safe_json(r) or {}
                if isinstance(d, dict):
                    return d.get("id") or d.get("attempt_id") or (d.get("data") or {}).get("id")
        except requests.RequestException:
            pass
        return None

    def questions(self, tid):
        try:
            r = self.session.get(f"{self.API}/api/tests/{tid}/questions", timeout=TIMEOUT)
            if r.status_code == 200:
                d = safe_json(r)
                if isinstance(d, list):
                    return d
                if isinstance(d, dict):
                    return d.get("questions") or d.get("data") or []
        except requests.RequestException:
            pass
        return []

    def submit(self, aid, qid, ans):
        try:
            return self.session.post(
                f"{self.API}/api/attempts/{aid}/answers",
                json={"question_id": qid, "selected_answer_id": ans},
                timeout=TIMEOUT,
            )
        except requests.RequestException:
            return None

    def _run_test(self, tid, bank, idx, total_tests, progress=None):
        self.check()
        a1 = self.begin(tid)
        if not a1:
            self.emit("warn", text=f"{tid}: تعذّر بدء المحاولة، تم التخطي.")
            return False, 0, 0
        qs = self.questions(tid)
        if not qs:
            self.emit("warn", text=f"{tid}: لم يتم العثور على أسئلة، تم التخطي.")
            return False, 0, 0

        q_total = len(qs)
        missing = sum(1 for q in qs if (q.get("id") or q.get("question_id")) not in bank)
        self.emit(
            "info",
            text=f"النموذج {idx}/{total_tests} ({tid}): {q_total} سؤال"
            + (f" — فحص {missing} سؤال جديد…" if missing else " — محفوظ في الكاش، جاري الحل…"),
        )
        self.emit(
            "frame",
            frame={
                "platform": "TOFAS",
                "url": f"{self.API}/practice/{tid}?mode={self.MODE}",
                "chapter": f"النموذج {idx}/{total_tests} — {tid}",
                "chapter_index": idx,
                "chapter_total": total_tests,
                "action": f"فحص وحل {q_total} سؤال مباشر…",
                "code_title": f"{tid}.tofas",
                "code": f"// TOFAS Live Session\nTest: {tid}\nQuestions: {q_total}\nCached Answers: {len(bank)}",
                "highlight": f"Attempt #{a1}",
                "status_badge": "SCANNING",
            },
        )
        if progress:
            progress(tid, idx - 1, total_tests, f"{tid}: فحص الأسئلة ({q_total})")

        fresh = False
        for q_idx, q in enumerate(qs, 1):
            self.check()
            qid = q.get("id") or q.get("question_id")
            if qid in bank:
                continue
            opts = q.get("options") or q.get("answers") or []
            if not opts:
                continue
            r = self.submit(a1, qid, opts[0].get("id"))
            if r is not None and r.status_code == 200:
                d = safe_json(r) or {}
                if d.get("is_correct"):
                    bank[qid] = opts[0]["id"]
                    fresh = True
                elif d.get("correct_answer_id"):
                    bank[qid] = d["correct_answer_id"]
                    fresh = True
            if progress and (q_idx % 3 == 0 or q_idx == q_total):
                progress(tid, idx - 1, total_tests, f"{tid}: فحص ({q_idx}/{q_total})")
            time.sleep(0.18)

        if fresh:
            _write_tofas_cache(bank)

        self.check()
        self.emit("info", text=f"{tid}: جاري إرسال الإجابات الصحيحة…")
        a2 = self.begin(tid)
        if not a2:
            self.emit("warn", text=f"{tid}: تعذّر بدء محاولة الحل النهائي.")
            return False, 0, q_total
        qs2 = self.questions(tid)
        if not qs2:
            return False, 0, q_total

        answered = 0
        q2_total = len(qs2)
        for q_idx, q in enumerate(qs2, 1):
            self.check()
            qid = q.get("id") or q.get("question_id")
            if qid in bank:
                res = self.submit(a2, qid, bank[qid])
                if res is not None and res.status_code == 200:
                    answered += 1
            if progress and (q_idx % 3 == 0 or q_idx == q2_total):
                progress(tid, idx - 1, total_tests, f"{tid}: جاري الحل ({q_idx}/{q2_total})")
            time.sleep(0.18)

        self.emit("ok", text=f"{tid}: اكتمل الحل ({answered}/{q2_total} سؤال).")
        if progress:
            progress(tid, idx, total_tests, f"تم {idx} من {total_tests} نموذج")
        return True, answered, q2_total

    def run_suite(self, course_key, progress=None, max_tests=None):
        tests = TOFAS_TESTS.get(course_key) or []
        if max_tests and max_tests > 0:
            tests = tests[:max_tests]
        total_tests = len(tests)
        bank = _read_tofas_cache()
        self.emit("info", text=f"بنك الإجابات المحفوظ: {len(bank)} سؤال — {total_tests} نماذج في الانتظار.")

        done_tests = 0
        done_questions = 0
        total_questions = 0

        for idx, tid in enumerate(tests, 1):
            self.check()
            ok, answered, q_total = self._run_test(tid, bank, idx, total_tests, progress)
            if ok:
                done_tests += 1
            done_questions += answered
            total_questions += q_total
            if idx < total_tests:
                time.sleep(0.4)

        return {
            "done_chapters": done_tests,
            "total_chapters": total_tests,
            "done_points": done_questions,
            "total_points": total_questions,
            "points_label": "الأسئلة",
        }
