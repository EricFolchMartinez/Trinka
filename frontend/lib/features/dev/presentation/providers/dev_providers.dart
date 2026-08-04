import 'dart:convert';

import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/providers.dart';
import '../../../../core/session/session_controller.dart';
import '../../data/dev_repository.dart';
import '../../domain/dev_scenario.dart';

final devRepositoryProvider = Provider<DevRepository>((ref) {
  return DevRepository(ref.watch(apiClientProvider));
});

const _lastScenarioKey = 'tripchest.dev.last_scenario.v1';

/// Recuerda el último escenario creado para poder saltar entre los 4 jugadores sin
/// tener que sembrar uno nuevo cada vez.
class DevScenarioController extends AsyncNotifier<DevScenario?> {
  @override
  Future<DevScenario?> build() async {
    final prefs = ref.watch(sharedPreferencesProvider);
    final raw = prefs.getString(_lastScenarioKey);
    if (raw == null) return null;
    return DevScenario.fromJson(jsonDecode(raw) as Map<String, dynamic>);
  }

  Future<void> seed({String? roomName, String? gameName}) async {
    state = const AsyncLoading();
    state = await AsyncValue.guard(() async {
      final scenario = await ref
          .read(devRepositoryProvider)
          .seedScenario(roomName: roomName, gameName: gameName);
      await ref
          .read(sharedPreferencesProvider)
          .setString(_lastScenarioKey, jsonEncode(scenario.toJson()));
      return scenario;
    });
  }

  /// Entra como uno de los jugadores del escenario guardando su sesión igual que haría
  /// el flujo normal de unirse a una sala.
  Future<void> becomePlayer(DevScenario scenario, DevPlayer player) async {
    await ref
        .read(sessionControllerProvider.notifier)
        .addOrUpdateSession(scenario.sessionFor(player));
  }
}

final devScenarioControllerProvider =
    AsyncNotifierProvider<DevScenarioController, DevScenario?>(DevScenarioController.new);
