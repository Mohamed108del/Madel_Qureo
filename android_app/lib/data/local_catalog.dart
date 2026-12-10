import 'models/models.dart';

class SolverTask {
  final String key;
  final String title;
  final String platform;
  final String engine; // qureo | spx | tofas
  final String course; // javascript | python | financial | java_ar | java_en
  final String gradeId;
  final bool force;

  const SolverTask({
    required this.key,
    required this.title,
    required this.platform,
    required this.engine,
    required this.course,
    required this.gradeId,
    this.force = false,
  });
}

class LocalCatalog {
  static const int freeDiamonds = 5;
  static const int freeChapterLimit = 5;
  static const int freeTofasLimit = 1;

  static const Map<String, SolverTask> tasks = {
    'qureo_g1_js': SolverTask(
      key: 'qureo_g1_js',
      title: 'جافا اسكريبت',
      platform: 'Qureo',
      engine: 'qureo',
      course: 'javascript',
      gradeId: '1',
    ),
    'qureo_g2_js': SolverTask(
      key: 'qureo_g2_js',
      title: 'جافا اسكريبت',
      platform: 'Qureo',
      engine: 'qureo',
      course: 'javascript',
      gradeId: '2',
    ),
    'qureo_g2_py': SolverTask(
      key: 'qureo_g2_py',
      title: 'بايثون',
      platform: 'Qureo',
      engine: 'qureo',
      course: 'python',
      gradeId: '2',
    ),
    'spx_g2_fin': SolverTask(
      key: 'spx_g2_fin',
      title: 'ثقافة مالية',
      platform: 'SPX',
      engine: 'spx',
      course: 'financial',
      gradeId: '2',
    ),
    'tofas_java_ar': SolverTask(
      key: 'tofas_java_ar',
      title: 'JAVA_AR — 5',
      platform: 'Sprix',
      engine: 'tofas',
      course: 'java_ar',
      gradeId: 'tofas',
    ),
    'tofas_java_en': SolverTask(
      key: 'tofas_java_en',
      title: 'JAVA_EN — 5',
      platform: 'Sprix',
      engine: 'tofas',
      course: 'java_en',
      gradeId: 'tofas',
    ),
    'qureo_real_js': SolverTask(
      key: 'qureo_real_js',
      title: 'جافا اسكريبت (حل حقيقي)',
      platform: 'Qureo',
      engine: 'qureo',
      course: 'javascript',
      gradeId: 'real_fix',
      force: true,
    ),
    'qureo_real_py': SolverTask(
      key: 'qureo_real_py',
      title: 'بايثون (حل حقيقي)',
      platform: 'Qureo',
      engine: 'qureo',
      course: 'python',
      gradeId: 'real_fix',
      force: true,
    ),
  };

  static const Map<String, List<String>> bundles = {
    'bundle_g1': ['qureo_g1_js'],
    'bundle_g2': ['qureo_g2_js', 'qureo_g2_py', 'spx_g2_fin'],
    'tofas_all': ['tofas_java_ar', 'tofas_java_en'],
    'bundle_real_all': ['qureo_real_js', 'qureo_real_py'],
  };

  static List<SolverTask> buildPlan(String courseKey) {
    if (bundles.containsKey(courseKey)) {
      return bundles[courseKey]!.map((k) => tasks[k]!).toList();
    }
    if (tasks.containsKey(courseKey)) {
      return [tasks[courseKey]!];
    }
    return [tasks['qureo_g1_js']!];
  }

  static const List<GradeCatalog> grades = [
    GradeCatalog(
      id: '1',
      name: 'أولى ثانوي',
      tag: 'الصف الأول الثانوي',
      isNew: false,
      isSolo: false,
      theme: '',
      items: [
        CourseItem(
          key: 'qureo_g1_js',
          title: 'جافا اسكريبت',
          desc: 'منهج أولى ثانوي كامل: دروس واختبارات ومراجعات.',
          kind: 'course',
          platforms: ['Qureo'],
        ),
      ],
    ),
    GradeCatalog(
      id: '2',
      name: 'تانية ثانوي',
      tag: 'الصف الثاني الثانوي',
      isNew: false,
      isSolo: false,
      theme: '',
      items: [
        CourseItem(
          key: 'bundle_g2',
          title: 'كل مواد تانية ثانوي',
          desc: 'جافا وبايثون وثقافة مالية في عملية واحدة.',
          kind: 'bundle',
          platforms: ['Qureo', 'SPX'],
        ),
        CourseItem(
          key: 'qureo_g2_js',
          title: 'جافا اسكريبت',
          desc: 'منهج تانية ثانوي كامل.',
          kind: 'course',
          platforms: ['Qureo'],
        ),
        CourseItem(
          key: 'qureo_g2_py',
          title: 'بايثون',
          desc: 'منهج تانية ثانوي كامل.',
          kind: 'course',
          platforms: ['Qureo'],
        ),
        CourseItem(
          key: 'spx_g2_fin',
          title: 'ثقافة مالية',
          desc: 'كل مواد الثقافة المالية على منصة SPX.',
          kind: 'course',
          platforms: ['SPX'],
        ),
      ],
    ),
    GradeCatalog(
      id: 'tofas',
      name: 'TOFAS / الحل التجريبي',
      tag: 'الصف الأول الثانوي',
      isNew: true,
      isSolo: true,
      theme: '',
      items: [
        CourseItem(
          key: 'tofas_all',
          title: 'حل الكل',
          desc: 'JAVA_AR و JAVA_EN (١٠ نماذج) في عملية واحدة.',
          kind: 'bundle',
          platforms: ['Sprix', 'portal'],
        ),
        CourseItem(
          key: 'tofas_java_ar',
          title: 'JAVA_AR — 5',
          desc: '٥ نماذج تجريبية جافا اسكريبت (عربي) على منصة TOFAS.',
          kind: 'course',
          platforms: ['Sprix', 'portal'],
        ),
        CourseItem(
          key: 'tofas_java_en',
          title: 'JAVA_EN — 5',
          desc: '٥ نماذج تجريبية جافا اسكريبت (إنجليزي) على منصة TOFAS.',
          kind: 'course',
          platforms: ['Sprix', 'portal'],
        ),
      ],
    ),
    GradeCatalog(
      id: 'real_fix',
      name: 'حل امتحان محلول وهمي من بوت (حل حقيقي)',
      tag: 'إعادة حل كل الدروس والخانات والاختبارات من الأول بدون تخطي',
      isNew: false,
      isSolo: true,
      theme: 'danger',
      items: [
        CourseItem(
          key: 'bundle_real_all',
          title: 'حل الكل (حقيقي بدون تخطي)',
          desc: 'إعادة حل جافا اسكريبت وبايثون من الأول بدون skip.',
          kind: 'bundle',
          platforms: ['Qureo', 'FULL'],
        ),
        CourseItem(
          key: 'qureo_real_js',
          title: 'جافا اسكريبت (حل حقيقي)',
          desc: 'حل حقيقي كامل لكل الدروس والخانات الفارغة والاختبارات بدون skip.',
          kind: 'course',
          platforms: ['Qureo', 'FULL'],
        ),
        CourseItem(
          key: 'qureo_real_py',
          title: 'بايثون (حل حقيقي)',
          desc: 'حل حقيقي كامل لكل الدروس والخانات الفارغة والاختبارات بدون skip.',
          kind: 'course',
          platforms: ['Qureo', 'FULL'],
        ),
      ],
    ),
  ];

  static const List<StoreItem> storeItems = [
    StoreItem(
      id: 'js',
      title: 'مادة JavaScript — حل حقيقي',
      short: 'JS',
      price: 70,
      desc: 'حل كامل وحقيقي لكل فصول واختبارات ومراجعات جافا اسكريبت.',
      courseKeys: ['qureo_g1_js', 'qureo_g2_js'],
    ),
    StoreItem(
      id: 'py',
      title: 'مادة Python — حل حقيقي',
      short: 'PY',
      price: 50,
      desc: 'حل كامل وحقيقي لكل فصول واختبارات بايثون.',
      courseKeys: ['qureo_g2_py'],
    ),
    StoreItem(
      id: 'fin',
      title: 'مادة الثقافة المالية — حل حقيقي',
      short: 'ثقافة مالية',
      price: 40,
      desc: 'حل كامل وحقيقي لكل عناصر الثقافة المالية على SPX.',
      courseKeys: ['spx_g2_fin'],
    ),
    StoreItem(
      id: 'tofas',
      title: 'امتحان TOFAS التجريبي (عربي + إنجليزي)',
      short: 'TOFAS',
      price: 70,
      desc: 'حل كل نماذج JAVA_AR (5) و JAVA_EN (5) بالكامل.',
      courseKeys: ['tofas_all', 'tofas_java_ar', 'tofas_java_en'],
    ),
    StoreItem(
      id: 'real_fix',
      title: 'حل اختبار محلول ببوت وهمي ← حل حقيقي',
      short: 'حل حقيقي',
      price: 50,
      desc: 'إعادة حل كل الدروس والخانات الفارغة والاختبارات من الأول بدون skip.',
      courseKeys: ['bundle_real_all', 'qureo_real_js', 'qureo_real_py'],
    ),
  ];

  static const List<StoreBundle> storeBundles = [
    StoreBundle(id: 'pack_all_g2', title: 'JS + PY + ثقافة مالية', items: ['js', 'py', 'fin'], price: 135, originalPrice: 160, badge: 'الأوفر'),
    StoreBundle(id: 'pack_js_tofas', title: 'JS + تجريبي (TOFAS)', items: ['js', 'tofas'], price: 120, originalPrice: 140, badge: 'أولى ثانوي'),
    StoreBundle(id: 'pack_real_tofas', title: 'حل وهمي ← حقيقي + تجريبي (TOFAS)', items: ['real_fix', 'tofas'], price: 90, originalPrice: 120, badge: 'خصم قوي'),
    StoreBundle(id: 'pack_py_fin', title: 'PY + ثقافة مالية', items: ['py', 'fin'], price: 70, originalPrice: 90, badge: 'تانية ثانوي'),
  ];

  static const Map<String, List<String>> builtInCodes = {
    'MADEL-DEMO-JS': ['js'],
    'MADEL-DEMO-ALL3': ['js', 'py', 'fin'],
    'MADEL-DEMO-TOFAS': ['tofas'],
    'MADEL-DEMO-REAL': ['real_fix'],
  };
}
