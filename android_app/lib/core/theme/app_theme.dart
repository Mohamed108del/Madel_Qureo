import 'package:flutter/material.dart';

enum AppAccentTheme { red, violet, emerald, cyan, amber }

class AccentPalette {
  final String key;
  final String labelAr;
  final String labelEn;
  final Color primary;
  final Color hot;
  final Color deep;
  final Color acid;

  const AccentPalette({
    required this.key,
    required this.labelAr,
    required this.labelEn,
    required this.primary,
    required this.hot,
    required this.deep,
    required this.acid,
  });
}

class AppThemeEngine {
  static const Map<AppAccentTheme, AccentPalette> palettes = {
    AppAccentTheme.red: AccentPalette(
      key: 'red',
      labelAr: 'أحمر × أسود',
      labelEn: 'Red × Black',
      primary: Color(0xFFE11D48),
      hot: Color(0xFFFB7185),
      deep: Color(0xFF9F1239),
      acid: Color(0xFFFBBF24),
    ),
    AppAccentTheme.violet: AccentPalette(
      key: 'violet',
      labelAr: 'بنفسجي نيون',
      labelEn: 'Neon Violet',
      primary: Color(0xFF8B5CF6),
      hot: Color(0xFFB98CFF),
      deep: Color(0xFF5B21B6),
      acid: Color(0xFFC6FF3D),
    ),
    AppAccentTheme.emerald: AccentPalette(
      key: 'emerald',
      labelAr: 'أخضر سايبربنك',
      labelEn: 'Cyber Emerald',
      primary: Color(0xFF10B981),
      hot: Color(0xFF34D399),
      deep: Color(0xFF047857),
      acid: Color(0xFFA3E635),
    ),
    AppAccentTheme.cyan: AccentPalette(
      key: 'cyan',
      labelAr: 'أزرق كهربائي',
      labelEn: 'Electric Cyan',
      primary: Color(0xFF0EA5E9),
      hot: Color(0xFF38BDF8),
      deep: Color(0xFF0369A1),
      acid: Color(0xFF22D3EE),
    ),
    AppAccentTheme.amber: AccentPalette(
      key: 'amber',
      labelAr: 'ذهبي كهرماني',
      labelEn: 'Amber Gold',
      primary: Color(0xFFF59E0B),
      hot: Color(0xFFFBBF24),
      deep: Color(0xFFB45309),
      acid: Color(0xFFFDE047),
    ),
  };

  static AppAccentTheme fromKey(String? key) {
    return AppAccentTheme.values.firstWhere(
      (e) => palettes[e]!.key == key,
      orElse: () => AppAccentTheme.red,
    );
  }

  static ThemeData build(AppAccentTheme accent, Brightness brightness) {
    final p = palettes[accent]!;
    final isDark = brightness == Brightness.dark;

    final colorScheme = ColorScheme(
      brightness: brightness,
      primary: p.primary,
      onPrimary: Colors.white,
      secondary: p.hot,
      onSecondary: isDark ? const Color(0xFF08070A) : Colors.white,
      error: const Color(0xFFFB7185),
      onError: Colors.white,
      surface: isDark ? const Color(0xFF0E0B10) : const Color(0xFFFFFFFF),
      onSurface: isDark ? const Color(0xFFF5F0F2) : const Color(0xFF141118),
    );

    return ThemeData(
      useMaterial3: true,
      brightness: brightness,
      colorScheme: colorScheme,
      scaffoldBackgroundColor: isDark ? const Color(0xFF050507) : const Color(0xFFF5F4F6),
      appBarTheme: AppBarTheme(
        backgroundColor: isDark ? const Color(0xFF0A080D) : Colors.white,
        foregroundColor: colorScheme.onSurface,
        elevation: 0,
        centerTitle: false,
      ),
      cardTheme: CardThemeData(
        color: isDark ? const Color(0xFF110C11) : Colors.white,
        elevation: 0,
        shape: RoundedRectangleBorder(
          borderRadius: const BorderRadius.only(
            topLeft: Radius.circular(20),
            topRight: Radius.circular(6),
            bottomLeft: Radius.circular(6),
            bottomRight: Radius.circular(20),
          ),
          side: BorderSide(
            color: isDark ? const Color(0xFF2D1E25) : const Color(0xFFD6D1DC),
          ),
        ),
      ),
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        fillColor: isDark ? const Color(0xFF08070A) : const Color(0xFFF3F1F6),
        border: OutlineInputBorder(
          borderRadius: BorderRadius.circular(10),
          borderSide: BorderSide(
            color: isDark ? const Color(0xFF2D1E25) : const Color(0xFFCDC8D4),
          ),
        ),
        focusedBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(10),
          borderSide: BorderSide(color: p.primary, width: 1.6),
        ),
      ),
      filledButtonTheme: FilledButtonThemeData(
        style: FilledButton.styleFrom(
          backgroundColor: p.primary,
          foregroundColor: Colors.white,
          minimumSize: const Size(0, 46),
          shape: const RoundedRectangleBorder(
            borderRadius: BorderRadius.only(
              topLeft: Radius.circular(14),
              topRight: Radius.circular(4),
              bottomLeft: Radius.circular(4),
              bottomRight: Radius.circular(14),
            ),
          ),
          textStyle: const TextStyle(fontWeight: FontWeight.w800, fontSize: 14.5),
        ),
      ),
    );
  }
}
