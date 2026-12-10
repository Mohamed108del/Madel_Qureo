import 'dart:convert';
import 'dart:math';
import 'package:shared_preferences/shared_preferences.dart';
import '../../core/network/cookie_session.dart';

class SolverCanceled implements Exception {}

class SolverError implements Exception {
  final String message;
  const SolverError(this.message);
  @override
  String toString() => message;
}

class ChapterInfo {
  final dynamic id;
  final int seq;
  final String title;
  final int questionCount;
  final String testType;
  final bool isCompleted;

  const ChapterInfo({
    required this.id,
    required this.seq,
    required this.title,
    required this.questionCount,
    required this.testType,
    required this.isCompleted,
  });
}

class CourseSolveStats {
  final int doneChapters;
  final int totalChapters;
  final int donePoints;
  final int totalPoints;
  final String pointsLabel;

  const CourseSolveStats({
    required this.doneChapters,
    required this.totalChapters,
    required this.donePoints,
    required this.totalPoints,
    required this.pointsLabel,
  });
}

typedef StopCheck = bool Function();
typedef LogFn = void Function(String level, String text);
typedef ProgressFn = void Function(int current, int total, String note);

// ======================= محرك Qureo الأصلي =======================

class QureoSolver {
  static const String base = 'https://me-tp.qureo.education/api/study';
  static const String loginUrl = 'https://me-portal.qureo.education/oauth2/password-login';
  static const String userinfoUrl = 'https://me-portal.qureo.education/oauth2/userinfo';
  static const String tpHome = 'https://me-tp.qureo.education/';

  final StopCheck isCanceled;
  final LogFn log;
  final CookieSession session;
  Map<String, dynamic> userinfo = {};
  List<Map<String, dynamic>> courses = [];

  QureoSolver({required this.isCanceled, required this.log})
      : session = CookieSession(initialHeaders: {
          'user-agent': 'Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Mobile Safari/537.36',
          'content-type': 'application/json',
          'origin': 'https://me-portal.qureo.education',
          'referer': 'https://me-portal.qureo.education/login',
          'accept-language': 'ar-EG,ar;q=0.9,en;q=0.8',
        });

  void _check() {
    if (isCanceled()) throw SolverCanceled();
  }

  Future<Map<String, dynamic>> login(String studentId, String password) async {
    _check();
    final r = await session.post(
      loginUrl,
      rawBody: jsonEncode({'student_id': studentId, 'password': password}),
      followRedirects: false,
    );
    if (r.statusCode != 200 && r.statusCode != 302) {
      throw const SolverError('كود الطالب أو كلمة المرور غير صحيحة (منصة Qureo).');
    }
    final u = await session.get(userinfoUrl);
    final data = CookieSession.safeJson(u);
    userinfo = data is Map<String, dynamic> ? data : {};
    if (userinfo['id'] == null) {
      throw const SolverError('بيانات الطالب غير صحيحة أو الحساب غير مفعّل.');
    }
    final raw = (userinfo['available_courses'] as List? ?? [])
        .whereType<Map>()
        .map((e) => Map<String, dynamic>.from(e))
        .toList();
    final real = raw.where((c) {
      final cc = (c['course_code'] ?? '').toString().toLowerCase();
      final cid = (c['content_id'] ?? '').toString().toLowerCase();
      return !cc.contains('trial') && !cid.contains('trial');
    }).toList();
    courses = real.isNotEmpty ? real : raw;
    return userinfo;
  }

  Map<String, dynamic>? findCourse(String keyword) {
    final kw = keyword.toLowerCase();
    for (final c in courses) {
      final txt = '${c['course_code'] ?? ''} ${c['content_id'] ?? ''}'.toLowerCase();
      if (kw == 'javascript' && (txt.contains('javascript') || (txt.contains('java') && !txt.contains('python')))) {
        return c;
      }
      if (kw == 'python' && txt.contains('python')) return c;
    }
    return courses.length == 1 ? courses.first : null;
  }

  Future<void> _selectCourse(String contentId) async {
    session.headers['origin'] = 'https://me-tp.qureo.education';
    session.headers['referer'] = tpHome;
    session.setCookie('student_selected_content_id', contentId);
    await session.get('$tpHome?content_id=$contentId', followRedirects: false);
    await session.get('$base/students/me');
  }

  Future<dynamic> _getSectionId(String contentId) async {
    final d = CookieSession.safeJson(await session.get('$base/courses/$contentId'));
    if (d is Map) {
      final basic = d['basic_section'];
      if (basic is Map && basic['id'] != null) return basic['id'];
      final sections = d['sections'];
      if (sections is List && sections.isNotEmpty && sections.first is Map) {
        return sections.first['id'];
      }
    }
    return contentId == 'javascript_ar' ? 5 : null;
  }

  Future<List<ChapterInfo>> fetchChapters(Map<String, dynamic> course) async {
    final contentId = course['content_id'].toString();
    await _selectCourse(contentId);
    final sectionId = await _getSectionId(contentId);
    if (sectionId == null) return [];
    final sec = CookieSession.safeJson(await session.get('$base/sections/$sectionId'));
    final raw = (sec is Map ? sec['chapters'] : null) as List? ?? [];
    final list = raw.whereType<Map>().map((c) {
      final seq = (c['seq'] as num?)?.toInt() ?? 0;
      final name = (c['name'] ?? c['title'] ?? 'الفصل $seq').toString();
      return ChapterInfo(
        id: c['id'],
        seq: seq,
        title: name,
        questionCount: (c['question_count'] as num?)?.toInt() ?? 0,
        testType: (c['test_type'] ?? 'review').toString(),
        isCompleted: c['is_cleared'] == true || c['completed'] == true || c['is_completed'] == true,
      );
    }).toList();
    list.sort((a, b) => a.seq.compareTo(b.seq));
    return list;
  }

  Future<Map<String, dynamic>> _getTestResult(dynamic cid, bool isReview) async {
    final path = isReview ? 'review/result' : 'test/result';
    final d = CookieSession.safeJson(await session.get('$base/students/chapters/$cid/$path'));
    if (d is Map && d['result'] is Map) return Map<String, dynamic>.from(d['result']);
    if (d is Map) return Map<String, dynamic>.from(d);
    return {};
  }

  Future<String> _formatCode(String contentId, String codeStr, String lang) async {
    if (contentId.isEmpty || codeStr.isEmpty) return codeStr;
    try {
      final r = await session.post('$base/students/courses/$contentId/format', jsonBody: {'code': codeStr, 'lang': lang});
      if (r.statusCode == 200) {
        final d = CookieSession.safeJson(r);
        if (d is Map && d['code'] is String) return d['code'] as String;
      }
    } catch (_) {}
    return codeStr;
  }

  List<Map<String, String>> _extractPartial(Map<String, dynamic> code, Map<String, dynamic> body) {
    final ph = (code['placeholders'] ?? code['blocks'] ?? body['placeholders'] ?? []) as List? ?? [];
    final template = (code['code'] ?? '').toString();
    final model = (code['model_answer'] ?? body['model_answer'] ?? '').toString();

    if (ph.isNotEmpty) {
      final direct = <Map<String, String>>[];
      var allOk = true;
      for (var i = 0; i < ph.length; i++) {
        final p = ph[i];
        if (p is! Map) {
          allOk = false;
          break;
        }
        final name = (p['name'] ?? p['id'] ?? 'fitbBlock${i + 1}').toString();
        String? ans;
        for (final k in ['model_answer', 'answer', 'correct_answer', 'solution', 'expected', 'value', 'code']) {
          final v = p[k];
          if (v != null && v.toString().isNotEmpty) {
            ans = v.toString();
            break;
          }
        }
        if (ans == null) {
          allOk = false;
          break;
        }
        direct.add({'name': name, 'code': ans});
      }
      if (direct.isNotEmpty && allOk) return direct;
    }

    if (template.isNotEmpty && model.isNotEmpty) {
      // Match common blank markers or empty gap against model_answer
      final re = RegExp(r'\{\{\{?\s*(fitbBlock\d+)\s*\}?\}\}|\[\[\s*(fitbBlock\d+)\s*\]\]|/\*\s*(fitbBlock\d+)\s*\*/');
      final matches = re.allMatches(template).toList();
      if (matches.isNotEmpty) {
        final buf = StringBuffer('^');
        final names = <String>[];
        var last = 0;
        for (final m in matches) {
          final n = m.group(1) ?? m.group(2) ?? m.group(3) ?? 'fitbBlock${names.length + 1}';
          names.add(n);
          buf.write(RegExp.escape(template.substring(last, m.start)));
          buf.write('(.*?)');
          last = m.end;
        }
        buf.write(RegExp.escape(template.substring(last)));
        buf.write(r'$');
        final matched = RegExp(buf.toString(), dotAll: true).firstMatch(model.trim());
        if (matched != null) {
          return List.generate(names.length, (i) => {'name': names[i], 'code': matched.group(i + 1) ?? ''});
        }
      }

      // Common prefix/suffix extraction for single blank gap (e.g. if (\n){...})
      var pre = 0;
      while (pre < template.length && pre < model.length && template[pre] == model[pre]) {
        pre++;
      }
      var suf = 0;
      while (suf < (template.length - pre) &&
          suf < (model.length - pre) &&
          template[template.length - 1 - suf] == model[model.length - 1 - suf]) {
        suf++;
      }
      final mid = model.substring(pre, model.length - suf).trim();
      if (mid.isNotEmpty) {
        final name = ph.isNotEmpty && ph.first is Map
            ? (ph.first['name'] ?? 'fitbBlock1').toString()
            : 'fitbBlock1';
        return [{'name': name, 'code': mid}];
      }
    }
    return [];
  }

  Future<void> _solveTryTalk(Map<String, dynamic> talk, String defaultLang, String contentId) async {
    final talkType = (talk['type'] ?? 'try').toString();
    final body = (talk['body'] is Map) ? Map<String, dynamic>.from(talk['body']) : <String, dynamic>{};
    final codes = (body['codes'] as List? ?? []).whereType<Map>().map((e) => Map<String, dynamic>.from(e)).toList();
    if (codes.isEmpty) return;
    final code = codes.firstWhere(
      (c) => (c['placeholders'] as List? ?? []).isNotEmpty,
      orElse: () => codes.firstWhere((c) => c['editable'] == true, orElse: () => codes.first),
    );
    final editorType = (body['editor_type'] ?? 'code').toString().toLowerCase();
    final lang = (code['lang'] ?? defaultLang).toString();
    final url = '$base/students/lecture-talks/${talk['id']}';

    if (editorType == 'demo') {
      await session.put(url, jsonBody: {'value': {'${talkType}_demo': {'lang': lang, 'answer': code['code'] ?? ''}}});
      return;
    }

    final isPartial = ['part', 'line', 'partial', 'fitb', 'fill_in_the_blank'].contains(editorType) ||
        talkType.endsWith('_partial') ||
        (code['placeholders'] as List? ?? []).isNotEmpty;

    if (isPartial) {
      final partial = _extractPartial(code, body);
      if (partial.isNotEmpty) {
        final full = (code['model_answer'] ?? '').toString();
        if (full.isNotEmpty) await _formatCode(contentId, full, lang);
        final key = talkType.endsWith('_partial') ? talkType : '${talkType}_partial';
        var r = await session.put(url, jsonBody: {'value': {key: {'lang': lang, 'answers': partial}}});
        if (r.statusCode != 200 && key != 'try_partial') {
          r = await session.put(url, jsonBody: {'value': {'try_partial': {'lang': lang, 'answers': partial}}});
        }
        return;
      }
    }

    final ans = (code['model_answer'] ?? '').toString();
    if (ans.isNotEmpty) {
      final formatted = await _formatCode(contentId, ans, lang);
      await session.put(url, jsonBody: {'value': {talkType: {'lang': lang, 'answer': formatted}}});
    }
  }

  Future<void> _solveLectures(List lectures, String defaultLang, dynamic cid, String contentId) async {
    for (final lec in lectures) {
      _check();
      if (lec is! Map) continue;
      final lid = lec['id'];
      session.headers['origin'] = 'https://me-tp.qureo.education';
      session.headers['referer'] = 'https://me-tp.qureo.education/chapter/$cid/lecture/$lid';
      await session.put('$base/students/lectures/$lid');
      final lecData = CookieSession.safeJson(await session.get('$base/lectures/$lid'));
      final talks = (lecData is Map ? lecData['talks'] : null) as List? ?? [];
      for (final t in talks) {
        _check();
        if (t is! Map) continue;
        final talk = Map<String, dynamic>.from(t);
        final ttype = (talk['type'] ?? '').toString();
        final body = (talk['body'] is Map) ? Map<String, dynamic>.from(talk['body']) : <String, dynamic>{};
        final url = '$base/students/lecture-talks/${talk['id']}';
        if (ttype == 'choice_question' || ttype == 'choice_survey') {
          final choices = body['choices'] as List? ?? [];
          if (choices.isNotEmpty && choices.first is Map) {
            await session.put(url, jsonBody: {'value': {ttype: {'value': choices.first['value']}}});
          }
        } else if (ttype == 'puzzle') {
          final model = body['model_answer'] ??
              (body['cards'] as List? ?? []).whereType<Map>().map((c) => c['id']).where((id) => id != null).toList();
          if (model is List && model.isNotEmpty) {
            await session.put(url, jsonBody: {'value': {'puzzle': {'answer': model}}});
          }
        } else if (ttype == 'try' || ttype == 'try_large' || ttype == 'try_partial') {
          await _solveTryTalk(talk, defaultLang, contentId);
        }
      }
      await session.put('$base/students/lectures/$lid/complete');
      await Future.delayed(const Duration(milliseconds: 50));
    }
  }

  Future<void> _answerQ(dynamic qid, String type, dynamic val, bool isReview) async {
    final path = isReview ? 'review-questions' : 'test-questions';
    if (type == 'choice') {
      await session.put('$base/students/$path/$qid/answer/choice', jsonBody: {'choice_id': val});
    } else {
      await session.put('$base/students/$path/$qid/answer/description', jsonBody: {'answer_code': val});
    }
  }

  Map<dynamic, List<dynamic>> _extractAnswers(Map<String, dynamic> result) {
    final map = <dynamic, List<dynamic>>{};
    for (final c in (result['choice_results'] as List? ?? [])) {
      if (c is! Map) continue;
      final choices = (c['choices'] as List? ?? []).whereType<Map>();
      final correctList = choices
          .where((ch) => ch['correct'] == true)
          .map((ch) => (ch['choice'] as Map?)?['id'])
          .where((id) => id != null)
          .toList();
      final correct = correctList.isNotEmpty ? correctList.first : null;
      if (correct != null) map[c['question_id']] = ['choice', correct];
    }
    for (final d in (result['description_results'] as List? ?? [])) {
      if (d is Map && d['model_answer'] != null && d['model_answer'].toString().isNotEmpty) {
        map[d['question_id']] = ['desc', d['model_answer']];
      }
    }
    return map;
  }

  Future<void> _solveChapter(dynamic cid, bool isReview, String defaultLang, String contentId, bool force) async {
    final ch = CookieSession.safeJson(await session.get('$base/chapters/$cid'));
    if (ch is! Map) return;
    final lectures = List.from(ch['lectures'] as List? ?? []);
    lectures.sort((a, b) => ((a['seq'] as num?) ?? 0).compareTo((b['seq'] as num?) ?? 0));
    final total = ((ch['chapter'] as Map?)?['question_count'] as num?)?.toInt() ?? 0;
    final st = CookieSession.safeJson(await session.get('$base/students/chapters/$cid/test'));
    final state = st is Map ? st : {};
    var result = await _getTestResult(cid, isReview);
    var correct = (result['correct_count'] as num?)?.toInt() ?? 0;

    if (!force && state['work_in_process'] != true && state['visible_result'] == true && correct >= total) {
      return;
    }

    await _solveLectures(lectures, defaultLang, cid, contentId);

    if (total == 0 || (!force && correct >= total)) return;

    await session.put('$base/students/chapters/$cid/test');
    await Future.delayed(const Duration(milliseconds: 300));
    var questions = CookieSession.safeJson(await session.get('$base/chapters/$cid/test'));
    if (questions is! List || questions.isEmpty) return;

    var answers = _extractAnswers(result);
    if (answers.length < questions.length) {
      for (final q in questions) {
        if (q is! Map || q['question'] is! Map) continue;
        final qid = q['question']['id'];
        final choices = q['choices'] as List?;
        if (choices != null && choices.isNotEmpty) {
          await _answerQ(qid, 'choice', choices.first['id'], isReview);
        } else if (q['descriptions'] != null) {
          final dummy = defaultLang.contains('python') ? 'print()' : 'console.log();';
          await _answerQ(qid, 'desc', dummy, isReview);
        }
      }
      await Future.delayed(const Duration(milliseconds: 1100));
      result = await _getTestResult(cid, isReview);
      correct = (result['correct_count'] as num?)?.toInt() ?? 0;
      answers = _extractAnswers(result);
      if (!force && correct >= total) return;

      await session.put('$base/students/chapters/$cid/test');
      await Future.delayed(const Duration(milliseconds: 450));
      questions = CookieSession.safeJson(await session.get('$base/chapters/$cid/test'));
      if (questions is! List || questions.isEmpty) return;
    }

    for (final q in questions) {
      if (q is! Map || q['question'] is! Map) continue;
      final qid = q['question']['id'];
      if (answers.containsKey(qid)) {
        await _answerQ(qid, answers[qid]![0] as String, answers[qid]![1], isReview);
      }
    }
    await Future.delayed(const Duration(milliseconds: 1000));
  }

  Future<CourseSolveStats> runCourse(
    Map<String, dynamic> course,
    String label, {
    bool force = false,
    int? maxChapters,
    Set<String>? selectedChapterIds,
    required ProgressFn onProgress,
  }) async {
    final contentId = course['content_id'].toString();
    final defaultLang = contentId.toLowerCase().contains('python') ? 'python' : 'javascript';
    var chapters = await fetchChapters(course);
    if (chapters.isEmpty) throw SolverError('لا توجد فصول متاحة لمادة $label');

    if (selectedChapterIds != null && selectedChapterIds.isNotEmpty) {
      chapters = chapters.where((c) => selectedChapterIds.contains(c.id.toString())).toList();
    }
    if (maxChapters != null && maxChapters > 0 && chapters.length > maxChapters) {
      chapters = chapters.take(maxChapters).toList();
    }

    final total = chapters.length;
    var done = 0;
    var points = 0;
    for (var i = 0; i < total; i++) {
      _check();
      final ch = chapters[i];
      onProgress(i, total, 'الفصل ${i + 1}/$total — ${ch.title}');
      log('info', 'الفصل ${i + 1}/$total — ${ch.title}');
      try {
        await _solveChapter(ch.id, ch.testType == 'review', defaultLang, contentId, force);
        done++;
        points += ch.questionCount;
      } on SolverCanceled {
        rethrow;
      } catch (e) {
        log('warn', 'تخطي خطأ في ${ch.title}: $e');
      }
      onProgress(i + 1, total, 'تم ${i + 1} من $total فصل');
    }
    return CourseSolveStats(
      doneChapters: done,
      totalChapters: total,
      donePoints: points,
      totalPoints: points,
      pointsLabel: 'الألماس',
    );
  }
}

// ======================= محرك SPX (الثقافة المالية) =======================

class SpxSolver {
  static const String base = 'https://egy.app.spx-learning-square.com/api/v1';
  static const String origin = 'https://egy.app.spx-learning-square.com';

  final StopCheck isCanceled;
  final LogFn log;
  final CookieSession session;
  List<Map<String, dynamic>> subjects = [];

  SpxSolver({required this.isCanceled, required this.log})
      : session = CookieSession(initialHeaders: {
          'user-agent': 'Mozilla/5.0 (Linux; Android 14) Gecko/20100101 Firefox/139.0',
          'accept': 'application/json, text/plain, */*',
          'content-type': 'application/json',
          'origin': origin,
          'referer': '$origin/login',
        });

  void _check() {
    if (isCanceled()) throw SolverCanceled();
  }

  Future<void> login(String loginId, String password) async {
    _check();
    final r = await session.post('$base/auth/login', jsonBody: {'login_id': loginId, 'password': password});
    final body = CookieSession.safeJson(r);
    if (r.statusCode != 200 || body is! Map || body['success'] != true) {
      throw const SolverError('تعذّر تسجيل الدخول إلى منصة الثقافة المالية SPX.');
    }
    final subs = CookieSession.safeJson(await session.get('$base/subjects'));
    final raw = (subs is Map ? subs['data'] : null) as List? ?? [];
    subjects = raw
        .whereType<Map>()
        .map((e) => Map<String, dynamic>.from(e))
        .where((s) => s['kind'] != 'game')
        .toList();
    if (subjects.isEmpty) throw const SolverError('لا توجد مواد ثقافة مالية متاحة لهذا الحساب.');
  }

  Future<CourseSolveStats> runAll({int? maxItems, required ProgressFn onProgress}) async {
    var doneAll = 0;
    var totalAll = 0;
    for (final sub in subjects) {
      _check();
      final sid = sub['id'];
      session.headers['referer'] = '$origin/subjects/$sid/curriculum';
      await session.post('$base/subjects/$sid/media-cookie', jsonBody: {});
      final cur = CookieSession.safeJson(await session.get('$base/subjects/$sid/curriculum'));
      final units = (cur is Map ? cur['data'] : null) as List? ?? [];
      final items = <Map<String, dynamic>>[];
      for (final u in units) {
        if (u is Map && u['items'] is List) {
          for (final it in (u['items'] as List)) {
            if (it is Map) items.add(Map<String, dynamic>.from(it));
          }
        }
      }
      final todo = items.where((i) => i['is_completed'] != true).toList();
      final capped = (maxItems != null && maxItems > 0) ? todo.take(maxItems).toList() : todo;
      totalAll += capped.length;
      for (var i = 0; i < capped.length; i++) {
        _check();
        final it = capped[i];
        final type = (it['item_type'] ?? '').toString();
        final id = it['id'];
        log('info', 'SPX: ${it['name'] ?? type} (${i + 1}/${capped.length})');
        onProgress(i, capped.length, '${i + 1}/${capped.length}');
        if (type == 'chapter') {
          final br = CookieSession.safeJson(await session.get('$base/chapters/$id/blocks'));
          final blocks = ((br is Map ? br['data'] : null)?['blocks'] as List? ?? []);
          for (final b in blocks) {
            if (b is Map && b['type'] == 'question') {
              for (final opt in (b['options'] as List? ?? [])) {
                final ar = await session.post('$base/chapters/$id/answer',
                    jsonBody: {'block_id': b['id'], 'selected_option_id': opt['id'], 'hint_used': 0});
                final ad = CookieSession.safeJson(ar);
                if (ar.statusCode == 200 && ad is Map && (ad['data'] as Map?)?['is_correct'] == true) break;
              }
            }
          }
          await session.post('$base/chapters/$id/complete', jsonBody: {});
          doneAll++;
        } else if (type == 'review') {
          await session.get('$base/reviews/$id/items');
          await session.post('$base/reviews/$id/complete', jsonBody: {});
          doneAll++;
        }
        onProgress(i + 1, capped.length, 'تم ${i + 1}/${capped.length}');
      }
    }
    return CourseSolveStats(
      doneChapters: doneAll,
      totalChapters: max(totalAll, doneAll),
      donePoints: doneAll,
      totalPoints: max(totalAll, doneAll),
      pointsLabel: 'العناصر',
    );
  }
}

// ======================= محرك TOFAS (Sprix Portal) =======================

class TofasSolver {
  static const String api = 'https://egy.learning.programming-sc.com';
  static const String mode = 'practice';
  static const String _cacheKey = 'madel_tofas_bank_v1';

  final StopCheck isCanceled;
  final LogFn log;
  final CookieSession session;

  TofasSolver({required this.isCanceled, required this.log})
      : session = CookieSession(initialHeaders: {
          'accept': 'application/json, text/plain, */*',
          'content-type': 'application/json',
          'origin': api,
          'user-agent': 'Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/139.0.0.0 Mobile Safari/537.36',
        });

  void _check() {
    if (isCanceled()) throw SolverCanceled();
  }

  Future<void> login(String user, String password) async {
    _check();
    session.headers['referer'] = '$api/login';
    final r = await session.post('$api/api/auth/login', jsonBody: {'username': user, 'password': password});
    if (r.statusCode != 200) {
      throw const SolverError('كود الطالب أو كلمة المرور غير صحيحة (منصة TOFAS).');
    }
    final d = CookieSession.safeJson(r);
    final tok = session.cookies['auth_token'] ?? (d is Map ? d['token']?.toString() : null);
    if (tok == null || tok.isEmpty) {
      throw const SolverError('تعذّر الحصول على جلسة الدخول من منصة TOFAS.');
    }
    session.setCookie('auth_token', tok);
  }

  Future<dynamic> _begin(String tid) async {
    try {
      final cur = CookieSession.safeJson(await session.get('$api/api/attempts/current?test_id=$tid&mode=$mode'));
      if (cur is Map && cur['id'] != null) {
        final aid = cur['id'];
        final c1 = await session.post('$api/api/attempts/$aid/cancel');
        if (c1.statusCode != 200) await session.post('$api/api/attempts/$aid/submit');
      }
    } catch (_) {}
    session.headers['referer'] = '$api/practice/$tid?mode=$mode&questionIndex=0';
    final r = await session.post('$api/api/attempts/start', jsonBody: {'test_id': tid, 'mode': mode});
    if (r.statusCode == 200) {
      final d = CookieSession.safeJson(r);
      if (d is Map) return d['id'] ?? d['attempt_id'] ?? (d['data'] as Map?)?['id'];
    }
    return null;
  }

  Future<List<Map<String, dynamic>>> _questions(String tid) async {
    final r = await session.get('$api/api/tests/$tid/questions');
    if (r.statusCode != 200) return [];
    final d = CookieSession.safeJson(r);
    final raw = d is List ? d : (d is Map ? (d['questions'] ?? d['data'] ?? []) : []);
    return (raw as List).whereType<Map>().map((e) => Map<String, dynamic>.from(e)).toList();
  }

  Future<CourseSolveStats> runSuite(String suite, {int? maxTests, required ProgressFn onProgress}) async {
    var tests = suite == 'java_en'
        ? List.generate(5, (i) => 't-js-l1-en-${i + 1}')
        : List.generate(5, (i) => 't-js-l1-ar-${i + 1}');
    if (maxTests != null && maxTests > 0 && tests.length > maxTests) {
      tests = tests.take(maxTests).toList();
    }

    final prefs = await SharedPreferences.getInstance();
    final bank = <String, dynamic>{};
    try {
      final raw = prefs.getString(_cacheKey);
      if (raw != null) bank.addAll(Map<String, dynamic>.from(jsonDecode(raw) as Map));
    } catch (_) {}
    log('info', 'TOFAS: ${bank.length} إجابة محفوظة — ${tests.length} نماذج.');

    var doneTests = 0;
    var doneQ = 0;
    var totalQ = 0;

    for (var idx = 0; idx < tests.length; idx++) {
      _check();
      final tid = tests[idx];
      onProgress(idx, tests.length, 'النموذج ${idx + 1}/${tests.length} ($tid)');
      final a1 = await _begin(tid);
      if (a1 == null) {
        log('warn', '$tid: تعذّر بدء المحاولة، تم التخطي.');
        continue;
      }
      final qs = await _questions(tid);
      var fresh = false;
      for (final q in qs) {
        _check();
        final qid = (q['id'] ?? q['question_id']).toString();
        if (bank.containsKey(qid)) continue;
        final opts = (q['options'] ?? q['answers'] ?? []) as List;
        if (opts.isEmpty) continue;
        final r = await session.post('$api/api/attempts/$a1/answers',
            jsonBody: {'question_id': q['id'] ?? q['question_id'], 'selected_answer_id': opts.first['id']});
        if (r.statusCode == 200) {
          final d = CookieSession.safeJson(r);
          if (d is Map) {
            if (d['is_correct'] == true) {
              bank[qid] = opts.first['id'];
              fresh = true;
            } else if (d['correct_answer_id'] != null) {
              bank[qid] = d['correct_answer_id'];
              fresh = true;
            }
          }
        }
        await Future.delayed(const Duration(milliseconds: 160));
      }
      if (fresh) await prefs.setString(_cacheKey, jsonEncode(bank));

      final a2 = await _begin(tid);
      if (a2 == null) continue;
      final qs2 = await _questions(tid);
      var ans = 0;
      for (final q in qs2) {
        _check();
        final qid = (q['id'] ?? q['question_id']).toString();
        if (bank.containsKey(qid)) {
          final r = await session.post('$api/api/attempts/$a2/answers',
              jsonBody: {'question_id': q['id'] ?? q['question_id'], 'selected_answer_id': bank[qid]});
          if (r.statusCode == 200) ans++;
        }
        await Future.delayed(const Duration(milliseconds: 160));
      }
      doneTests++;
      doneQ += ans;
      totalQ += qs2.length;
      log('ok', '$tid: اكتمل الحل ($ans/${qs2.length} سؤال).');
      onProgress(idx + 1, tests.length, 'تم ${idx + 1}/${tests.length} نموذج');
    }

    return CourseSolveStats(
      doneChapters: doneTests,
      totalChapters: tests.length,
      donePoints: doneQ,
      totalPoints: totalQ,
      pointsLabel: 'الأسئلة',
    );
  }
}
