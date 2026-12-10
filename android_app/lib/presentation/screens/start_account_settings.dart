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
  bool _demo = false;
  bool _busy = false;

  @override
  void dispose() {
    _idCtrl.dispose();
    _passCtrl.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final c = widget.controller;
    final matching = c.grades.where((g) => g.id == c.selectedGradeId).toList();
    final activeGrade = matching.isNotEmpty ? matching.first : (c.grades.isNotEmpty ? c.grades.first : null);
    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        Wrap(
          spacing: 8,
          runSpacing: 8,
          children: c.grades.map((g) {
            final selected = g.id == c.selectedGradeId;
            final isDanger = g.theme == 'danger' || g.id == 'real_fix';
            return ChoiceChip(
              selected: selected,
              selectedColor: isDanger ? const Color(0xFFE11D48) : null,
              label: Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Text(g.name),
                  if (g.isNew) ...[const SizedBox(width: 6), PulsingBadge.newTag()],
                ],
              ),
              onSelected: (_) => c.setTab(1, gradeId: g.id),
            );
          }).toList(),
        ),
        const SizedBox(height: 14),
        if (activeGrade != null)
          ...activeGrade.items.map((item) {
            final unlocked = c.isCourseKeyUnlocked(item.key);
            return RadioListTile<String>(
              value: item.key,
              groupValue: c.selectedCourseKey,
              onChanged: (v) {
                c.selectedCourseKey = v;
                setState(() {});
              },
              title: Row(
                children: [
                  Expanded(child: Text(item.title + (unlocked ? ' — ${widget.s.oneTimeSolve}' : ''))),
                  if (unlocked) PulsingBadge.active(label: widget.s.activeBadge),
                ],
              ),
              subtitle: Text(item.desc, style: const TextStyle(fontSize: 12)),
            );
          }),
        const SizedBox(height: 12),
        TextField(
          controller: _idCtrl,
          enabled: !_demo,
          decoration: const InputDecoration(labelText: 'كود الطالب / Username'),
        ),
        const SizedBox(height: 10),
        TextField(
          controller: _passCtrl,
          enabled: !_demo,
          obscureText: true,
          decoration: const InputDecoration(labelText: 'كلمة المرور'),
        ),
        SwitchListTile(
          value: _demo,
          onChanged: (v) => setState(() => _demo = v),
          title: const Text('وضع تجريبي (محاكاة)'),
        ),
        const SizedBox(height: 12),
        FilledButton(
          onPressed: _busy || c.selectedCourseKey == null
              ? null
              : () async {
                  setState(() => _busy = true);
                  try {
                    final res = await c.api.postJson('/api/v2/jobs', {
                      'course_key': c.selectedCourseKey,
                      'demo': _demo,
                      'student_id': _idCtrl.text.trim(),
                    });
                    if (mounted) {
                      ScaffoldMessenger.of(context).showSnackBar(
                        SnackBar(content: Text('بدأت العملية #${res['job_id']} (${res['mode']})')),
                      );
                    }
                    await c.refreshStore();
                  } catch (e) {
                    if (mounted) {
                      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(e.toString())));
                    }
                  } finally {
                    if (mounted) setState(() => _busy = false);
                  }
                },
          child: Text(_busy ? 'جاري البدء…' : widget.s.startNow),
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
            title: Text(acc?.code ?? 'M.Adel------', style: const TextStyle(fontWeight: FontWeight.w900)),
            subtitle: Text('${s.diamonds}: ${acc?.diamonds ?? 5}'),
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
