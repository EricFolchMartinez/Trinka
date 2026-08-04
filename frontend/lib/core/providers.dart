import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'network/api_client.dart';
import 'session/session_storage.dart';

/// Se sobreescribe en `main()` con la instancia ya inicializada (ver `bootstrap.dart`):
/// `SharedPreferences.getInstance()` es async y debe resolverse antes de `runApp`.
final sharedPreferencesProvider = Provider<SharedPreferences>((ref) {
  throw UnimplementedError('sharedPreferencesProvider debe sobreescribirse en main()');
});

final apiClientProvider = Provider<ApiClient>((ref) => ApiClient());

final sessionStorageProvider = Provider<SessionStorage>((ref) {
  return SessionStorage(ref.watch(sharedPreferencesProvider));
});
