import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'core/l10n/app_strings.dart';
import 'core/theme/app_theme.dart';
import 'presentation/screens/home_screen.dart';
import 'presentation/screens/progress_results_screen.dart';
import 'presentation/screens/start_account_settings.dart';
import 'presentation/screens/store_screen.dart';
import 'state/app_controller.dart';

void main() {
  WidgetsFlutterBinding.ensureInitialized();
  runApp(const MAdelApp());
}

class MAdelApp extends StatefulWidget {
  const MAdelApp({super.key});

  @override
  State<MAdelApp> createState() => _MAdelAppState();
}

class _MAdelAppState extends State<MAdelApp> {
  final AppController _ctrl = AppController();

  @override
  void initState() {
    super.initState();
    _ctrl.bootstrap();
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
      builder: (_, __) {
        final s = AppStrings(_ctrl.locale.languageCode == 'ar');
        return MaterialApp(
          debugShowCheckedModeBanner: false,
          title: s.appName,
          locale: _ctrl.locale,
          supportedLocales: const [Locale('ar'), Locale('en')],
          localizationsDelegates: const [
            GlobalMaterialLocalizations.delegate,
            GlobalWidgetsLocalizations.delegate,
            GlobalCupertinoLocalizations.delegate,
          ],
          themeMode: _ctrl.themeMode,
          theme: AppThemeEngine.build(_ctrl.accent, Brightness.light),
          darkTheme: AppThemeEngine.build(_ctrl.accent, Brightness.dark),
          home: _ctrl.jobActive
              ? ProgressResultsScreen(controller: _ctrl)
              : Scaffold(
                  appBar: AppBar(
                    title: Text(s.appName, style: const TextStyle(fontWeight: FontWeight.w900)),
                    actions: [
                      TextButton.icon(
                        onPressed: () => _ctrl.setTab(2),
                        icon: const Icon(Icons.diamond_rounded, color: Color(0xFF38BDF8), size: 18),
                        label: Text('${_ctrl.account.diamonds}'),
                      ),
                      IconButton(
                        icon: const Icon(Icons.settings_rounded),
                        onPressed: () => showSettingsSheet(context, _ctrl, s),
                      ),
                    ],
                  ),
                  body: IndexedStack(
                    index: _ctrl.currentTab,
                    children: [
                      HomeScreen(controller: _ctrl, s: s),
                      StartScreen(controller: _ctrl, s: s),
                      StoreScreen(controller: _ctrl, s: s),
                      AccountScreen(controller: _ctrl, s: s),
                    ],
                  ),
                  bottomNavigationBar: NavigationBar(
                    selectedIndex: _ctrl.currentTab,
                    onDestinationSelected: (i) => _ctrl.setTab(i),
                    destinations: [
                      NavigationDestination(icon: const Icon(Icons.home_rounded), label: s.navHome),
                      NavigationDestination(icon: const Icon(Icons.play_circle_fill_rounded), label: s.navStart),
                      NavigationDestination(icon: const Icon(Icons.storefront_rounded), label: s.navStore),
                      NavigationDestination(icon: const Icon(Icons.person_rounded), label: s.navAccount),
                    ],
                  ),
                ),
        );
      },
    );
  }
}
