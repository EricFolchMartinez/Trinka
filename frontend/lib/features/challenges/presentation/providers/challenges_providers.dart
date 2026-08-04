import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/providers.dart';
import '../../../../core/session/room_session.dart';
import '../../../../core/session/session_controller.dart';
import '../../../games/presentation/providers/games_providers.dart';
import '../../data/challenges_repository.dart';
import '../../domain/challenge_instance.dart';

final challengesRepositoryProvider = Provider<ChallengesRepository>((ref) {
  return ChallengesRepository(ref.watch(apiClientProvider));
});

RoomSession _sessionFor(Ref ref, String roomId) {
  final sessions = ref.watch(sessionControllerProvider).sessions;
  for (final session in sessions) {
    if (session.roomId == roomId) return session;
  }
  throw StateError('No hay sesión guardada para la sala $roomId en este dispositivo');
}

class InstanceArgs {
  const InstanceArgs({required this.roomId, required this.instanceId});

  final String roomId;
  final String instanceId;

  @override
  bool operator ==(Object other) =>
      other is InstanceArgs && other.roomId == roomId && other.instanceId == instanceId;

  @override
  int get hashCode => Object.hash(roomId, instanceId);
}

final challengeInstanceProvider =
    FutureProvider.family<ChallengeInstance, InstanceArgs>((ref, args) async {
  final session = _sessionFor(ref, args.roomId);
  return ref
      .watch(challengesRepositoryProvider)
      .getInstance(instanceId: args.instanceId, playerToken: session.playerToken);
});

final gameChallengeInstancesProvider =
    FutureProvider.family<List<ChallengeInstance>, GameDetailArgs>((ref, args) async {
  final session = _sessionFor(ref, args.roomId);
  return ref
      .watch(challengesRepositoryProvider)
      .listForGame(gameId: args.gameId, playerToken: session.playerToken);
});

/// Acciones sobre un reto jugado. Tras cada una se invalidan el reto y la partida, para
/// que el marcador se refresque en cuanto se confirma un resultado.
class ChallengeResultController extends AsyncNotifier<void> {
  @override
  void build() {}

  Future<bool> propose({
    required String roomId,
    required String instanceId,
    required String gameId,
    String? outcome,
    List<String>? duelOutcomes,
    List<String>? ranking,
  }) async {
    state = const AsyncLoading();
    final result = await AsyncValue.guard(() async {
      final session = _sessionFor(ref, roomId);
      await ref.read(challengesRepositoryProvider).proposeResult(
            instanceId: instanceId,
            playerToken: session.playerToken,
            outcome: outcome,
            duelOutcomes: duelOutcomes,
            ranking: ranking,
          );
      _invalidate(roomId, instanceId, gameId);
    });
    state = result;
    return !result.hasError;
  }

  Future<bool> confirm({
    required String roomId,
    required String instanceId,
    required String gameId,
  }) async {
    state = const AsyncLoading();
    final result = await AsyncValue.guard(() async {
      final session = _sessionFor(ref, roomId);
      await ref
          .read(challengesRepositoryProvider)
          .confirmResult(instanceId: instanceId, playerToken: session.playerToken);
      _invalidate(roomId, instanceId, gameId);
    });
    state = result;
    return !result.hasError;
  }

  void _invalidate(String roomId, String instanceId, String gameId) {
    ref.invalidate(challengeInstanceProvider(InstanceArgs(roomId: roomId, instanceId: instanceId)));
    final gameArgs = GameDetailArgs(roomId: roomId, gameId: gameId);
    ref.invalidate(gameDetailProvider(gameArgs));
    ref.invalidate(gameChallengeInstancesProvider(gameArgs));
  }
}

final challengeResultControllerProvider =
    AsyncNotifierProvider<ChallengeResultController, void>(ChallengeResultController.new);
