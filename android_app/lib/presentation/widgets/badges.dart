import 'package:flutter/material.dart';

class PulsingBadge extends StatefulWidget {
  final String label;
  final List<Color> gradient;
  final Color textColor;
  final Color glowColor;

  const PulsingBadge({
    super.key,
    required this.label,
    required this.gradient,
    required this.textColor,
    required this.glowColor,
  });

  factory PulsingBadge.newTag({Key? key}) => PulsingBadge(
        key: key,
        label: 'NEW',
        gradient: const [Color(0xFFFDE047), Color(0xFFF59E0B)],
        textColor: const Color(0xFF0B0A10),
        glowColor: const Color(0xFFFACC15),
      );

  factory PulsingBadge.active({Key? key, String label = 'مفعّل'}) => PulsingBadge(
        key: key,
        label: label,
        gradient: const [Color(0xFF4ADE80), Color(0xFF10B981)],
        textColor: const Color(0xFF031910),
        glowColor: const Color(0xFF10B981),
      );

  factory PulsingBadge.full({Key? key}) => PulsingBadge(
        key: key,
        label: 'FULL',
        gradient: const [Color(0xFFF43F5E), Color(0xFFBE123C)],
        textColor: Colors.white,
        glowColor: const Color(0xFFF43F5E),
      );

  @override
  State<PulsingBadge> createState() => _PulsingBadgeState();
}

class _PulsingBadgeState extends State<PulsingBadge> with SingleTickerProviderStateMixin {
  late final AnimationController _ctrl;

  @override
  void initState() {
    super.initState();
    _ctrl = AnimationController(vsync: this, duration: const Duration(milliseconds: 1600))
      ..repeat(reverse: true);
  }

  @override
  void dispose() {
    _ctrl.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return AnimatedBuilder(
      animation: _ctrl,
      builder: (_, child) {
        final t = _ctrl.value;
        return Transform.scale(
          scale: 1.0 + (t * 0.06),
          child: Container(
            padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
            decoration: BoxDecoration(
              gradient: LinearGradient(colors: widget.gradient),
              borderRadius: BorderRadius.circular(4),
              boxShadow: [
                BoxShadow(
                  color: widget.glowColor.withValues(alpha: 0.45 + (t * 0.4)),
                  blurRadius: 10 + (t * 8),
                ),
              ],
            ),
            child: child,
          ),
        );
      },
      child: Text(
        widget.label,
        style: TextStyle(
          color: widget.textColor,
          fontWeight: FontWeight.w900,
          fontSize: 10.5,
          letterSpacing: 0.8,
        ),
      ),
    );
  }
}

class SubjectIconBox extends StatelessWidget {
  final String itemId;
  final double size;

  const SubjectIconBox({super.key, required this.itemId, this.size = 40});

  @override
  Widget build(BuildContext context) {
    Color bg;
    Color fg;
    IconData icon;
    String? badgeText;

    switch (itemId) {
      case 'js':
        bg = const Color(0xFFF7DF1E);
        fg = const Color(0xFF111111);
        icon = Icons.code_rounded;
        badgeText = 'JS';
        break;
      case 'py':
        bg = const Color(0xFF0EA5E9).withValues(alpha: 0.16);
        fg = const Color(0xFF38BDF8);
        icon = Icons.terminal_rounded;
        badgeText = 'PY';
        break;
      case 'fin':
        bg = const Color(0xFF10B981).withValues(alpha: 0.16);
        fg = const Color(0xFF34D399);
        icon = Icons.account_balance_wallet_rounded;
        break;
      case 'tofas':
        bg = const Color(0xFF38BDF8).withValues(alpha: 0.16);
        fg = const Color(0xFF38BDF8);
        icon = Icons.fact_check_rounded;
        break;
      case 'real_fix':
        bg = const Color(0xFFF43F5E).withValues(alpha: 0.16);
        fg = const Color(0xFFFB7185);
        icon = Icons.bolt_rounded;
        break;
      default:
        bg = Theme.of(context).colorScheme.primary.withValues(alpha: 0.16);
        fg = Theme.of(context).colorScheme.secondary;
        icon = Icons.layers_rounded;
    }

    return Container(
      width: size,
      height: size,
      alignment: Alignment.center,
      decoration: BoxDecoration(
        color: bg,
        borderRadius: const BorderRadius.only(
          topLeft: Radius.circular(12),
          topRight: Radius.circular(4),
          bottomLeft: Radius.circular(4),
          bottomRight: Radius.circular(12),
        ),
        border: Border.all(color: fg.withValues(alpha: 0.4)),
      ),
      child: badgeText != null
          ? Text(
              badgeText,
              style: TextStyle(color: fg, fontWeight: FontWeight.w900, fontSize: size * 0.36),
            )
          : Icon(icon, color: fg, size: size * 0.55),
    );
  }
}
