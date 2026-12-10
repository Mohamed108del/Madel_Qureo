class AppConfig {
  /// Configure via `--dart-define=API_BASE_URL=https://api.example.com`
  static const String apiBaseUrl = String.fromEnvironment(
    'API_BASE_URL',
    defaultValue: 'http://10.0.2.2:8090',
  );

  static const String vodafoneCashNumber = '01026672074';
  static const String supportWhatsappUrl = 'https://wa.me/201020118437';
  static const String supportEmail = 'mohamed0155for@gmail.com';
  static const String developerWebUrl = 'https://profile-moo.mohamed0155for.workers.dev/';
}
