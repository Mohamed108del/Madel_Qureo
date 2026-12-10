import 'package:flutter/material.dart';
import '../../state/app_controller.dart';

class ProgressResultsScreen extends StatelessWidget {
  final AppController controller;
  const ProgressResultsScreen({super.key, required this.controller});

  String _fmtClock(int sec) {
    final m = (sec ~/ 60).toString().padLeft(2, '0');
    final s = (sec % 60).toString().padLeft(2, '0');
    return '$m:$s';
  }

  @override
  Widget build(BuildContext context) {
    final cs = Theme.of(context).colorScheme;
    final pct = controller.overallPercent;
    final running = controller.jobStatus == 'running';

    return Scaffold(
      appBar: AppBar(
        title: Text(running ? 'جاري التنفيذ…' : 'نتيجة العملية', style: const TextStyle(fontWeight: FontWeight.w900)),
        automaticallyImplyLeading: !running,
        actions: [
          Center(
            child: Padding(
              padding: const EdgeInsets.symmetric(horizontal: 14),
              child: Text(_fmtClock(controller.elapsedSeconds),
                  style: const TextStyle(fontFamily: 'monospace', fontWeight: FontWeight.w800)),
            ),
          ),
        ],
      ),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Card(
            child: Padding(
              padding: const EdgeInsets.all(18),
              child: Column(
                children: [
                  SizedBox(
                    width: 112,
                    height: 112,
                    child: Stack(
                      alignment: Alignment.center,
                      children: [
                        CircularProgressIndicator(
                          value: pct / 100.0,
                          strokeWidth: 8,
                          backgroundColor: cs.onSurface.withValues(alpha: 0.12),
                        ),
                        Text('$pct%', style: const TextStyle(fontSize: 22, fontWeight: FontWeight.w900)),
                      ],
                    ),
                  ),
                  const SizedBox(height: 12),
                  Text(controller.jobLabel, style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w900)),
                  const SizedBox(height: 4),
                  Text(
                    running
                        ? 'جاري الحل تلقائيًا…'
                        : (controller.jobStatus == 'done'
                            ? 'تم الحل بنجاح ✓'
                            : (controller.jobError ?? 'توقفت العملية')),
                    style: TextStyle(color: cs.secondary, fontWeight: FontWeight.w700),
                  ),
                  const SizedBox(height: 14),
                  if (running)
                    OutlinedButton.icon(
                      onPressed: controller.cancelJob,
                      icon: const Icon(Icons.stop_circle_outlined, color: Color(0xFFFB7185)),
                      label: const Text('إيقاف العملية', style: TextStyle(color: Color(0xFFFB7185))),
                    )
                  else
                    FilledButton.icon(
                      onPressed: controller.closeJobView,
                      icon: const Icon(Icons.refresh_rounded),
                      label: const Text('ابدأ عملية جديدة'),
                    ),
                ],
              ),
            ),
          ),
          const SizedBox(height: 12),
          ...controller.jobSteps.map((s) {
            final p = s.total > 0 ? (s.current / s.total).clamp(0.0, 1.0) : (s.status == 'done' ? 1.0 : 0.0);
            return Padding(
              padding: const EdgeInsets.only(bottom: 8),
              child: Card(
                child: Padding(
                  padding: const EdgeInsets.all(14),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        children: [
                          Expanded(child: Text(s.title, style: const TextStyle(fontWeight: FontWeight.w800))),
                          Chip(label: Text(s.platform), visualDensity: VisualDensity.compact),
                          const SizedBox(width: 6),
                          Text(s.total > 0 ? '${s.current}/${s.total}' : s.status,
                              style: const TextStyle(fontFamily: 'monospace', fontWeight: FontWeight.w800)),
                        ],
                      ),
                      const SizedBox(height: 8),
                      LinearProgressIndicator(value: p),
                      if (s.note.isNotEmpty) ...[
                        const SizedBox(height: 6),
                        Text(s.note, style: const TextStyle(fontSize: 12)),
                      ],
                    ],
                  ),
                ),
              ),
            );
          }),
          const SizedBox(height: 12),
          Container(
            padding: const EdgeInsets.all(12),
            decoration: BoxDecoration(
              color: const Color(0xFF0A080D),
              borderRadius: BorderRadius.circular(12),
              border: Border.all(color: cs.primary.withValues(alpha: 0.4)),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [
                    const Text('CONSOLE · LIVE',
                        style: TextStyle(color: Color(0xFF34D399), fontWeight: FontWeight.w900, fontSize: 11)),
                    Text('${controller.jobLogs.length} LINES',
                        style: const TextStyle(color: Colors.white54, fontSize: 11)),
                  ],
                ),
                const Divider(color: Colors.white12),
                ...controller.jobLogs.reversed.take(40).map((e) {
                  Color c = Colors.white70;
                  if (e.level == 'ok') c = const Color(0xFF34D399);
                  if (e.level == 'warn') c = const Color(0xFFFBBF24);
                  if (e.level == 'err') c = const Color(0xFFFB7185);
                  return Padding(
                    padding: const EdgeInsets.symmetric(vertical: 2),
                    child: Text(
                      '[${e.t.toStringAsFixed(1)}s] ${e.text}',
                      style: TextStyle(color: c, fontSize: 12, height: 1.4),
                    ),
                  );
                }),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
