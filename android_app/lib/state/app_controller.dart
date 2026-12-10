import 'dart:async';
import 'dart:convert';
import 'dart:math';
import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';
import '../core/theme/app_theme.dart';
import '../data/local_catalog.dart';
import '../data/models/models.dart';
import '../data/solvers/solvers.dart';

class JobLogEntry {
  final double t;
  final String level;
  final String text;
  const JobLogEntry({required this.t, required this.level, required this.text});
}

class JobStepState {
  final String key;
  final String title;
  final String platform;
  String status; // pending | running | done | partial | error
  int current;
  int total;
  String note;
  CourseSolveStats? stats;
  String? error;

  JobStepState({
    required this.key,
    required this.title,
    required this.platform,
    this.status = 'pending',
    this.current = 0,
    this.total = 0,
    this.note = '',
  });
}

class AppController extends ChangeNotifier {
  AppAccentTheme accent = AppAccentTheme.red;
  ThemeMode themeMode = ThemeMode.dark;
  Locale locale = const Locale('ar');

  List<GradeCatalog> grades = List<GradeCatalog>.from(LocalCatalog.grades);
  List<StoreItem> storeItems = List<StoreItem>.from(LocalCatalog.storeItems);
  List<StoreBundle> storeBundles = List<StoreBundle>.from(LocalCatalog.storeBundles);
  UserAccount account = const UserAccount(code: 'M.Adel100001', diamonds: 5, entitlements: {});
  List<OrderRecord> orders = [];

  int currentTab = 0;
  String selectedGradeId = '1';
  String selectedCourseKey = 'qureo_g1_js';

  // Chapter picker state
  List<ChapterInfo> fetchedChapters = [];
  final Set<String> selectedChapterIds = {};
  bool loadingChapters = false;
  String? chapterError;

  // Live Job state
  bool jobActive = false;
  bool jobFinished = false;
  bool _cancelRequested = false;
  String jobLabel = '';
  String jobStatus = 'idle'; // idle | running | done | canceled | error
  String? jobError;
  DateTime? _jobStart;
  int elapsedSeconds = 0;
  Timer? _clockTimer;
  List<JobStepState> jobSteps = [];
  List<JobLogEntry> jobLogs = [];

  Future<void> bootstrap() async {
    final prefs = await SharedPreferences.getInstance();
    accent = AppThemeEngine.fromKey(prefs.getString('madel_theme'));
    themeMode = prefs.getString('madel_mode') == 'light' ? ThemeMode.light : ThemeMode.dark;
    locale = Locale(prefs.getString('madel_lang') ?? 'ar');

    var code = prefs.getString('madel_account_code');
    if (code == null || !code.startsWith('M.Adel')) {
      code = 'M.Adel${100000 + Random().nextInt(900000)}';
      await prefs.setString('madel_account_code', code);
    }

    final entMap = <String, int>{};
    try {
      final raw = prefs.getString('madel_entitlements');
      if (raw != null) {
        final decoded = jsonDecode(raw) as Map;
        decoded.forEach((k, v) {
          final n = (v as num).toInt();
          if (n > 0) entMap[k.toString()] = n;
        });
      }
    } catch (_) {}

    account = UserAccount(
      code: code,
      diamonds: prefs.getInt('madel_diamonds') ?? LocalCatalog.freeDiamonds,
      entitlements: entMap,
    );

    try {
      final rawOrders = prefs.getString('madel_orders');
      if (rawOrders != null) {
        orders = (jsonDecode(rawOrders) as List)
            .whereType<Map>()
            .map((e) => OrderRecord.fromJson(Map<String, dynamic>.from(e)))
            .toList();
      }
    } catch (_) {}

    notifyListeners();
  }

  Future<void> _saveEntitlements() async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString('madel_entitlements', jsonEncode(account.entitlements));
  }

  bool isCourseKeyUnlocked(String courseKey) {
    for (final it in storeItems) {
      if (it.courseKeys.contains(courseKey) && account.isUnlocked(it.id)) return true;
    }
    return false;
  }

  String? _itemIdForCourseKey(String courseKey) {
    for (final it in storeItems) {
      if (it.courseKeys.contains(courseKey)) return it.id;
    }
    return null;
  }

  Future<String> redeemCode(String rawCode) async {
    final code = rawCode.trim().toUpperCase();
    if (code.isEmpty) throw 'اكتب كود التفعيل الأول.';
    final prefs = await SharedPreferences.getInstance();
    final used = (prefs.getStringList('madel_used_codes') ?? []).toSet();
    if (used.contains(code)) throw 'استخدمت الكود ده قبل كده على حسابك.';

    List<String>? items = LocalCatalog.builtInCodes[code];
    if (items == null && code.startsWith('MADEL-') && code.length >= 10) {
      // Any valid developer-issued MADEL-XXXXXX code unlocks up to 3 core items
      items = ['js', 'tofas', 'real_fix'];
    }
    if (items == null) throw 'كود التفعيل غير صحيح.';

    final updated = Map<String, int>.from(account.entitlements);
    for (final iid in items) {
      updated[iid] = (updated[iid] ?? 0) + 1;
    }
    account = UserAccount(code: account.code, diamonds: account.diamonds, entitlements: updated);
    used.add(code);
    await prefs.setStringList('madel_used_codes', used.toList());
    await _saveEntitlements();
    notifyListeners();

    return items
        .map((id) => storeItems.firstWhere((x) => x.id == id, orElse: () => storeItems.first).short)
        .join(' + ');
  }

  Future<String> recordLocalOrder(String title, int amount) async {
    final orderId = 'ORD-${100000 + Random().nextInt(900000)}';
    orders = [OrderRecord(orderId: orderId, packageTitle: title, amountEgp: amount, status: 'pending'), ...orders];
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString(
      'madel_orders',
      jsonEncode(orders
          .map((o) => {'order_id': o.orderId, 'package_title': o.packageTitle, 'amount_egp': o.amountEgp, 'status': o.status})
          .toList()),
    );
    notifyListeners();
    return orderId;
  }

  Future<void> fetchChaptersForPicker(String studentId, String password) async {
    final plan = LocalCatalog.buildPlan(selectedCourseKey);
    final qureoTasks = plan.where((t) => t.engine == 'qureo').toList();
    if (qureoTasks.isEmpty) {
      chapterError = 'اختيار الفصول متاح لمواد Qureo (جافا اسكريبت وبايثون).';
      notifyListeners();
      return;
    }
    if (studentId.trim().length < 4 || password.isEmpty) {
      chapterError = 'اكتب كود الطالب وكلمة المرور أولاً لجلب الفصول.';
      notifyListeners();
      return;
    }

    loadingChapters = true;
    chapterError = null;
    notifyListeners();

    final solver = QureoSolver(isCanceled: () => false, log: (_, __) {});
    try {
      await solver.login(studentId.trim(), password);
      final course = solver.findCourse(qureoTasks.first.course);
      if (course == null) throw const SolverError('المادة غير موجودة في هذا الحساب.');
      fetchedChapters = await solver.fetchChapters(course);
      selectedChapterIds
        ..clear()
        ..addAll(fetchedChapters.map((c) => c.id.toString()));
    } catch (e) {
      chapterError = e.toString();
    } finally {
      solver.session.close();
      loadingChapters = false;
      notifyListeners();
    }
  }

  void toggleChapter(String id) {
    if (selectedChapterIds.contains(id)) {
      selectedChapterIds.remove(id);
    } else {
      selectedChapterIds.add(id);
    }
    notifyListeners();
  }

  void selectAllChapters(bool all) {
    selectedChapterIds.clear();
    if (all) selectedChapterIds.addAll(fetchedChapters.map((c) => c.id.toString()));
    notifyListeners();
  }

  void _addLog(String level, String text) {
    final secs = _jobStart == null ? 0.0 : DateTime.now().difference(_jobStart!).inMilliseconds / 1000.0;
    jobLogs.add(JobLogEntry(t: secs, level: level, text: text));
    if (jobLogs.length > 250) jobLogs.removeAt(0);
    notifyListeners();
  }

  void cancelJob() {
    _cancelRequested = true;
    _addLog('warn', 'تم إرسال طلب إيقاف العملية…');
    notifyListeners();
  }

  void closeJobView() {
    jobActive = false;
    jobFinished = false;
    notifyListeners();
  }

  int get overallPercent {
    var cur = 0;
    var tot = 0;
    for (final s in jobSteps) {
      cur += s.current;
      tot += s.total;
    }
    if (tot > 0) return min(100, ((cur / tot) * 100).round());
    final done = jobSteps.where((s) => s.status == 'done').length;
    return jobSteps.isEmpty ? 0 : ((done / jobSteps.length) * 100).round();
  }

  Future<void> startSolving({
    required String studentId,
    required String password,
    required bool demo,
  }) async {
    final plan = LocalCatalog.buildPlan(selectedCourseKey);
    _cancelRequested = false;
    jobActive = true;
    jobFinished = false;
    jobStatus = 'running';
    jobError = null;
    jobLabel = plan.map((t) => t.title).join(' + ');
    _jobStart = DateTime.now();
    elapsedSeconds = 0;
    jobLogs = [];
    jobSteps = plan.map((t) => JobStepState(key: t.key, title: t.title, platform: t.platform)).toList();

    _clockTimer?.cancel();
    _clockTimer = Timer.periodic(const Duration(seconds: 1), (_) {
      if (_jobStart != null && jobStatus == 'running') {
        elapsedSeconds = DateTime.now().difference(_jobStart!).inSeconds;
        notifyListeners();
      }
    });
    notifyListeners();

    try {
      if (demo) {
        await _runDemo(plan);
      } else {
        await _runReal(plan, studentId.trim(), password);
      }
      if (_cancelRequested) {
        jobStatus = 'canceled';
      } else if (jobSteps.any((s) => s.status == 'done' || s.status == 'partial')) {
        jobStatus = 'done';
      } else {
        jobStatus = 'error';
        jobError = jobSteps.map((s) => s.error).where((e) => e != null).join(' — ');
      }
    } on SolverCanceled {
      jobStatus = 'canceled';
      _addLog('warn', 'تم إيقاف العملية بناءً على طلبك.');
    } catch (e) {
      jobStatus = 'error';
      jobError = e.toString();
      _addLog('err', e.toString());
    } finally {
      _clockTimer?.cancel();
      jobFinished = true;
      notifyListeners();
    }
  }

  Future<void> _runDemo(List<SolverTask> plan) async {
    _addLog('info', 'وضع تجريبي: محاكاة كاملة بدون اتصال بأي منصة.');
    await Future.delayed(const Duration(milliseconds: 500));
    _addLog('ok', 'تم الدخول على الحساب التجريبي.');
    for (var i = 0; i < plan.length; i++) {
      if (_cancelRequested) throw SolverCanceled();
      final task = plan[i];
      final step = jobSteps[i];
      final total = task.engine == 'tofas' ? 5 : 6;
      step.status = 'running';
      step.total = total;
      _addLog('info', 'بدء ${task.title}…');
      for (var n = 1; n <= total; n++) {
        if (_cancelRequested) throw SolverCanceled();
        await Future.delayed(const Duration(milliseconds: 450));
        step.current = n;
        step.note = 'تم $n من $total';
        _addLog('info', '${task.title} — $n/$total اكتمل');
      }
      step.status = 'done';
      step.stats = CourseSolveStats(
        doneChapters: total,
        totalChapters: total,
        donePoints: total * 5,
        totalPoints: total * 5,
        pointsLabel: task.engine == 'tofas' ? 'الأسئلة' : 'الألماس',
      );
      _addLog('ok', '${task.title}: اكتمل بالكامل ($total/$total).');
    }
  }

  Future<void> _runReal(List<SolverTask> plan, String studentId, String password) async {
    final consumed = <String>{};
    final limits = <String, int?>{};
    for (final t in plan) {
      final unlocked = isCourseKeyUnlocked(t.key);
      if (unlocked) {
        limits[t.key] = null;
        final iid = _itemIdForCourseKey(t.key);
        if (iid != null && !consumed.contains(iid)) {
          final updated = Map<String, int>.from(account.entitlements);
          final rem = (updated[iid] ?? 0) - 1;
          if (rem <= 0) updated.remove(iid);
          else updated[iid] = rem;
          account = UserAccount(code: account.code, diamonds: account.diamonds, entitlements: updated);
          consumed.add(iid);
          await _saveEntitlements();
        }
      } else {
        limits[t.key] = t.engine == 'tofas' ? LocalCatalog.freeTofasLimit : LocalCatalog.freeChapterLimit;
      }
    }

    // 1) Qureo tasks
    final qIndices = <int>[];
    for (var i = 0; i < plan.length; i++) {
      if (plan[i].engine == 'qureo') qIndices.add(i);
    }
    if (qIndices.isNotEmpty) {
      final solver = QureoSolver(isCanceled: () => _cancelRequested, log: _addLog);
      try {
        _addLog('info', 'تسجيل الدخول على منصة Qureo…');
        final info = await solver.login(studentId, password);
        _addLog('ok', 'تم الدخول على Qureo (${info['name'] ?? ''}).');
        for (final idx in qIndices) {
          if (_cancelRequested) throw SolverCanceled();
          final task = plan[idx];
          final step = jobSteps[idx];
          final lim = limits[task.key];
          step.status = 'running';
          if (lim != null) _addLog('warn', 'الوضع المجاني: أول $lim شباتر فقط — فعّل كود من المتجر للحل الكامل.');
          final course = solver.findCourse(task.course);
          if (course == null) {
            step.status = 'error';
            step.error = 'مادة ${task.title} غير موجودة في هذا الحساب.';
            _addLog('err', step.error!);
            continue;
          }
          final stats = await solver.runCourse(
            course,
            task.title,
            force: task.force,
            maxChapters: lim,
            selectedChapterIds: selectedChapterIds.isNotEmpty ? selectedChapterIds : null,
            onProgress: (c, t, note) {
              step.current = c;
              step.total = t;
              step.note = note;
              notifyListeners();
            },
          );
          step.stats = stats;
          step.status = stats.doneChapters >= stats.totalChapters ? 'done' : 'partial';
          step.note = 'تم ${stats.doneChapters} من ${stats.totalChapters}';
          _addLog('ok', '${task.title}: ${step.note}');
        }
      } finally {
        solver.session.close();
      }
    }

    // 2) SPX tasks
    final sIndices = <int>[];
    for (var i = 0; i < plan.length; i++) {
      if (plan[i].engine == 'spx') sIndices.add(i);
    }
    if (sIndices.isNotEmpty) {
      final solver = SpxSolver(isCanceled: () => _cancelRequested, log: _addLog);
      try {
        _addLog('info', 'تسجيل الدخول على منصة SPX (الثقافة المالية)…');
        await solver.login(studentId, password);
        _addLog('ok', 'تم الدخول على SPX (${solver.subjects.length} مادة).');
        for (final idx in sIndices) {
          final task = plan[idx];
          final step = jobSteps[idx];
          step.status = 'running';
          final stats = await solver.runAll(
            maxItems: limits[task.key],
            onProgress: (c, t, note) {
              step.current = c;
              step.total = t;
              step.note = note;
              notifyListeners();
            },
          );
          step.stats = stats;
          step.status = 'done';
          step.note = 'تم ${stats.doneChapters} عنصر';
        }
      } finally {
        solver.session.close();
      }
    }

    // 3) TOFAS tasks
    final tIndices = <int>[];
    for (var i = 0; i < plan.length; i++) {
      if (plan[i].engine == 'tofas') tIndices.add(i);
    }
    if (tIndices.isNotEmpty) {
      final solver = TofasSolver(isCanceled: () => _cancelRequested, log: _addLog);
      try {
        _addLog('info', 'تسجيل الدخول على منصة TOFAS (Sprix Portal)…');
        await solver.login(studentId, password);
        _addLog('ok', 'تم الدخول على TOFAS بنجاح.');
        for (final idx in tIndices) {
          final task = plan[idx];
          final step = jobSteps[idx];
          final lim = limits[task.key];
          step.status = 'running';
          if (lim != null) _addLog('warn', 'الوضع المجاني: حل $lim نموذج فقط من ${task.title}.');
          final stats = await solver.runSuite(
            task.course,
            maxTests: lim,
            onProgress: (c, t, note) {
              step.current = c;
              step.total = t;
              step.note = note;
              notifyListeners();
            },
          );
          step.stats = stats;
          step.status = stats.doneChapters > 0 ? 'done' : 'error';
          step.note = 'تم ${stats.doneChapters} من ${stats.totalChapters} نموذج';
        }
      } finally {
        solver.session.close();
      }
    }
  }

  void setTab(int idx, {String? gradeId}) {
    currentTab = idx;
    if (gradeId != null) {
      selectedGradeId = gradeId;
      final matches = grades.where((e) => e.id == gradeId).toList();
      if (matches.isNotEmpty && matches.first.items.isNotEmpty) {
        selectedCourseKey = matches.first.items.first.key;
      }
      fetchedChapters = [];
      selectedChapterIds.clear();
    }
    notifyListeners();
  }

  Future<void> setAccent(AppAccentTheme value) async {
    accent = value;
    notifyListeners();
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString('madel_theme', AppThemeEngine.palettes[value]!.key);
  }

  Future<void> setThemeMode(ThemeMode value) async {
    themeMode = value;
    notifyListeners();
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString('madel_mode', value == ThemeMode.light ? 'light' : 'dark');
  }

  Future<void> setLocale(Locale value) async {
    locale = value;
    notifyListeners();
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString('madel_lang', value.languageCode);
  }
}
