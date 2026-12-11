"""التصوير المباشر الحقيقي (LIVE CAM) عبر Chrome Headless + Selenium.

يلتقط صورًا حقيقية لصفحات الشباتر (مثل https://me-tp.qureo.education/chapter/90001)
أثناء الحل، وصورة نهائية لصفحة المنهج (https://me-tp.qureo.education/course/javascript_ar)
عند الانتهاء — مع الحفاظ الكامل على تحقق HTTPS/TLS القياسي، وإغلاق المتصفح فور انتهاء العملية.
"""

import base64
import os
import time


class LiveCamCapture:
    def __init__(self, log_fn=None):
        self._log = log_fn or (lambda *_a: None)
        self._driver = None
        self._ready = False

    def start(self, cookies_iter, base_origin="https://me-tp.qureo.education"):
        if os.environ.get("VERCEL"):
            return False
        try:
            from selenium import webdriver
            from selenium.webdriver.chrome.options import Options
        except ImportError:
            return False

        try:
            opts = Options()
            opts.add_argument("--headless=new")
            opts.add_argument("--window-size=1280,760")
            opts.add_argument("--disable-gpu")
            opts.add_argument("--no-sandbox")
            opts.add_argument("--disable-dev-shm-usage")
            opts.add_argument("--lang=ar")
            opts.add_argument("--mute-audio")
            self._driver = webdriver.Chrome(options=opts)
            self._driver.set_page_load_timeout(20)
            self._driver.get(base_origin)
            time.sleep(0.6)
            for c in cookies_iter:
                try:
                    name = getattr(c, "name", None)
                    val = getattr(c, "value", None)
                    if not name or val is None:
                        continue
                    cookie_dict = {"name": name, "value": val, "path": "/"}
                    dom = getattr(c, "domain", None)
                    if dom and "qureo.education" in dom:
                        cookie_dict["domain"] = dom
                    self._driver.add_cookie(cookie_dict)
                except Exception:
                    pass
            self._ready = True
            self._log("ok", "تم تشغيل كاميرا التصوير المباشر (LIVE CAM) بنجاح.")
            return True
        except Exception as exc:
            self._log("warn", f"تعذّر تشغيل التصوير المباشر بالمتصفح: {exc}")
            self.close()
            return False

    def capture_url(self, url, wait_sec=1.5):
        if not self._ready or self._driver is None:
            return None
        try:
            self._driver.get(url)
            time.sleep(wait_sec)
            png_bytes = self._driver.get_screenshot_as_png()
            b64 = base64.b64encode(png_bytes).decode("ascii")
            return f"data:image/png;base64,{b64}"
        except Exception:
            return None

    def close(self):
        self._ready = False
        if self._driver is not None:
            try:
                self._driver.quit()
            except Exception:
                pass
            self._driver = None
