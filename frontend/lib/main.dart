import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'app.dart';
import 'core/config/app_config.dart';
import 'core/providers.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();

  // Deja constancia de contra qué backend se ha compilado esta ejecución: un
  // `--dart-define=API_BASE_URL=...` olvidado en el comando de arranque es una fuente
  // habitual de "no se ha podido conectar" que de otro modo cuesta mucho de ver.
  if (kDebugMode) {
    debugPrint('[TripChest] API_BASE_URL = ${AppConfig.apiBaseUrl}');
  }

  final sharedPreferences = await SharedPreferences.getInstance();

  runApp(
    ProviderScope(
      overrides: [sharedPreferencesProvider.overrideWithValue(sharedPreferences)],
      child: const TripChestApp(),
    ),
  );
}
