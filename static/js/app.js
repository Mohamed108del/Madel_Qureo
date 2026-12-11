/* حَلّها — واجهة المستخدم.
   بدون أي مكتبات، وبدون أي كتابة لكلمة المرور في أي مكان بعد الإرسال. */
(function () {
  "use strict";

  var C = 2 * Math.PI * 52; // محيط حلقة التقدم

  var ICONS = {
    check: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 6.5"/></svg>',
    arrow: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 5l-7 7 7 7"/></svg>',
    warn: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 8.5v4.5"/><circle cx="12" cy="16.6" r="0.9" fill="currentColor" stroke="none"/><path d="M10.3 3.9L2.6 17.2A1.8 1.8 0 004.2 20h15.6a1.8 1.8 0 001.6-2.8L13.7 3.9a1.9 1.9 0 00-3.4 0z"/></svg>',
    info: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 11v5.5"/><circle cx="12" cy="7.8" r="0.9" fill="currentColor" stroke="none"/></svg>',
    code: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="square"><path d="M8 9l-4 3 4 3M16 9l4 3-4 3M13.5 6l-3 12"/></svg>',
    cash: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="square"><rect x="3" y="6.5" width="18" height="11" rx="1.5"/><circle cx="12" cy="12" r="2.6"/></svg>',
    tofas: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="square"><path d="M9 4h6v3H9z"/><path d="M9 5.5H5.5v15h13v-15H15"/><path d="M8.5 13l2.3 2.3 4.7-4.8"/></svg>',
    fix: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="square"><path d="M13 3L4 14h7l-1 7 9-11h-7l1-7z"/></svg>',
    js: '<svg viewBox="0 0 24 24" fill="none"><rect x="2" y="2" width="20" height="20" rx="5" fill="#f7df1e"/><path d="M10.8 16.9c0 1.4-.8 2.1-2.1 2.1-.9 0-1.6-.4-2-1.1l1.2-.7c.2.4.4.7.8.7.4 0 .7-.2.7-.9v-5h1.4v4.9zm5.9-1.1c0 1.4-1 2.3-2.6 2.3-1.2 0-2.1-.5-2.6-1.4l1.2-.7c.3.5.7.9 1.4.9.6 0 1-.3 1-.7 0-.5-.4-.7-1.2-1l-.5-.2c-1.3-.5-2-1.1-2-2.3 0-1.2 1-2.1 2.4-2.1 1 0 1.8.4 2.3 1.2l-1.1.7c-.3-.4-.6-.6-1.1-.6-.5 0-.9.3-.9.6 0 .4.3.6 1 .9l.5.2c1.4.5 2.2 1.1 2.2 2.2z" fill="#111"/></svg>',
    py: '<svg viewBox="0 0 24 24" fill="none"><path d="M11.9 2.5c-3.4 0-3.2 1.5-3.2 1.5v1.6h3.3v.5H7.4S4.5 5.8 4.5 9.3s2.5 3.4 2.5 3.4h1.5v-1.8s-.1-2.4 2.4-2.4h3.3s2.1 0 2.1-2V4.7s.3-2.2-4.4-2.2zm-1.6 1.3a.7.7 0 110 1.4.7.7 0 010-1.4z" fill="#38bdf8"/><path d="M12.1 21.5c3.4 0 3.2-1.5 3.2-1.5v-1.6H12v-.5h4.6s2.9.3 2.9-3.2-2.5-3.4-2.5-3.4h-1.5v1.8s.1 2.4-2.4 2.4H9.8s-2.1 0-2.1 2v1.8s-.3 2.2 4.4 2.2zm1.6-1.3a.7.7 0 110-1.4.7.7 0 010 1.4z" fill="#fbbf24"/></svg>',
    fin: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M15 9.5c0-1.4-1.3-2.5-3-2.5s-3 1.1-3 2.5 1.3 2 3 2.5 3 1.1 3 2.5-1.3 2.5-3 2.5-3-1.1-3-2.5"/><path d="M12 5.5v1.5M12 17v1.5"/></svg>',
    bundle: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2L2 7l10 5 10-5-10-5z"/><path d="M2 12l10 5 10-5"/><path d="M2 17l10 5 10-5"/></svg>',
    vip: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 17l2-10 4.5 4.5L12 5l2.5 6.5L19 7l2 10H3z"/><path d="M4 20h16"/></svg>',
    clock: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 1.8"/></svg>'
  };

  var state = {
    catalog: null,
    store: null,
    accountCode: "",
    customPicked: [],
    payDraft: null,
    grade: 2,
    courseKey: null,
    jobId: null,
    job: null,
    pollTimer: null,
    streaming: false,
    streamAbort: null,
    renderedEvents: 0,
    stepNodes: {},
    starting: false
  };

  var views = {};
  var $ = function (sel, root) { return (root || document).querySelector(sel); };
  var $$ = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };

  /* ---------------------------- أدوات ---------------------------- */

  function el(tag, props, kids) {
    var node = document.createElement(tag);
    if (props) {
      Object.keys(props).forEach(function (key) {
        var value = props[key];
        if (value === null || value === undefined || value === false) return;
        if (key === "class") node.className = value;
        else if (key === "text") node.textContent = value;
        else if (key === "html") node.innerHTML = value;
        else if (key.slice(0, 2) === "on") node.addEventListener(key.slice(2), value);
        else node.setAttribute(key, value === true ? "" : value);
      });
    }
    (kids || []).forEach(function (kid) {
      if (kid === null || kid === undefined || kid === false) return;
      node.appendChild(typeof kid === "string" ? document.createTextNode(kid) : kid);
    });
    return node;
  }

  function fmtClock(seconds) {
    var total = Math.max(0, Math.round(Number(seconds) || 0));
    var mins = Math.floor(total / 60);
    var secs = total % 60;
    return (mins < 10 ? "0" : "") + mins + ":" + (secs < 10 ? "0" : "") + secs;
  }

  function fmtDuration(seconds) {
    var total = Math.max(0, Math.round(Number(seconds) || 0));
    if (total < 60) return total + " ثانية";
    var mins = Math.floor(total / 60);
    var secs = total % 60;
    if (mins < 60) return secs ? mins + " د " + secs + " ث" : mins + " دقيقة";
    var hours = Math.floor(mins / 60);
    return hours + " س " + (mins % 60) + " د";
  }

  function fmtClock(seconds) {
    var total = Math.max(0, Math.round(Number(seconds) || 0));
    var m = Math.floor(total / 60);
    var s = total % 60;
    return (m < 10 ? "0" : "") + m + ":" + (s < 10 ? "0" : "") + s;
  }

  function go(hash) {
    if (location.hash === hash) route();
    else location.hash = hash;
  }

  function setTitle(text) {
    document.title = text ? text + " — حَلّها" : "حَلّها — خلّص منهجك كله";
  }

  function api(path, options) {
    return fetch(path, Object.assign({ headers: { "Content-Type": "application/json" } }, options || {}))
      .then(function (res) {
        return res.json().catch(function () { return {}; }).then(function (body) {
          if (!res.ok) {
            var message = body && body.detail;
            if (Array.isArray(message)) message = "البيانات المرسلة ناقصة أو غير صحيحة.";
            throw new Error(message || "حصلت مشكلة في الاتصال بالسيرفر.");
          }
          return body;
        });
      });
  }

  /* ---------------------------- التوجيه ---------------------------- */

  function parseHash() {
    var raw = location.hash.replace(/^#/, "");
    var split = raw.split("?");
    return {
      segments: split[0].split("/").filter(Boolean),
      params: new URLSearchParams(split[1] || "")
    };
  }

  function showView(name) {
    document.body.setAttribute("data-view", name);
    Object.keys(views).forEach(function (key) {
      views[key].hidden = key !== name;
    });
    $$(".nav-link").forEach(function (link) {
      link.classList.toggle("is-active", link.getAttribute("data-route") === name);
    });
    window.scrollTo({ top: 0, behavior: "auto" });
  }

  function route() {
    var parsed = parseHash();
    var name = parsed.segments[0] || "home";

    if (name === "store") {
      stopPolling();
      showView("store");
      setTitle("المتجر");
      renderStore();
      return;
    }
    if (name === "start") {
      stopPolling();
      showView("start");
      setTitle("ابدأ الحل");
      renderStart(parsed.params);
      return;
    }
    if (name === "progress") {
      var jobId = parsed.segments[1];
      if (!jobId) return go("#/start");
      showView("progress");
      setTitle("جاري الحل");
      beginProgress(jobId);
      return;
    }
    if (name === "results") {
      stopPolling();
      var id = parsed.segments[1];
      if (!id) return go("#/");
      showView("results");
      setTitle("النتيجة");
      loadResults(id);
      return;
    }
    stopPolling();
    showView("home");
    setTitle("");
    renderHome();
  }

  /* ---------------------------- الرئيسية ---------------------------- */

  function renderHome() {
    var grid = $("#grade-grid");
    if (!grid || !state.catalog) return;
    if (grid.dataset.ready === "1") return;
    grid.dataset.ready = "1";
    grid.innerHTML = "";

    state.catalog.grades.forEach(function (grade) {
      var courses = grade.items.filter(function (item) { return item.kind === "course"; });
      var platforms = [];
      courses.forEach(function (course) {
        course.platforms.forEach(function (p) { if (platforms.indexOf(p) === -1) platforms.push(p); });
      });

      var isTofas = grade.id === "tofas" || grade.is_new;
      var isDanger = grade.theme === "danger" || grade.id === "real_fix";
      var chips = el("div", { class: "chips" },
        platforms.map(function (p) { return el("span", { class: "chip" + (isDanger ? " chip--danger" : ""), text: p }); })
          .concat([el("span", { class: "chip chip--muted", text: courses.length + " مادة" })]));

      var rows = el("ul", { class: "course-rows" },
        courses.map(function (course) {
          return isTofas
            ? el("li", {}, [el("span", { dir: "ltr", text: course.title })])
            : el("li", { text: course.title });
        }));

      var icon = isDanger
        ? ICONS.fix
        : (isTofas ? ICONS.tofas : (platforms.indexOf("SPX") >= 0 ? ICONS.cash : ICONS.code));

      var cardClass = "grade-card" + (isTofas ? " grade-card--new" : "") + (isDanger ? " grade-card--danger" : "");
      var cornerBadge = isTofas
        ? el("span", { class: "badge-new", text: "NEW" })
        : (isDanger ? el("span", { class: "badge-full", text: "FULL" }) : null);

      grid.appendChild(el("a", {
        class: cardClass,
        href: "#/start?grade=" + grade.id
      }, [
        cornerBadge,
        el("div", { class: "grade-head" }, [
          el("span", { class: "grade-icon", html: icon }),
          el("div", {}, [
            el("div", { class: "grade-title", text: grade.name }),
            el("div", { class: "grade-tag", text: grade.tag })
          ])
        ]),
        chips,
        rows,
        el("span", { class: "grade-cta" }, [
          document.createTextNode("ابدأ"),
          el("span", { class: "grade-cta-circle", html: ICONS.arrow })
        ])
      ]));
    });
  }

  /* ---------------------------- شاشة البدء ---------------------------- */

  function gradeById(id) {
    if (!state.catalog || id === null || id === undefined || id === "") return null;
    for (var i = 0; i < state.catalog.grades.length; i += 1) {
      if (String(state.catalog.grades[i].id) === String(id)) return state.catalog.grades[i];
    }
    return null;
  }

  function syncStudentInputMode(gradeId) {
    var input = $("#student-id");
    if (!input) return;
    input.setAttribute("inputmode", String(gradeId) === "tofas" ? "text" : "numeric");
  }

  function renderStart(params) {
    if (!state.catalog) return;
    var wanted = params.get("grade");
    var grade = gradeById(wanted) || gradeById(state.grade) || state.catalog.grades[0];
    var wantedCourse = params.get("course");

    state.grade = grade.id;
    syncStudentInputMode(grade.id);
    renderGradePicker(grade.id);

    var items = grade.items;
    var pick = wantedCourse && items.some(function (i) { return i.key === wantedCourse; })
      ? wantedCourse
      : items[0].key;
    renderCoursePicker(items, pick);
  }

  function renderGradePicker(activeId) {
    var host = $("#grade-picker");
    host.innerHTML = "";
    var mainGrades = state.catalog.grades.filter(function (g) { return !g.is_solo && !g.is_new; });
    var extraGrades = state.catalog.grades.filter(function (g) { return !!g.is_solo || !!g.is_new; });

    var mainRow = el("div", { class: "segmented" });
    mainGrades.forEach(function (grade) {
      var btn = el("button", {
        class: "seg-btn",
        type: "button",
        role: "radio",
        "aria-checked": String(String(grade.id) === String(activeId)),
        text: grade.name,
        onclick: function () {
          if (String(state.grade) === String(grade.id)) return;
          state.grade = grade.id;
          syncStudentInputMode(grade.id);
          renderGradePicker(grade.id);
          var items = grade.items;
          renderCoursePicker(items, items[0].key);
        }
      });
      mainRow.appendChild(btn);
    });
    host.appendChild(mainRow);

    if (extraGrades.length) {
      var extraRow = el("div", { class: "segmented-extra" });
      extraGrades.forEach(function (grade) {
        var isDanger = grade.theme === "danger" || grade.id === "real_fix";
        var kids = [document.createTextNode(grade.name)];
        if (grade.is_new) {
          kids.push(el("span", { class: "badge-new badge-new--inline", text: "NEW" }));
        }
        extraRow.appendChild(el("div", { class: "segmented-solo" + (isDanger ? " segmented-solo--danger" : "") }, [
          el("button", {
            class: "seg-btn seg-btn--full" + (isDanger ? " seg-btn--danger" : ""),
            type: "button",
            role: "radio",
            "aria-checked": String(String(grade.id) === String(activeId)),
            onclick: function () {
              if (String(state.grade) === String(grade.id)) return;
              state.grade = grade.id;
              syncStudentInputMode(grade.id);
              renderGradePicker(grade.id);
              var items = grade.items;
              renderCoursePicker(items, items[0].key);
            }
          }, kids)
        ]));
      });
      host.appendChild(extraRow);
    }
  }

  function renderCoursePicker(items, activeKey) {
    var host = $("#course-picker");
    host.innerHTML = "";
    state.courseKey = activeKey;

    items.forEach(function (item) {
      var input = el("input", {
        type: "radio",
        name: "course",
        value: item.key,
        checked: item.key === activeKey,
        onchange: function () { selectCourse(item.key); }
      });

      var unlocked = isCourseKeyUnlocked(item.key);
      var badges = [el("span", { class: "option-tag", text: item.platforms.join(" + ") })];
      if (unlocked) {
        badges.unshift(el("span", { class: "badge-active", text: "مفعّل" }));
      }

      var label = el("label", {
        class: "option" + (item.key === activeKey ? " is-checked" : ""),
        "data-key": item.key
      }, [
        input,
        el("span", { class: "option-mark" }),
        el("span", { class: "option-text" }, [
          el("span", { class: "option-title", text: item.title + (unlocked ? " — حل مرة واحدة" : "") }),
          el("span", { class: "option-desc", text: item.desc })
        ]),
        el("span", { class: "option-badges" }, badges)
      ]);

      host.appendChild(label);
    });
  }

  function selectCourse(key) {
    state.courseKey = key;
    $$("#course-picker .option").forEach(function (node) {
      node.classList.toggle("is-checked", node.getAttribute("data-key") === key);
    });
  }

  function setFormError(message) {
    var box = $("#form-error");
    if (!message) {
      box.hidden = true;
      box.textContent = "";
      return;
    }
    box.textContent = message;
    box.hidden = false;
  }

  function setBusy(busy) {
    state.starting = busy;
    var btn = $("#start-btn");
    btn.disabled = busy;
    btn.querySelector(".btn-label").textContent = busy ? "جاري البدء…" : "ابدأ الحل";
    btn.querySelector(".spinner").hidden = !busy;
  }

  function applyDemoMode(on) {
    var idInput = $("#student-id");
    var passInput = $("#password");
    [idInput, passInput].forEach(function (input) {
      input.disabled = on;
      if (on) {
        input.dataset.saved = input.value;
        input.value = "";
        input.placeholder = "مش مطلوب في الوضع التجريبي";
      } else if (input.dataset.saved !== undefined) {
        input.value = input.dataset.saved;
        delete input.dataset.saved;
        input.placeholder = input.id === "student-id" ? "1234567890" : "••••••••";
      }
    });
  }

  function resetProgressUI() {
    state.renderedEvents = 0;
    state.stepNodes = {};
    $("#log").innerHTML = "";
    $("#step-list").innerHTML = "";
    $("#ring-fg").style.strokeDashoffset = String(C);
    $("#ring-num").textContent = "0%";
    $("#elapsed").textContent = "00:00";
    $("#progress-title").textContent = "جاري الحل…";
    $("#progress-sub").textContent = "جاري الاتصال بالسيرفر…";
    setCancelState("idle");
  }

  function startViaPolling(body) {
    return api("/api/jobs", { method: "POST", body: JSON.stringify(body) })
      .then(function (data) {
        $("#password").value = "";
        setBusy(false);
        loadStore();
        go("#/progress/" + data.job_id);
      })
      .catch(function (error) {
        setBusy(false);
        setFormError(error.message);
      });
  }

  function applyStreamSnapshot(snap, stateBox) {
    if (!snap || !snap.job_id) return;
    if (!stateBox.opened) {
      stateBox.opened = true;
      state.jobId = snap.job_id;
      state.job = snap;
      resetProgressUI();
      history.replaceState(null, "", "#/progress/" + snap.job_id);
      showView("progress");
      setTitle("جاري الحل");
    }
    state.job = snap;
    renderProgress(snap);
    if (snap.status !== "running" && !stateBox.finished) {
      stateBox.finished = true;
      state.streaming = false;
      state.streamAbort = null;
      history.replaceState(null, "", "#/results/" + snap.job_id);
      showView("results");
      setTitle("النتيجة");
      renderResults(snap);
    }
  }

  function submitStart(event) {
    event.preventDefault();
    if (state.starting) return;
    setFormError("");

    var demo = $("#demo-toggle").checked;
    var body = { course_key: state.courseKey, demo: demo, account_code: state.accountCode || "" };

    if (!demo) {
      var studentId = $("#student-id").value.trim();
      var password = $("#password").value;
      if (studentId.length < 4) {
        setFormError("اكتب كود الطالب صح (٤ أرقام على الأقل).");
        $("#student-id").focus();
        return;
      }
      if (!password) {
        setFormError("اكتب كلمة المرور.");
        $("#password").focus();
        return;
      }
      body.student_id = studentId;
      body.password = password;
    }

    if (typeof window.ReadableStream !== "function" || typeof window.TextDecoder !== "function") {
      setBusy(true);
      startViaPolling(body);
      return;
    }

    setBusy(true);
    stopPolling();
    if (state.streamAbort) {
      try { state.streamAbort.abort(); } catch (_) {}
    }
    var controller = typeof AbortController === "function" ? new AbortController() : null;
    state.streamAbort = controller;
    state.streaming = true;

    fetch("/api/jobs/stream", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
      signal: controller ? controller.signal : undefined
    })
      .then(function (res) {
        if (!res.ok) {
          return res.json().catch(function () { return {}; }).then(function (errBody) {
            var message = errBody && errBody.detail;
            if (Array.isArray(message)) message = "البيانات المرسلة ناقصة أو غير صحيحة.";
            throw new Error(message || "حصلت مشكلة في الاتصال بالسيرفر.");
          });
        }
        if (!res.body || !res.body.getReader) {
          state.streaming = false;
          throw new Error("STREAM_UNSUPPORTED");
        }
        $("#password").value = "";
        setBusy(false);
        loadStore();

        var reader = res.body.getReader();
        var decoder = new TextDecoder("utf-8");
        var buffer = "";
        var stateBox = { opened: false, finished: false };

        function pump() {
          return reader.read().then(function (chunk) {
            if (chunk.value) {
              buffer += decoder.decode(chunk.value, { stream: !chunk.done });
              var lines = buffer.split("\n");
              buffer = lines.pop() || "";
              lines.forEach(function (line) {
                var trimmed = line.trim();
                if (!trimmed) return;
                try {
                  applyStreamSnapshot(JSON.parse(trimmed), stateBox);
                } catch (_) {}
              });
            }
            if (chunk.done) {
              if (buffer.trim()) {
                try { applyStreamSnapshot(JSON.parse(buffer.trim()), stateBox); } catch (_) {}
              }
              state.streaming = false;
              state.streamAbort = null;
              if (!stateBox.finished && state.job && state.job.job_id) {
                if (state.job.status !== "running") {
                  applyStreamSnapshot(state.job, stateBox);
                } else {
                  beginProgress(state.job.job_id);
                }
              }
              return;
            }
            return pump();
          });
        }

        return pump();
      })
      .catch(function (error) {
        state.streaming = false;
        state.streamAbort = null;
        if (error && error.message === "STREAM_UNSUPPORTED") {
          startViaPolling(body);
          return;
        }
        setBusy(false);
        if (state.jobId && document.body.getAttribute("data-view") === "progress") {
          showFatal((error && error.message) || "انقطع البث مع السيرفر.");
        } else {
          setFormError((error && error.message) || "حصلت مشكلة في الاتصال بالسيرفر.");
        }
      });
  }

  /* ---------------------------- التقدم ---------------------------- */

  function stopPolling() {
    if (state.pollTimer) {
      clearInterval(state.pollTimer);
      state.pollTimer = null;
    }
  }

  function beginProgress(jobId) {
    if (state.streaming && state.jobId === jobId) {
      if (state.job) renderProgress(state.job);
      return;
    }
    if (state.jobId === jobId && state.pollTimer) return;
    stopPolling();
    state.jobId = jobId;
    state.job = null;
    resetProgressUI();

    poll(jobId);
    state.pollTimer = setInterval(function () { poll(jobId); }, 900);
  }

  function poll(jobId) {
    api("/api/jobs/" + jobId)
      .then(function (job) {
        state.job = job;
        renderProgress(job);
        if (job.status !== "running") {
          stopPolling();
          history.replaceState(null, "", "#/results/" + jobId);
          route();
        }
      })
      .catch(function (error) {
        stopPolling();
        showFatal(error.message);
      });
  }

  function overallPercent(job) {
    var current = 0;
    var total = 0;
    job.steps.forEach(function (step) {
      current += Number(step.current) || 0;
      total += Number(step.total) || 0;
    });
    if (total > 0) return Math.min(100, Math.round((current / total) * 100));
    var finished = job.steps.filter(function (s) { return s.status === "done"; }).length;
    return job.steps.length ? Math.round((finished / job.steps.length) * 100) : 0;
  }

  function renderProgress(job) {
    var pct = overallPercent(job);
    $("#ring-fg").style.strokeDashoffset = String(C * (1 - pct / 100));
    $("#ring-num").textContent = pct + "%";
    $("#elapsed").textContent = fmtClock(job.elapsed);
    $("#job-label").textContent = job.label;

    var running = job.steps.filter(function (s) { return s.status === "running"; })[0];
    if (running) {
      $("#progress-title").textContent = running.title;
      $("#progress-sub").textContent = running.note || "جاري التنفيذ…";
    } else if (job.status === "running") {
      $("#progress-sub").textContent = "جاري تجهيز العملية…";
    }

    renderSteps(job);
    renderLog(job);
    renderLiveViewport(job);
  }

  function renderLiveViewport(job) {
    var f = job.live_frame;
    if (!f) return;
    var urlEl = $("#live-url");
    var platEl = $("#live-plat");
    var chEl = $("#live-chapter");
    var badgeEl = $("#live-badge");
    var actEl = $("#live-action");
    var titleEl = $("#live-code-title");
    var hiEl = $("#live-highlight");
    var codeEl = $("#live-code");
    var shotWrap = $("#live-video-wrap");
    var shotImg = $("#live-shot");
    var fpsTag = $("#live-fps-tag");
    var countEl = $("#live-timeline-count");
    var tlEl = $("#live-timeline");
    if (!urlEl) return;

    if (f.url) urlEl.textContent = f.url;
    if (f.platform) platEl.textContent = f.platform;
    if (f.chapter) chEl.textContent = f.chapter;
    if (f.status_badge) badgeEl.textContent = f.status_badge;
    if (f.action) actEl.textContent = f.action;
    if (f.code_title) titleEl.textContent = f.code_title;
    if (f.code) codeEl.textContent = f.code;

    if (f.screenshot && shotWrap && shotImg) {
      if (shotImg.getAttribute("src") !== f.screenshot) {
        shotImg.setAttribute("src", f.screenshot);
        var prevCount = Number(shotWrap.dataset.frames || "0") + 1;
        shotWrap.dataset.frames = String(prevCount);
        if (fpsTag) fpsTag.textContent = "LIVE FRAME #" + prevCount;
      }
      shotWrap.hidden = false;
    }

    if (f.highlight) {
      hiEl.textContent = "✓ " + f.highlight;
      hiEl.hidden = false;
    } else {
      hiEl.hidden = true;
    }

    var total = Number(f.chapter_total) || 0;
    var cur = Number(f.chapter_index) || 0;
    if (total > 0) {
      countEl.textContent = cur + "/" + total;
      tlEl.innerHTML = "";
      var cap = Math.min(total, 42);
      for (var i = 1; i <= cap; i += 1) {
        var cls = "live-ch-dot" + (i < cur ? " is-done" : (i === cur ? " is-now" : ""));
        tlEl.appendChild(el("span", { class: cls, text: String(i) }));
      }
    }
  }

  function levelTag(level) {
    return { ok: "OK", warn: "WARN", err: "ERR", info: "INFO" }[level] || "INFO";
  }

  function statusLabel(status) {
    return {
      pending: "في الانتظار",
      queued: "في الانتظار",
      running: "جاري",
      done: "خلصت",
      partial: "جزئي",
      error: "خطأ"
    }[status] || status;
  }

  function renderSteps(job) {
    var host = $("#step-list");
    job.steps.forEach(function (step) {
      var node = state.stepNodes[step.key];
      if (!node) {
        node = el("div", { class: "step-row", "data-status": step.status }, [
          el("div", { class: "step-row-head" }, [
            el("span", { class: "status-dot" }),
            el("span", { class: "step-title", text: step.title }),
            el("span", { class: "step-platform", text: step.platform }),
            el("span", { class: "step-count" })
          ]),
          el("div", { class: "bar" }, [el("div", { class: "bar-fill" })]),
          el("p", { class: "step-note" })
        ]);
        state.stepNodes[step.key] = node;
        host.appendChild(node);
      }
      node.setAttribute("data-status", step.status);
      var total = Number(step.total) || 0;
      var current = Number(step.current) || 0;
      var percent = total > 0 ? Math.min(100, Math.round((current / total) * 100)) : (step.status === "done" ? 100 : 0);
      node.querySelector(".bar-fill").style.width = percent + "%";
      node.querySelector(".step-count").textContent = total > 0 ? current + "/" + total : statusLabel(step.status);
      node.querySelector(".step-note").textContent = step.error || step.note || "";
    });
  }

  function renderLog(job) {
    var list = $("#log");
    var events = job.events || [];
    if (events.length < state.renderedEvents) {
      list.innerHTML = "";
      state.renderedEvents = 0;
    }
    if (!events.length) {
      if (!list.querySelector(".log-empty")) {
        list.appendChild(el("li", { class: "log-empty", text: "لسه مفيش أحداث…" }));
      }
      return;
    }
    var empty = list.querySelector(".log-empty");
    if (empty) empty.remove();

    var nearBottom = list.scrollHeight - list.scrollTop - list.clientHeight < 40;
    for (var i = state.renderedEvents; i < events.length; i += 1) {
      var event = events[i];
      list.appendChild(el("li", { "data-level": event.level || "info" }, [
        el("span", { class: "log-t", text: fmtClock(event.t) }),
        el("span", { class: "log-tag", text: levelTag(event.level) }),
        el("span", { class: "log-text", text: event.text })
      ]));
    }
    state.renderedEvents = events.length;
    $("#log-count").textContent = events.length + " LINES";
    if (nearBottom) list.scrollTop = list.scrollHeight;
  }

  function setCancelState(mode) {
    var btn = $("#cancel-btn");
    if (!btn) return;
    if (mode === "idle") {
      btn.disabled = false;
      btn.textContent = "إيقاف العملية";
    } else if (mode === "pending") {
      btn.disabled = true;
      btn.textContent = "جاري الإيقاف…";
    } else {
      btn.disabled = true;
      btn.textContent = "العملية انتهت";
    }
  }

  function cancelJob() {
    if (!state.jobId) return;
    setCancelState("pending");
    api("/api/jobs/" + state.jobId + "/cancel", { method: "POST" })
      .catch(function () {
        if (state.streamAbort) {
          try { state.streamAbort.abort(); } catch (_) {}
          state.streaming = false;
          setCancelState("done");
          return;
        }
        setCancelState("idle");
      });
  }

  function showFatal(message) {
    setCancelState("done");
    $("#progress-title").textContent = "حصلت مشكلة";
    $("#progress-sub").textContent = message;
  }

  /* ---------------------------- النتيجة ---------------------------- */

  function loadResults(jobId) {
    var host = $("#results-body");
    if (state.job && state.job.job_id === jobId && state.job.status !== "running") {
      renderResults(state.job);
      return;
    }
    host.innerHTML = "";
    host.appendChild(el("p", { class: "empty-note", text: "جاري تحميل النتيجة…" }));
    api("/api/jobs/" + jobId)
      .then(function (job) {
        state.job = job;
        renderResults(job);
      })
      .catch(function (error) {
        host.innerHTML = "";
        host.appendChild(el("div", { class: "panel result-hero" }, [
          el("div", { class: "result-icon", "data-tone": "err", html: ICONS.warn }),
          el("h1", { text: "النتيجة مش متاحة" }),
          el("p", { text: error.message }),
          el("div", { class: "result-actions" }, [
            el("a", { class: "btn btn-primary", href: "#/start", text: "ابدأ من جديد" })
          ])
        ]));
      });
  }

  function resultTone(job) {
    if (job.status === "done") {
      var partial = job.steps.some(function (s) { return s.status === "partial"; });
      return partial ? "warn" : "ok";
    }
    if (job.status === "canceled") return "warn";
    return "err";
  }

  function renderResults(job) {
    var host = $("#results-body");
    host.innerHTML = "";
    var result = job.result || { courses: [], done_chapters: 0, total_chapters: 0, done_points: 0, duration: job.elapsed };
    var tone = resultTone(job);

    var heading = "تم الحل بالكامل";
    var subtitle = "كل الفصول والاختبارات والمراجعات اتعملت.";
    if (tone === "warn" && job.status === "canceled") {
      heading = "العملية اتوقفت";
      subtitle = "اللي خلص قبل الإيقاف محفوظ على المنصة، وتقدر تكمل من جديد في أي وقت.";
    } else if (tone === "warn") {
      heading = "خلصت بنسبة كبيرة";
      subtitle = "بعض الفصول محتاجة محاولة تانية. جرّب تشغّل نفس المادة مرة كمان.";
    } else if (tone === "err") {
      heading = "مفيش حاجة اتكملت";
      subtitle = job.error || "راجع بيانات الدخول وجرّب تاني.";
    }

    var icon = tone === "ok" ? ICONS.check : ICONS.warn;

    var hero = el("div", { class: "panel result-hero" }, [
      el("div", { class: "result-icon", "data-tone": tone, html: icon }),
      el("h1", { text: heading }),
      el("p", { text: subtitle }),
      el("div", { class: "result-meta" }, [
        job.student ? el("span", {}, [
          document.createTextNode("كود الطالب: "),
          el("span", { dir: "ltr", text: job.student })
        ]) : null,
        el("span", { text: job.label }),
        el("span", { text: fmtClock(result.duration || job.elapsed) })
      ])
    ]);
    host.appendChild(hero);

    if (job.demo) {
      host.appendChild(el("div", { class: "notice notice--demo" }, [
        el("span", { html: ICONS.warn }),
        el("span", { text: "دي نتيجة محاكاة (وضع تجريبي). مفيش أي اتصال بمنصة حقيقية ومفيش أي بيانات اترسلت." })
      ]));
    }

    var chaptersTotal = Number(result.total_chapters) || 0;
    var chaptersDone = Number(result.done_chapters) || 0;
    var coursesDone = (result.courses || []).filter(function (c) { return c.status === "done"; }).length;

    host.appendChild(el("div", { class: "stat-grid" }, [
      el("div", { class: "stat" }, [
        el("div", { class: "stat-value" }, [
          document.createTextNode(String(chaptersDone)),
          el("small", { text: "من " + chaptersTotal })
        ]),
        el("div", { class: "stat-label", text: "فصل اتحل" })
      ]),
      el("div", { class: "stat" }, [
        el("div", { class: "stat-value" }, [
          document.createTextNode(String(coursesDone)),
          el("small", { text: "من " + (result.courses || []).length })
        ]),
        el("div", { class: "stat-label", text: "مادة اكتملت" })
      ]),
      el("div", { class: "stat" }, [
        el("div", { class: "stat-value", text: fmtClock(result.duration || job.elapsed) }),
        el("div", { class: "stat-label", text: "المدة" })
      ])
    ]));

    var list = el("div", { class: "result-courses" });
    (result.courses || []).forEach(function (course) {
      var total = Number(course.total_chapters) || 0;
      var done = Number(course.done_chapters) || 0;
      var percent = total > 0 ? Math.min(100, Math.round((done / total) * 100)) : (course.status === "done" ? 100 : 0);
      var fill = el("div", { class: "bar-fill" });
      fill.style.width = percent + "%";

      list.appendChild(el("div", { class: "course-row", "data-status": course.status }, [
        el("div", { class: "course-row-head" }, [
          el("span", { class: "course-name", text: course.title }),
          el("span", { class: "step-platform", text: course.platform }),
          el("span", { class: "course-status", "data-status": course.status, text: statusLabel(course.status) })
        ]),
        el("div", { class: "bar" }, [fill]),
        el("div", { class: "course-stats" }, [
          el("span", {}, [document.createTextNode("الفصول "), el("strong", { dir: "ltr", text: done + "/" + total })]),
          el("span", {}, [document.createTextNode((course.points_label || "النقاط") + " "), el("strong", { text: String(course.done_points) })]),
          el("span", {}, [document.createTextNode("المدة "), el("strong", { dir: "ltr", text: fmtClock(course.duration) })])
        ]),
        course.error ? el("div", { class: "course-error", text: course.error }) : null
      ]));
    });
    host.appendChild(list);

    if (result.final_screenshot) {
      host.appendChild(el("div", { class: "panel final-shot-card" }, [
        el("div", { class: "final-shot-head" }, [
          el("div", {}, [
            el("span", { class: "badge-active", text: "لقطة النهاية من المنصة" }),
            el("p", { class: "field-hint", dir: "ltr", text: result.final_url || "https://me-tp.qureo.education/course/javascript_ar" })
          ]),
          el("a", {
            class: "btn btn-soft btn-xs",
            href: result.final_screenshot,
            download: "qureo-result.png",
            text: "تحميل الصورة"
          })
        ]),
        el("img", {
          class: "final-shot-img",
          src: result.final_screenshot,
          alt: "النتيجة النهائية من داخل موقع Qureo"
        })
      ]));
    }

    var events = job.events || [];
    if (events.length) {
      var logItems = events.map(function (ev) {
        return el("li", { "data-level": ev.level || "info" }, [
          el("span", { class: "log-t", text: fmtClock(ev.t) }),
          el("span", { class: "log-tag", text: levelTag(ev.level) }),
          el("span", { class: "log-text", text: ev.text })
        ]);
      });
      var copyBtn = el("button", {
        type: "button",
        class: "btn btn-soft btn-xs",
        text: "نسخ السجل",
        onclick: function () {
          var dump = events.map(function (ev) {
            return "[" + fmtClock(ev.t) + "] " + levelTag(ev.level) + " " + ev.text;
          }).join("\n");
          if (navigator.clipboard && navigator.clipboard.writeText) {
            navigator.clipboard.writeText(dump).then(function () {
              copyBtn.textContent = "تم النسخ ✓";
              setTimeout(function () { copyBtn.textContent = "نسخ السجل"; }, 1800);
            }).catch(function () {});
          }
        }
      });
      host.appendChild(el("div", { class: "panel console console--results" }, [
        el("div", { class: "console-head" }, [
          el("span", { class: "live-dot" }),
          el("span", { class: "console-title", text: "LOG SHOW — سجل الاتصال والتنفيذ" }),
          el("span", { class: "console-meta", text: events.length + " LINES" }),
          copyBtn
        ]),
        el("ul", { class: "log" }, logItems)
      ]));
    }

    host.appendChild(el("div", { class: "result-actions" }, [
      el("a", { class: "btn btn-primary", href: "#/start", text: "مادة تانية" }),
      el("a", { class: "btn btn-soft", href: "#/", text: "الصفحة الرئيسية" })
    ]));

    host.appendChild(el("div", { class: "notice notice--info" }, [
      el("span", { html: ICONS.info }),
      el("span", { text: "النتيجة محفوظة في ذاكرة السيرفر لمدة ساعة بس، وبعدها بتتمسح لوحدها. مفيش أي بيانات بتتكتب على القرص." })
    ]));
  }


  /* ---------------------------- شاشة الإقلاع ---------------------------- */

  function bootSequence() {
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    if (sessionStorage.getItem("hallaha_booted") === "1") return;

    var box = document.createElement("div");
    box.className = "boot";
    box.setAttribute("aria-hidden", "true");
    box.innerHTML = '<div class="boot-box"><div class="boot-head"><span>HALLAHA // SECURE SHELL</span><span>NODE 07</span></div><pre class="boot-log" id="boot-log"></pre><p class="boot-grant" id="boot-grant">ACCESS GRANTED</p><div class="boot-bar"><i id="boot-fill"></i></div></div>';
    document.body.appendChild(box);

    var log = box.querySelector("#boot-log");
    var fill = box.querySelector("#boot-fill");
    var grant = box.querySelector("#boot-grant");
    var lines = [
      ["$ ./hallaha --start", ""],
      ["[ok] secure tunnel established", "ok"],
      ["[ok] identity masked", "ok"],
      ["[..] loading solver core", ""],
      ["[ok] qureo engine armed", "ok"],
      ["[ok] spx engine armed", "ok"],
      ["[!!] logging disabled", "dim"]
    ];
    var finished = false;
    var timers = [];

    function finish() {
      if (finished) return;
      finished = true;
      timers.forEach(clearTimeout);
      sessionStorage.setItem("hallaha_booted", "1");
      hitGlitch();
      box.classList.add("is-out");
      setTimeout(function () {
        if (box.parentNode) box.parentNode.removeChild(box);
      }, 460);
    }

    function typeLine(i) {
      if (finished) return;
      if (i >= lines.length) {
        grant.classList.add("is-on");
        timers.push(setTimeout(finish, 520));
        return;
      }
      var text = lines[i][0];
      var node = document.createElement("span");
      if (lines[i][1]) node.className = lines[i][1];
      log.appendChild(node);
      var k = 0;
      (function step() {
        if (finished) return;
        k += 1;
        node.textContent = text.slice(0, k);
        fill.style.width = Math.round(((i + k / text.length) / lines.length) * 100) + "%";
        if (k < text.length) timers.push(setTimeout(step, 9));
        else {
          log.appendChild(document.createTextNode("\n"));
          timers.push(setTimeout(function () { typeLine(i + 1); }, 70));
        }
      })();
    }

    box.addEventListener("click", finish);
    document.addEventListener("keydown", finish, { once: true });
    typeLine(0);
  }

  /* ---------------------------- مطر خفيف خلف الهيرو ---------------------------- */

  function initRain() {
    var canvas = document.getElementById("rain");
    if (!canvas || !canvas.getContext) return;
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

    var ctx = canvas.getContext("2d");
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var glyphs = "01<>/[]{}=+*#$%&".split("");
    var size = 12;
    var w = 0, h = 0, drops = [], last = 0;

    function resize() {
      var rect = canvas.getBoundingClientRect();
      w = rect.width;
      h = rect.height;
      if (!w || !h) return;
      canvas.width = Math.floor(w * dpr);
      canvas.height = Math.floor(h * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      var cols = Math.max(1, Math.floor(w / size));
      drops = [];
      for (var i = 0; i < cols; i += 1) drops.push(Math.random() * -h);
    }

    resize();
    window.addEventListener("resize", resize);

    function frame(now) {
      if (now - last > 80) {
        last = now;
        ctx.globalCompositeOperation = "destination-out";
        ctx.fillStyle = "rgba(0, 0, 0, 0.055)";
        ctx.fillRect(0, 0, w, h);
        ctx.globalCompositeOperation = "source-over";
        ctx.font = size + "px ui-monospace, monospace";
        var rgb = (getComputedStyle(document.documentElement).getPropertyValue("--accent-rgb") || "225, 29, 72").trim();
        for (var i = 0; i < drops.length; i += 1) {
          var ch = glyphs[(Math.random() * glyphs.length) | 0];
          ctx.fillStyle = Math.random() < 0.06
            ? "rgba(251, 191, 36, 0.72)"
            : "rgba(" + rgb + ", 0.58)";
          ctx.fillText(ch, i * size, drops[i]);
          drops[i] += size * 0.85;
          if (drops[i] > h && Math.random() > 0.95) drops[i] = 0;
        }
      }
      requestAnimationFrame(frame);
    }

    requestAnimationFrame(frame);
  }

  /* ---------------------------- طرفية الهيرو الحيّة ---------------------------- */

  function hitGlitch() {
    var node = document.querySelector(".glitch");
    if (!node) return;
    node.classList.remove("is-hit");
    void node.offsetWidth;
    node.classList.add("is-hit");
    setTimeout(function () { node.classList.remove("is-hit"); }, 760);
  }

  function initHeroTerminal() {
    var host = document.getElementById("hero-term");
    if (!host) return;

    var script = [
      ["INIT", "", "فتح جلسة جديدة"],
      ["OK", "is-ok", "تم الدخول على حساب Qureo"],
      ["SOLVE", "", "جافا اسكريبت — الفصل 7/7"],
      ["SOLVE", "", "بايثون — الفصل 5/8"],
      ["WARN", "is-warn", "إعادة محاولة — الفصل 6"],
      ["OK", "is-ok", "الاختبار اتجاوز"],
      ["SOLVE", "", "ثقافة مالية — عنصر 12/24"]
    ];
    var index = 0;
    var seconds = 0;

    function clock(sec) {
      var m = Math.floor(sec / 60);
      var s = sec % 60;
      return (m < 10 ? "0" : "") + m + ":" + (s < 10 ? "0" : "") + s;
    }

    function addLine() {
      var item = script[index % script.length];
      index += 1;
      seconds += 1 + Math.floor(Math.random() * 3);

      var line = el("p", { class: "term-line" }, [
        el("span", { class: "term-t", text: clock(seconds) }),
        el("span", { class: "term-tag " + item[1], text: item[0] }),
        el("span", { class: "term-text" })
      ]);
      host.appendChild(line);

      var target = line.querySelector(".term-text");
      var caret = el("span", { class: "term-caret" });
      target.appendChild(caret);
      var text = item[2];
      var k = 0;

      (function type() {
        if (k < text.length) {
          caret.before(document.createTextNode(text.charAt(k)));
          k += 1;
          setTimeout(type, 20);
        } else {
          setTimeout(function () {
            if (caret.parentNode) caret.parentNode.removeChild(caret);
          }, 260);
        }
      })();

      while (host.children.length > 5) host.removeChild(host.firstChild);
    }

    addLine();
    setInterval(addLine, 1600);
  }

  /* ---------------------------- المتجر والدفع ---------------------------- */

  function itemIdForCourseKey(courseKey) {
    if (!state.store || !state.store.items) return null;
    for (var i = 0; i < state.store.items.length; i += 1) {
      if (state.store.items[i].course_keys.indexOf(courseKey) >= 0) return state.store.items[i].id;
    }
    return null;
  }

  function isWeeklyActive() {
    var acc = state.store && state.store.account;
    if (!acc) return false;
    var until = Number(acc.weekly_pass_until || 0);
    var rem = Number(acc.weekly_remaining || 0);
    return until > Math.floor(Date.now() / 1000) && rem > 0;
  }

  function isItemUnlocked(itemId) {
    if (isWeeklyActive()) return true;
    var acc = state.store && state.store.account;
    return !!(acc && acc.unlocks && Number(acc.unlocks[itemId]) > 0);
  }

  function isCourseKeyUnlocked(courseKey) {
    if (isWeeklyActive()) return true;
    var iid = itemIdForCourseKey(courseKey);
    return iid ? isItemUnlocked(iid) : false;
  }

  function updateVipCountdown() {
    var bar = $("#vip-countdown-bar");
    var clockEl = $("#vip-countdown-clock");
    var remEl = $("#vip-remaining");
    if (!bar || !clockEl) return;
    if (!isWeeklyActive()) {
      bar.hidden = true;
      return;
    }
    var acc = state.store.account;
    var diff = Math.max(0, Number(acc.weekly_pass_until) - Math.floor(Date.now() / 1000));
    var days = Math.floor(diff / 86400);
    var hours = Math.floor((diff % 86400) / 3600);
    var mins = Math.floor((diff % 3600) / 60);
    var secs = diff % 60;
    var pad = function (n) { return (n < 10 ? "0" : "") + n; };
    clockEl.textContent = days + " يوم : " + pad(hours) + " س : " + pad(mins) + " د : " + pad(secs) + " ث";
    if (remEl) remEl.textContent = Number(acc.weekly_remaining || 0).toLocaleString("en-US");
    bar.hidden = false;
  }

  function loadStore() {
    var saved = "";
    try { saved = localStorage.getItem("hallaha_account") || ""; } catch (e) {}
    var qs = saved ? "?account_code=" + encodeURIComponent(saved) : "";
    return api("/api/store" + qs)
      .then(function (cfg) {
        state.store = cfg;
        state.accountCode = cfg.account.code;
        try { localStorage.setItem("hallaha_account", cfg.account.code); } catch (e) {}
        var hGem = $("#header-diamonds");
        if (hGem) hGem.textContent = String(cfg.account.diamonds);
        if (document.body.getAttribute("data-view") === "store") renderStore();
      })
      .catch(function () {});
  }

  function openPayModal(title, amount, items) {
    var modal = $("#pay-modal");
    if (!modal) return;
    state.payDraft = { title: title, amount: amount, items: items || [], dataUrl: "", fileName: "" };
    $("#pay-pkg-title").textContent = title;
    $("#pay-amount").textContent = amount + " ج";
    $("#pay-acc-code").textContent = state.accountCode || "M.Adel------";
    $("#pay-phone").value = "";
    $("#pay-file").value = "";
    var prev = $("#pay-preview");
    prev.hidden = true;
    prev.removeAttribute("src");
    var msg = $("#pay-msg");
    msg.hidden = true;
    msg.textContent = "";
    $("#pay-submit-btn").disabled = false;
    $("#pay-submit-btn").textContent = "إرسال إثبات الدفع";
    modal.hidden = false;
  }

  function updateCustomSummary() {
    if (!state.store) return;
    var subtotal = 0;
    state.customPicked.forEach(function (iid) {
      var found = state.store.items.filter(function (x) { return x.id === iid; })[0];
      if (found) subtotal += found.price;
    });
    var discount = state.customPicked.length >= 2 ? Math.round(subtotal * 0.1) : 0;
    var total = subtotal - discount;
    $("#custom-subtotal").textContent = subtotal + " ج";
    $("#custom-discount").textContent = discount + " ج";
    $("#custom-total").textContent = total + " ج";
    $("#custom-pay-btn").disabled = state.customPicked.length === 0;
  }

  function storeItemIcon(itemId) {
    if (itemId === "js") return ICONS.js;
    if (itemId === "py") return ICONS.py;
    if (itemId === "fin") return ICONS.fin;
    if (itemId === "tofas") return ICONS.tofas;
    if (itemId === "real_fix") return ICONS.fix;
    if (itemId === "weekly_vip") return ICONS.vip;
    return ICONS.bundle;
  }

  function renderStore() {
    if (!state.store) return;
    var acc = state.store.account;
    $("#store-account-code").textContent = acc.code;
    $("#store-diamonds").textContent = String(acc.diamonds);
    var weeklyOn = isWeeklyActive();
    var activeCount = weeklyOn
      ? state.store.items.length
      : Object.keys(acc.unlocks || {}).filter(function (k) { return acc.unlocks[k] > 0; }).length;
    $("#store-active-count").textContent = String(activeCount);
    updateVipCountdown();

    var itemsHost = $("#store-items-grid");
    itemsHost.innerHTML = "";
    state.store.items.forEach(function (item) {
      var unlocked = isItemUnlocked(item.id);
      var footBtn = unlocked
        ? el("a", { class: "btn btn-primary btn-sm store-btn", href: "#/start" }, [
            document.createTextNode("حل مرة واحدة"),
            el("span", { class: "badge-active", text: "مفعّل" })
          ])
        : el("button", {
            class: "btn btn-primary btn-sm store-btn",
            type: "button",
            text: "دفع",
            onclick: function () { openPayModal(item.title, item.price, [item.id]); }
          });

      itemsHost.appendChild(el("div", { class: "store-card store-card--" + item.id + (unlocked ? " is-unlocked" : "") }, [
        el("div", { class: "store-card-top" }, [
          el("div", { class: "store-card-id" }, [
            el("span", { class: "store-ico store-ico--" + item.id, html: storeItemIcon(item.id) }),
            el("h3", { text: item.title })
          ]),
          unlocked
            ? el("span", { class: "badge-active", text: "مفعّل" })
            : el("span", { class: "price-tag", text: item.price + " ج" })
        ]),
        el("p", { text: item.desc }),
        el("div", { class: "store-card-foot" }, [
          el("span", { class: "field-hint", text: unlocked ? "جاهز للحل الكامل (1x)" : "حل حقيقي كامل" }),
          footBtn
        ])
      ]));
    });

    var bundlesHost = $("#store-bundles-grid");
    bundlesHost.innerHTML = "";
    state.store.bundles.forEach(function (b) {
      var isVip = !!b.is_weekly;
      var miniIcons = el("div", { class: "bundle-mini-icons" },
        b.items.map(function (iid) {
          return el("span", { class: "store-ico store-ico--sm store-ico--" + (iid === "weekly_vip" ? "vip" : iid), html: storeItemIcon(iid) });
        }));

      var footRight = (isVip && weeklyOn)
        ? el("a", { class: "btn btn-primary btn-sm store-btn", href: "#/start" }, [
            document.createTextNode("ابدأ الحل الآن"),
            el("span", { class: "badge-active", text: "مفعّل" })
          ])
        : el("button", {
            class: "btn btn-primary btn-sm store-btn",
            type: "button",
            text: isVip ? "اشترك الآن — 1000 ج" : "دفع الباقة",
            onclick: function () { openPayModal("باقة: " + b.title, b.price, b.items); }
          });

      bundlesHost.appendChild(el("div", { class: "store-card store-card--bundle" + (isVip ? " store-card--vip" : "") + (isVip && weeklyOn ? " is-unlocked" : "") }, [
        el("div", { class: "store-card-top" }, [
          el("div", { class: "store-card-id" }, [
            miniIcons,
            el("h3", { text: b.title })
          ]),
          isVip && weeklyOn
            ? el("span", { class: "badge-active", text: "مفعّل · 7 أيام" })
            : el("span", { class: "chip", text: b.badge })
        ]),
        isVip
          ? el("p", { text: "حل مفتوح لأي امتحان على كل المنصات (أكثر من 10,000 مرة) مع عدّاد تنازلي حي لمدة 7 أيام فور التفعيل." })
          : null,
        el("div", { class: "bundle-price-row" }, [
          el("span", { class: "price-old", text: b.original_price + " ج" }),
          el("span", { class: "price-tag", text: b.price + " ج" })
        ]),
        el("div", { class: "store-card-foot" }, [
          el("span", { class: "field-hint", text: isVip ? "عدّاد تنازلي 7 أيام · +10,000 حل" : "توفير " + (b.original_price - b.price) + " ج" }),
          footRight
        ])
      ]));
    });

    var checksHost = $("#custom-checks");
    checksHost.innerHTML = "";
    state.store.items.forEach(function (item) {
      var picked = state.customPicked.indexOf(item.id) >= 0;
      var cb = el("input", {
        type: "checkbox",
        checked: picked,
        onchange: function () {
          var idx = state.customPicked.indexOf(item.id);
          if (cb.checked && idx === -1) state.customPicked.push(item.id);
          else if (!cb.checked && idx >= 0) state.customPicked.splice(idx, 1);
          lbl.classList.toggle("is-picked", cb.checked);
          updateCustomSummary();
        }
      });
      var lbl = el("label", { class: "custom-check" + (picked ? " is-picked" : "") }, [
        el("span", { class: "custom-check-left" }, [
          cb,
          el("span", { class: "store-ico store-ico--sm store-ico--" + item.id, html: storeItemIcon(item.id) }),
          document.createTextNode(item.title)
        ]),
        el("span", { class: "price-tag", text: item.price + " ج" })
      ]);
      checksHost.appendChild(lbl);
    });
    updateCustomSummary();
  }

  function initStore() {
    var copyAcc = $("#copy-account-code");
    if (copyAcc) {
      copyAcc.addEventListener("click", function () {
        if (!state.accountCode) return;
        navigator.clipboard && navigator.clipboard.writeText(state.accountCode);
        copyAcc.textContent = "تم النسخ ✓";
        setTimeout(function () { copyAcc.textContent = "نسخ"; }, 1400);
      });
    }

    var copyCash = $("#copy-cash-num");
    if (copyCash) {
      copyCash.addEventListener("click", function () {
        navigator.clipboard && navigator.clipboard.writeText("01026672074");
        copyCash.textContent = "تم النسخ ✓";
        setTimeout(function () { copyCash.textContent = "نسخ الرقم"; }, 1400);
      });
    }

    var customPay = $("#custom-pay-btn");
    if (customPay) {
      customPay.addEventListener("click", function () {
        if (!state.store || !state.customPicked.length) return;
        var titles = [];
        var subtotal = 0;
        state.customPicked.forEach(function (iid) {
          var f = state.store.items.filter(function (x) { return x.id === iid; })[0];
          if (f) { titles.push(f.short); subtotal += f.price; }
        });
        var discount = state.customPicked.length >= 2 ? Math.round(subtotal * 0.1) : 0;
        openPayModal("باقة مخصصة: " + titles.join(" + "), subtotal - discount, state.customPicked.slice());
      });
    }

    var redeemForm = $("#redeem-form");
    if (redeemForm) {
      redeemForm.addEventListener("submit", function (event) {
        event.preventDefault();
        var msg = $("#redeem-msg");
        var code = ($("#redeem-input").value || "").trim();
        if (!code) {
          msg.className = "redeem-msg is-err";
          msg.textContent = "اكتب كود التفعيل الأول.";
          msg.hidden = false;
          return;
        }
        $("#redeem-btn").disabled = true;
        api("/api/store/redeem", {
          method: "POST",
          body: JSON.stringify({ account_code: state.accountCode, code: code })
        })
          .then(function (res) {
            state.store.account = res.account;
            $("#redeem-input").value = "";
            msg.className = "redeem-msg is-ok";
            msg.textContent = "تم التفعيل بنجاح ✓ (" + res.unlocked_titles.join(" + ") + ") — جاهز للحل مرة واحدة!";
            msg.hidden = false;
            renderStore();
          })
          .catch(function (err) {
            msg.className = "redeem-msg is-err";
            msg.textContent = err.message;
            msg.hidden = false;
          })
          .finally(function () {
            $("#redeem-btn").disabled = false;
          });
      });
    }

    var payModal = $("#pay-modal");
    var closePay = $("#close-pay");
    if (closePay) closePay.addEventListener("click", function () { payModal.hidden = true; });
    if (payModal) {
      payModal.addEventListener("click", function (e) {
        if (e.target === payModal) payModal.hidden = true;
      });
    }

    var payFile = $("#pay-file");
    if (payFile) {
      payFile.addEventListener("change", function () {
        var file = payFile.files && payFile.files[0];
        if (!file || !state.payDraft) return;
        state.payDraft.fileName = file.name;
        var reader = new FileReader();
        reader.onload = function () {
          state.payDraft.dataUrl = String(reader.result || "");
          var prev = $("#pay-preview");
          prev.src = state.payDraft.dataUrl;
          prev.hidden = false;
        };
        reader.readAsDataURL(file);
      });
    }

    var payForm = $("#pay-form");
    if (payForm) {
      payForm.addEventListener("submit", function (event) {
        event.preventDefault();
        if (!state.payDraft) return;
        var msg = $("#pay-msg");
        var phone = ($("#pay-phone").value || "").trim();
        if (phone.length < 10) {
          msg.className = "redeem-msg is-err";
          msg.textContent = "اكتب الرقم المحوّل منه صح (11 رقم).";
          msg.hidden = false;
          return;
        }
        if (!state.payDraft.dataUrl) {
          msg.className = "redeem-msg is-err";
          msg.textContent = "ارفع صورة إيصال التحويل (سكرين شوت).";
          msg.hidden = false;
          return;
        }
        var btn = $("#pay-submit-btn");
        btn.disabled = true;
        btn.textContent = "جاري الإرسال…";
        api("/api/store/pay", {
          method: "POST",
          body: JSON.stringify({
            account_code: state.accountCode,
            sender_phone: phone,
            package_title: state.payDraft.title,
            amount: state.payDraft.amount,
            items: state.payDraft.items,
            note: "",
            screenshot_name: state.payDraft.fileName,
            screenshot_data: state.payDraft.dataUrl
          })
        })
          .then(function (res) {
            msg.className = "redeem-msg is-ok";
            msg.textContent = res.message + " (رقم الطلب: " + res.order_id + ")";
            msg.hidden = false;
            btn.textContent = "تم الإرسال ✓";
            var checks = 0;
            var autoPoll = setInterval(function () {
              checks += 1;
              loadStore();
              if (checks >= 25) clearInterval(autoPoll);
            }, 7000);
          })
          .catch(function (err) {
            msg.className = "redeem-msg is-err";
            msg.textContent = err.message;
            msg.hidden = false;
            btn.disabled = false;
            btn.textContent = "إرسال إثبات الدفع";
          });
      });
    }
    window.addEventListener("focus", function () {
      if (state.accountCode) loadStore();
    });
    setInterval(function () {
      updateVipCountdown();
    }, 1000);
    setInterval(function () {
      if (document.body.getAttribute("data-view") === "store" && state.accountCode) {
        loadStore();
      }
    }, 5000);
  }

  /* ---------------------------- الإعدادات والثيمات ---------------------------- */

  function applyAppearance(mode, theme) {
    var safeMode = mode === "light" ? "light" : "dark";
    var validThemes = ["red", "violet", "emerald", "cyan", "amber"];
    var safeTheme = validThemes.indexOf(theme) >= 0 ? theme : "red";

    document.documentElement.setAttribute("data-mode", safeMode);
    document.documentElement.setAttribute("data-theme", safeTheme);

    try {
      localStorage.setItem("hallaha_mode", safeMode);
      localStorage.setItem("hallaha_theme", safeTheme);
    } catch (e) {}

    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", safeMode === "light" ? "#f5f4f6" : "#08070a");

    $$("[data-set-mode]").forEach(function (btn) {
      btn.classList.toggle("is-active", btn.getAttribute("data-set-mode") === safeMode);
    });
    $$("[data-set-theme]").forEach(function (btn) {
      btn.classList.toggle("is-active", btn.getAttribute("data-set-theme") === safeTheme);
    });
  }

  function initSettings() {
    var savedMode = "dark";
    var savedTheme = "red";
    try {
      savedMode = localStorage.getItem("hallaha_mode") || "dark";
      savedTheme = localStorage.getItem("hallaha_theme") || "red";
    } catch (e) {}
    applyAppearance(savedMode, savedTheme);

    var modal = $("#settings-modal");
    if (!modal) return;

    function openModal() { modal.hidden = false; }
    function closeModal() { modal.hidden = true; }

    $$("[data-open-settings]").forEach(function (btn) {
      btn.addEventListener("click", openModal);
    });

    var closeBtn = $("#close-settings");
    if (closeBtn) closeBtn.addEventListener("click", closeModal);

    modal.addEventListener("click", function (event) {
      if (event.target === modal) closeModal();
    });

    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && !modal.hidden) closeModal();
    });

    $$("[data-set-mode]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var curTheme = document.documentElement.getAttribute("data-theme") || "red";
        applyAppearance(btn.getAttribute("data-set-mode"), curTheme);
      });
    });

    $$("[data-set-theme]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var curMode = document.documentElement.getAttribute("data-mode") || "dark";
        applyAppearance(curMode, btn.getAttribute("data-set-theme"));
      });
    });
  }

  /* ---------------------------- التهيئة ---------------------------- */

  function initNav() {
    $$("[data-goto]").forEach(function (link) {
      link.addEventListener("click", function (event) {
        event.preventDefault();
        var target = link.getAttribute("data-goto");
        var scroll = function () {
          var node = document.getElementById(target);
          if (node) node.scrollIntoView({ behavior: "smooth", block: "start" });
        };
        if (location.hash && location.hash !== "#/") {
          location.hash = "#/";
          setTimeout(scroll, 60);
        } else {
          scroll();
        }
      });
    });
  }

  function init() {
    views.home = $("#view-home");
    views.start = $("#view-start");
    views.progress = $("#view-progress");
    views.results = $("#view-results");
    views.store = $("#view-store");

    initSettings();
    initStore();
    loadStore();
    bootSequence();
    initRain();
    initHeroTerminal();
    initNav();
    $("#start-form").addEventListener("submit", submitStart);
    $("#cancel-btn").addEventListener("click", cancelJob);

    $("#demo-toggle").addEventListener("change", function (event) {
      applyDemoMode(event.target.checked);
      setFormError("");
    });

    $("#toggle-pass").addEventListener("click", function () {
      var input = $("#password");
      var button = $("#toggle-pass");
      var show = input.type === "password";
      input.type = show ? "text" : "password";
      button.setAttribute("aria-pressed", String(show));
      button.setAttribute("aria-label", show ? "إخفاء كلمة المرور" : "إظهار كلمة المرور");
      button.querySelector(".icon-eye").hidden = show;
      button.querySelector(".icon-eye-off").hidden = !show;
    });

    window.addEventListener("hashchange", route);

    api("/api/catalog")
      .then(function (catalog) {
        state.catalog = catalog;
        route();
      })
      .catch(function () {
        route();
        var grid = $("#grade-grid");
        if (grid) {
          grid.innerHTML = "";
          grid.appendChild(el("p", { class: "empty-note", text: "مش قادرين نجيب قائمة المواد. حدّث الصفحة وجرّب تاني." }));
        }
      });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
