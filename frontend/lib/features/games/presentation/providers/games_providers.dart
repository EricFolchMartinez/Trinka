import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/providers.dart';
import '../../../../core/session/room_session.dart';
import '../../../../core/session/session_controller.dart';
import '../../data/games_repository.dart';
import '../../domain/game.dart';

final gamesRepositoryProvider = Provider<GamesRepository>((ref) {
  return GamesRepository(ref.watch(apiClientProvider));
});

/// Sesión guardada para una sala concreta. Es la fuente del token con el que se
/// autentican todas las llamadas de esa sala.
RoomSession _sessionFor(Ref ref, String roomId) {
  final sessions = ref.watch(sessionControllerProvider).sessions;
  for (final session in sessions) {
    if (session.roomId == roomId) return session;
  }
  throw StateError('No hay sesión guardada para la sala $roomId en este dispositivo');
}

final roomGamesProvider = FutureProvider.family<List<Game>, String>((ref, roomId) async {
  final session = _sessionFor(ref, roomId);
  return ref.watch(gamesRepositoryProvider).listGames(roomId: roomId, playerToken: session.playerToken);
});

final roomMembersProvider = FutureProvider.family<List<RoomMember>, String>((ref, roomId) async {
  final session = _sessionFor(ref, roomId);
  return ref.watch(gamesRepositoryProvider).listMembers(roomId: roomId, playerToken: session.playerToken);
});

class GameDetailArgs {
  const GameDetailArgs({required this.roomId, required this.gameId});

  final String roomId;
  final String gameId;

  @override
  bool operator ==(Object other) =>
      other is GameDetailArgs && other.roomId == roomId && other.gameId == gameId;

  @override
  int get hashCode => Object.hash(roomId, gameId);
}

final gameDetailProvider = FutureProvider.family<GameDetail, GameDetailArgs>((ref, args) async {
  final session = _sessionFor(ref, args.roomId);
  return ref
      .watch(gamesRepositoryProvider)
      .getGame(gameId: args.gameId, playerToken: session.playerToken);
});

/// Acciones de admin. Se exponen como AsyncValue para que las pantallas puedan
/// mostrar loading/error sin gestionar ese estado a mano.
class CreateGameController extends AsyncNotifier<Game?> {
  @override
  Game? build() => null;

  Future<void> submit({required String roomId, required String name}) async {
    state = const AsyncLoading();
    state = await AsyncValue.guard(() async {
      final session = _sessionFor(ref, roomId);
      final adminToken = session.adminToken;
      if (adminToken == null) {
        throw StateError('Solo el admin de la sala puede crear partidas');
      }
      final game = await ref
          .read(gamesRepositoryProvider)
          .createGame(roomId: roomId, adminToken: adminToken, name: name);
      ref.invalidate(roomGamesProvider(roomId));
      return game;
    });
  }
}

final createGameControllerProvider = AsyncNotifierProvider<CreateGameController, Game?>(
  CreateGameController.new,
);

class CreateTeamsController extends AsyncNotifier<bool> {
  @override
  bool build() => false;

  /// Crea los 2 equipos de una partida en una sola acción: pedirlos por separado
  /// dejaría la partida en un estado intermedio (1 equipo) en el que no se puede jugar.
  Future<void> submit({
    required String roomId,
    required String gameId,
    required String teamAName,
    required String teamAMember1,
    required String teamAMember2,
    required String teamBName,
    required String teamBMember1,
    required String teamBMember2,
  }) async {
    state = const AsyncLoading();
    state = await AsyncValue.guard(() async {
      final session = _sessionFor(ref, roomId);
      final adminToken = session.adminToken;
      if (adminToken == null) {
        throw StateError('Solo el admin de la sala puede configurar los equipos');
      }
      final repo = ref.read(gamesRepositoryProvider);
      await repo.createTeam(
        gameId: gameId,
        adminToken: adminToken,
        name: teamAName,
        member1Id: teamAMember1,
        member2Id: teamAMember2,
      );
      await repo.createTeam(
        gameId: gameId,
        adminToken: adminToken,
        name: teamBName,
        member1Id: teamBMember1,
        member2Id: teamBMember2,
      );
      ref.invalidate(gameDetailProvider(GameDetailArgs(roomId: roomId, gameId: gameId)));
      return true;
    });
  }
}

final createTeamsControllerProvider = AsyncNotifierProvider<CreateTeamsController, bool>(
  CreateTeamsController.new,
);
