import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';
import '../core/network/api_client.dart';
import '../core/theme/app_theme.dart';
import '../data/models/models.dart';

class AppController extends ChangeNotifier {
  final ApiClient api;

  AppAccentTheme accent = AppAccentTheme.red;
  ThemeMode themeMode = ThemeMode.dark;
  Locale locale = const Locale('ar');

  List<GradeCatalog> grades = [];
  List<StoreItem> storeItems = [];
  List<StoreBundle> storeBundles = [];
  UserAccount? account;
  List<OrderRecord> orders = [];

  int currentTab = 0;
  String selectedGradeId = '1';
  String? selectedCourseKey;
  bool loading = false;
  String? errorMessage;

  AppController({ApiClient? client}) : api = client ?? ApiClient();

  Future<void> bootstrap() async {
    loading = true;
    notifyListeners();
    try {
      final prefs = await SharedPreferences.getInstance();
      accent = AppThemeEngine.fromKey(prefs.getString('madel_theme'));
      themeMode = prefs.getString('madel_mode') == 'light' ? ThemeMode.light : ThemeMode.dark;
      locale = Locale(prefs.getString('madel_lang') ?? 'ar');
      final savedCode = prefs.getString('madel_account_code');

      final reg = await api.postJson('/api/v2/accounts/register', {
        if (savedCode != null && savedCode.isNotEmpty) 'account_code': savedCode,
      });
      api.setToken(reg['access_token']?.toString());
      account = UserAccount.fromJson(reg['account'] as Map<String, dynamic>);
      await prefs.setString('madel_account_code', account!.code);

      await Future.wait([refreshCatalog(), refreshStore(), refreshOrders()]);
      errorMessage = null;
    } catch (e) {
      errorMessage = e.toString();
    } finally {
      loading = false;
      notifyListeners();
    }
  }

  Future<void> refreshCatalog() async {
    final res = await api.getJson('/api/v2/catalog');
    grades = (res['grades'] as List? ?? [])
        .map((e) => GradeCatalog.fromJson(e as Map<String, dynamic>))
        .toList();
    if (grades.isNotEmpty && selectedCourseKey == null) {
      selectedGradeId = grades.first.id;
      if (grades.first.items.isNotEmpty) selectedCourseKey = grades.first.items.first.key;
    }
    notifyListeners();
  }

  Future<void> refreshStore() async {
    final res = await api.getJson('/api/v2/store');
    storeItems = (res['items'] as List? ?? [])
        .map((e) => StoreItem.fromJson(e as Map<String, dynamic>))
        .toList();
    storeBundles = (res['bundles'] as List? ?? [])
        .map((e) => StoreBundle.fromJson(e as Map<String, dynamic>))
        .toList();
    if (account != null) {
      final me = await api.getJson('/api/v2/accounts/me');
      account = UserAccount.fromJson(me['account'] as Map<String, dynamic>);
    }
    notifyListeners();
  }

  Future<void> refreshOrders() async {
    final res = await api.getJson('/api/v2/orders/me');
    orders = (res['orders'] as List? ?? [])
        .map((e) => OrderRecord.fromJson(e as Map<String, dynamic>))
        .toList();
    notifyListeners();
  }

  Future<String> redeemCode(String code) async {
    final res = await api.postJson('/api/v2/store/redeem', {'code': code.trim()});
    account = UserAccount.fromJson(res['account'] as Map<String, dynamic>);
    notifyListeners();
    final titles = (res['unlocked_titles'] as List? ?? []).join(' + ');
    return titles;
  }

  Future<String> submitOrder({
    required String senderPhone,
    required String packageTitle,
    required List<String> itemIds,
    String? bundleId,
    required String screenshotBase64,
    required String screenshotName,
  }) async {
    final idem = 'ord_${DateTime.now().millisecondsSinceEpoch}_${itemIds.join('_')}';
    final res = await api.postJson('/api/v2/orders', {
      'idempotency_key': idem,
      'sender_phone': senderPhone.trim(),
      'package_title': packageTitle,
      'items': itemIds,
      if (bundleId != null) 'bundle_id': bundleId,
      'screenshot_name': screenshotName,
      'screenshot_data': screenshotBase64,
    });
    await refreshOrders();
    return res['order_id']?.toString() ?? '';
  }

  bool isCourseKeyUnlocked(String courseKey) {
    if (account == null) return false;
    for (final it in storeItems) {
      if (it.courseKeys.contains(courseKey) && account!.isUnlocked(it.id)) return true;
    }
    return false;
  }

  void setTab(int idx, {String? gradeId}) {
    currentTab = idx;
    if (gradeId != null) {
      selectedGradeId = gradeId;
      final matches = grades.where((e) => e.id == gradeId).toList();
      final g = matches.isNotEmpty ? matches.first : null;
      if (g != null && g.items.isNotEmpty) selectedCourseKey = g.items.first.key;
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
