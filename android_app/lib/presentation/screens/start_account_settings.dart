import 'package:flutter/material.dart';
import '../../core/l10n/app_strings.dart';
import '../../core/theme/app_theme.dart';
import '../../state/app_controller.dart';
import '../widgets/badges.dart';

class StartScreen extends StatefulWidget {
  final AppController controller;
  final AppStrings s;

  const StartScreen({super.key, required this.controller, required this.s});

  @override
  State<StartScreen> createState() => _StartScreenState();
}

class _StartScreenState extends State<StartScreen> {
  final _idCtrl = TextEditingController();
  final _passCtrl = TextEditingController();
  bool _hidePass = true;
  bool _demo = false;

  @override
  void dispose() {
    _idCtrl.dispose();
    _passCtrl.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final c = widget.controller;
    final cs = Theme.of(context).colorScheme;
    final mainGrades = c.grades.where((g) => !g.isSolo && !g.isNew).toList();
    final extraGrades = c.grades.where((g) => g.isSolo || g.isNew).toList();
    final matching = c.grades.where((g) => g.id == c.selectedGradeId).toList();
    final activeGrade = matching.isNotEmpty ? matching.first : (c.grades.isNotEmpty ? c.grades.first : null);
    final isQureoSelected = c.selectedGradeId == '1' || c.selectedGradeId == '2' || c.selectedGradeId == 'real_fix';

    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        Text('// جلسة جديدة', style: TextStyle(color: cs.secondary, fontWeight: FontWeight.w800, fontSize: 12)),
        const SizedBox(height: 4),
        const Text('ابدأ الحل', style: TextStyle(fontSize: 22, fontWeight: FontWeight.w900)),
        const SizedBox(height: 14),

        // 01: الصف الدراسي (أولى ثانوي | تانية ثانوي)
        Row(
          children: mainGrades.map((g) {
            final sel = g.id == c.selectedGradeId;
            return Expanded(
              child: Padding(
                padding: const EdgeInsets.symmetric(horizontal: 4),
                child: OutlinedButton(
                  style: OutlinedButton.styleFrom(
                    backgroundColor: sel ? cs.primary.withValues(alpha: 0.18) : null,
                    side: BorderSide(color: sel ? cs.primary : cs.onSurface.withValues(alpha: 0.2)),
                  ),
                  onPressed: () => c.setTab(1, gradeId: g.id),
                  child: Text(g.name, style: const TextStyle(fontWeight: FontWeight.w800)),
                ),
              ),
            );
          }).toList(),
        ),
        const SizedBox(height: 8),

        // الصف الثاني المنفصل: TOFAS + الزر الأحمر (حل حقيقي بدون تخطي)
        Column(
          children: extraGrades.map((g) {
            final sel = g.id == c.selectedGradeId;
            final isDanger = g.theme == 'danger' || g.id == 'real_fix';
            return Padding(
              padding: const EdgeInsets.only(bottom: 8),
              child: SizedBox(
                width: double.infinity,
                child: OutlinedButton(
                  style: OutlinedButton.styleFrom(
                    padding: const EdgeInsets.symmetric(vertical: 12, horizontal: 12),
                    backgroundColor: isDanger
                        ? (sel ? const Color(0xFFE11D48) : const Color(0xFFE11D48).withValues(alpha: 0.14))
                        : (sel ? cs.primary.withValues(alpha: 0.18) : null),
                    foregroundColor: isDanger ? (sel ? Colors.white : const Color(0xFFFDA4AF)) : null,
                    side: BorderSide(
                      color: isDanger
                          ? const Color(0xFFFB7185)
                          : (sel ? cs.primary : cs.onSurface.withValues(alpha: 0.2)),
                    ),
                  ),
                  onPressed: () => c.setTab(1, gradeId: g.id),
                  child: Row(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      Flexible(child: Text(g.name, textAlign: TextAlign.center, style: const TextStyle(fontWeight: FontWeight.w800))),
                      if (g.isNew) ...[const SizedBox(width: 8), PulsingBadge.newTag()],
                    ],
                  ),
                ),
              ),
            );
          }).toList(),
        ),

        const SizedBox(height: 10),
        if (activeGrade != null)
          Card(
            child: Column(
              children: activeGrade.items.map((item) {
                final unlocked = c.isCourseKeyUnlocked(item.key);
                final sel = c.selectedCourseKey == item.key;
                return ListTile(
                  selected: sel,
                  onTap: () {
                    c.selectedCourseKey = item.key;
                    c.fetchedChapters = [];
                    c.selectedChapterIds.clear();
                    setState(() {});
                  },
                  leading: Icon(sel ? Icons.radio_button_checked : Icons.radio_button_off, color: cs.primary),
                  title: Row(
                    children: [
                      Expanded(
                        child: Text(
                          item.title + (unlocked ? ' — ${widget.s.oneTimeSolve}' : ''),
                          style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 14),
                        ),
                      ),
                      if (unlocked) PulsingBadge.active(label: widget.s.activeBadge),
                    ],
                  ),
                  subtitle: Text(item.desc, style: const TextStyle(fontSize: 12)),
                );
              }).toList(),
            ),
          ),

        const SizedBox(height: 12),
        TextField(
          controller: _idCtrl,
          enabled: !_demo,
          decoration: const InputDecoration(
            labelText: 'كود الطالب / Username',
            prefixIcon: Icon(Icons.badge_outlined),
          ),
        ),
        const SizedBox(height: 10),
        TextField(
          controller: _passCtrl,
          enabled: !_demo,
          obscureText: _hidePass,
          decoration: InputDecoration(
            labelText: 'كلمة المرور',
            prefixIcon: const Icon(Icons.lock_outline),
            suffixIcon: IconButton(
              icon: Icon(_hidePass ? Icons.visibility_outlined : Icons.visibility_off_outlined),
              onPressed: () => setState(() => _hidePass = !_hidePass),
            ),
          ),
        ),

        // اختيار الفصول لمواد Qureo
        if (isQureoSelected && !_demo) ...[
          const SizedBox(height: 12),
          Card(
            child: Padding(
              padding: const EdgeInsets.all(14),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      const Text('اختيار الفصول (اختياري)', style: TextStyle(fontWeight: FontWeight.w800)),
                      OutlinedButton.icon(
                        onPressed: c.loadingChapters
                            ? null
                            : () => c.fetchChaptersForPicker(_idCtrl.text, _passCtrl.text),
                        icon: const Icon(Icons.list_alt_rounded, size: 18),
                        label: Text(c.loadingChapters ? 'جاري الجلب…' : 'جلب الفصول'),
                      ),
                    ],
                  ),
                  if (c.chapterError != null)
                    Padding(
                      padding: const EdgeInsets.only(top: 6),
                      child: Text(c.chapterError!, style: const TextStyle(color: Color(0xFFFB7185), fontSize: 12)),
                    ),
                  if (c.fetchedChapters.isNotEmpty) ...[
                    const SizedBox(height: 8),
                    Row(
                      children: [
                        TextButton(onPressed: () => c.selectAllChapters(true), child: const Text('تحديد الكل')),
                        TextButton(onPressed: () => c.selectAllChapters(false), child: const Text('إلغاء الكل')),
                        const Spacer(),
                        Text('${c.selectedChapterIds.length}/${c.fetchedChapters.length} فصل',
                            style: const TextStyle(fontSize: 12, fontWeight: FontWeight.w700)),
                      ],
                    ),
                    SizedBox(
                      height: 200,
                      child: ListView.builder(
                        itemCount: c.fetchedChapters.length,
                        itemBuilder: (_, i) {
                          final ch = c.fetchedChapters[i];
                          final idStr = ch.id.toString();
                          return CheckboxListTile(
                            dense: true,
                            value: c.selectedChapterIds.contains(idStr),
                            onChanged: (_) => c.toggleChapter(idStr),
                            title: Text('${ch.seq}. ${ch.title}', style: const TextStyle(fontSize: 13)),
                            secondary: ch.isCompleted
                                ? const Icon(Icons.check_circle, color: Color(0xFF34D399), size: 18)
                                : const Icon(Icons.radio_button_unchecked, size: 18),
                          );
                        },
                      ),
                    ),
                  ],
                ],
              ),
            ),
          ),
        ],

        const SizedBox(height: 6),
        SwitchListTile(
          value: _demo,
          onChanged: (v) => setState(() => _demo = v),
          title: const Text('وضع تجريبي', style: TextStyle(fontWeight: FontWeight.w800)),
          subtitle: const Text('محاكاة كاملة من غير حساب حقيقي'),
        ),
        const SizedBox(height: 10),
        FilledButton.icon(
          onPressed: () {
            if (!_demo && (_idCtrl.text.trim().length < 4 || _passCtrl.text.isEmpty)) {
              ScaffoldMessenger.of(context).showSnackBar(
                const SnackBar(content: Text('اكتب كود الطالب (4 أرقام على الأقل) وكلمة المرور.')),
              );
              return;
            }
            c.startSolving(studentId: _idCtrl.text, password: _passCtrl.text, demo: _demo);
          },
          icon: const Icon(Icons.play_arrow_rounded),
          label: Text(widget.s.startNow),
        ),
      ],
    );
  }
}

class AccountScreen extends StatelessWidget {
  final AppController controller;
  final AppStrings s;

  const AccountScreen({super.key, required this.controller, required this.s});

  @override
  Widget build(BuildContext context) {
    final acc = controller.account;
    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        Card(
          child: ListTile(
            leading: const Icon(Icons.verified_user_rounded),
            title: Text(acc.code, style: const TextStyle(fontWeight: FontWeight.w900)),
            subtitle: Text('${s.diamonds}: ${acc.diamonds}  •  مواد مفعّلة: ${acc.entitlements.length}'),
          ),
        ),
        const SizedBox(height: 14),
        const Text('سجل الطلبات', style: TextStyle(fontWeight: FontWeight.w900, fontSize: 16)),
        const SizedBox(height: 8),
        if (controller.orders.isEmpty)
          const Card(child: Padding(padding: EdgeInsets.all(16), child: Text('لا توجد طلبات حتى الآن.'))),
        ...controller.orders.map((o) => Card(
              child: ListTile(
                title: Text(o.packageTitle),
                subtitle: Text('#${o.orderId} • ${o.amountEgp} ج'),
                trailing: Chip(label: Text(o.status)),
              ),
            )),
      ],
    );
  }
}

void showSettingsSheet(BuildContext context, AppController controller, AppStrings s) {
  showModalBottomSheet<void>(
    context: context,
    builder: (ctx) => Padding(
      padding: const EdgeInsets.all(20),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text(s.settings, style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w900)),
          const SizedBox(height: 12),
          SegmentedButton<ThemeMode>(
            segments: [
              ButtonSegment(value: ThemeMode.dark, label: Text(s.darkMode), icon: const Icon(Icons.dark_mode)),
              ButtonSegment(value: ThemeMode.light, label: Text(s.lightMode), icon: const Icon(Icons.light_mode)),
            ],
            selected: {controller.themeMode},
            onSelectionChanged: (v) => controller.setThemeMode(v.first),
          ),
          const SizedBox(height: 12),
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: AppAccentTheme.values.map((t) {
              final p = AppThemeEngine.palettes[t]!;
              return ChoiceChip(
                selected: controller.accent == t,
                avatar: CircleAvatar(backgroundColor: p.primary, radius: 8),
                label: Text(s.isAr ? p.labelAr : p.labelEn),
                onSelected: (_) => controller.setAccent(t),
              );
            }).toList(),
          ),
          const SizedBox(height: 12),
          SegmentedButton<String>(
            segments: const [
              ButtonSegment(value: 'ar', label: Text('العربية (RTL)')),
              ButtonSegment(value: 'en', label: Text('English (LTR)')),
            ],
            selected: {controller.locale.languageCode},
            onSelectionChanged: (v) => controller.setLocale(Locale(v.first)),
          ),
        ],
      ),
    ),
  );
}
