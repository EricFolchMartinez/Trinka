import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/providers.dart';
import '../../../../core/session/room_session.dart';
import '../../../../core/session/session_controller.dart';
import '../../../games/presentation/providers/games_providers.dart';
import '../../data/chests_repository.dart';
import '../../domain/chest.dart';

final chestsRepositoryProvider = Provider<ChestsRepository>((ref) {
  return ChestsRepository(ref.watch(apiClientProvider));
});

RoomSession _sessionFor(Ref ref, String roomId) {
  final sessions = ref.watch(sessionControllerProvider).sessions;
  for (final session in sessions) {
    if (session.roomId == roomId) return session;
  }
  throw StateError('No hay sesión guardada para la sala $roomId en este dispositivo');
}

class ChestArgs {
  const ChestArgs({required this.roomId, required this.gameId});

  final String roomId;
  final String gameId;

  @override
  bool operator ==(Object other) =>
      other is ChestArgs && other.roomId == roomId && other.gameId == gameId;

  @override
  int get hashCode => Object.hash(roomId, gameId);
}

final myChestProvider = FutureProvider.family<Chest, ChestArgs>((ref, args) async {
  final session = _sessionFor(ref, args.roomId);
  return ref
      .watch(chestsRepositoryProvider)
      .myChest(gameId: args.gameId, playerToken: session.playerToken);
});

final bonusChestProvider = FutureProvider.family<Chest, ChestArgs>((ref, args) async {
  final session = _sessionFor(ref, args.roomId);
  return ref
      .watch(chestsRepositoryProvider)
      .bonusChest(gameId: args.gameId, playerToken: session.playerToken);
});

/// Invalida los cofres de una partida: se usa tras abrir uno para que la pantalla de
/// partida refleje el nuevo estado.
void invalidateChests(WidgetRef ref, ChestArgs args) {
  ref.invalidate(myChestProvider(args));
  ref.invalidate(bonusChestProvider(args));
  ref.invalidate(gameDetailProvider(GameDetailArgs(roomId: args.roomId, gameId: args.gameId)));
}
