import 'package:flutter/material.dart';
import '../../core/l10n/app_strings.dart';
import '../../state/app_controller.dart';
import '../widgets/badges.dart';

class HomeScreen extends StatelessWidget {
  final AppController controller;
  final AppStrings s;

  const HomeScreen({super.key, required this.controller, required this.s});

  @override
  Widget build(BuildContext context) {
    final cs = Theme.of(context).colorScheme;
    return RefreshIndicator(
      onRefresh: () => Future.wait([controller.refreshCatalog(), controller.refreshStore()]),
      child: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Container(
            padding: const EdgeInsets.all(20),
            decoration: BoxDecoration(
              borderRadius: const BorderRadius.only(
                topLeft: Radius.circular(24),
                topRight: Radius.circular(6),
                bottomLeft: Radius.circular(6),
                bottomRight: Radius.circular(24),
              ),
              border: Border.all(color: cs.primary.withValues(alpha: 0.45)),
              gradient: LinearGradient(
                begin: Alignment.topRight,
                end: Alignment.bottomLeft,
                colors: [cs.primary.withValues(alpha: 0.22), cs.surface],
              ),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text('// M.ADEL NATIVE', style: TextStyle(color: cs.secondary, fontWeight: FontWeight.w800, fontSize: 12)),
                const SizedBox(height: 8),
                Text(s.heroTitle, style: const TextStyle(fontSize: 26, fontWeight: FontWeight.w900, height: 1.2)),
                Text(s.heroAccent, style: TextStyle(fontSize: 24, fontWeight: FontWeight.w900, color: cs.primary)),
                const SizedBox(height: 10),
                Text(s.heroLead, style: TextStyle(color: cs.onSurface.withValues(alpha: 0.78), height: 1.5)),
                const SizedBox(height: 16),
                FilledButton.icon(
                  onPressed: () => controller.setTab(1),
                  icon: const Icon(Icons.play_arrow_rounded),
                  label: Text(s.startNow),
                ),
              ],
            ),
          ),
          const SizedBox(height: 22),
          Text(s.pickGrade, style: const TextStyle(fontSize: 19, fontWeight: FontWeight.w900)),
          const SizedBox(height: 12),
          ...controller.grades.map((g) {
            final isDanger = g.theme == 'danger' || g.id == 'real_fix';
            final courses = g.items.where((i) => i.kind == 'course').toList();
            return Padding(
              padding: const EdgeInsets.only(bottom: 12),
              child: InkWell(
                onTap: () => controller.setTab(1, gradeId: g.id),
                borderRadius: BorderRadius.circular(18),
                child: Card(
                  shape: RoundedRectangleBorder(
                    borderRadius: const BorderRadius.only(
                      topLeft: Radius.circular(20),
                      topRight: Radius.circular(6),
                      bottomLeft: Radius.circular(6),
                      bottomRight: Radius.circular(20),
                    ),
                    side: BorderSide(
                      color: isDanger
                          ? const Color(0xFFF43F5E).withValues(alpha: 0.65)
                          : cs.primary.withValues(alpha: 0.3),
                    ),
                  ),
                  child: Padding(
                    padding: const EdgeInsets.all(16),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Row(
                          children: [
                            SubjectIconBox(itemId: isDanger ? 'real_fix' : (g.isNew ? 'tofas' : 'js')),
                            const SizedBox(width: 12),
                            Expanded(
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Text(g.name, style: const TextStyle(fontWeight: FontWeight.w900, fontSize: 15.5)),
                                  Text(g.tag, style: TextStyle(fontSize: 12, color: cs.onSurface.withValues(alpha: 0.65))),
                                ],
                              ),
                            ),
                            if (g.isNew) PulsingBadge.newTag(),
                            if (isDanger) PulsingBadge.full(),
                          ],
                        ),
                        const SizedBox(height: 10),
                        Wrap(
                          spacing: 6,
                          runSpacing: 6,
                          children: courses
                              .map((c) => Chip(
                                    label: Text(c.title, style: const TextStyle(fontSize: 11.5)),
                                    visualDensity: VisualDensity.compact,
                                  ))
                              .toList(),
                        ),
                      ],
                    ),
                  ),
                ),
              ),
            );
          }),
        ],
      ),
    );
  }
}
