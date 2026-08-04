import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/providers.dart';
import '../../../../core/session/room_session.dart';
import '../../../../core/session/session_controller.dart';
import '../../data/rooms_repository.dart';

final roomsRepositoryProvider = Provider<RoomsRepository>((ref) {
  return RoomsRepository(ref.watch(apiClientProvider));
});

/// Controlador de la acción "crear sala": expone el resultado como
/// `AsyncValue<RoomSession?>` para que la pantalla pueda reaccionar a
/// loading/error/éxito sin gestionar ese estado a mano.
class CreateRoomController extends AsyncNotifier<RoomSession?> {
  @override
  RoomSession? build() => null;

  Future<void> submit({
    required String roomName,
    required String adminDisplayName,
    required String adminPin,
  }) async {
    state = const AsyncLoading();
    state = await AsyncValue.guard(() async {
      final session = await ref.read(roomsRepositoryProvider).createRoom(
            name: roomName,
            adminDisplayName: adminDisplayName,
            adminPin: adminPin,
          );
      await ref.read(sessionControllerProvider.notifier).addOrUpdateSession(session);
      return session;
    });
  }
}

class JoinRoomController extends AsyncNotifier<RoomSession?> {
  @override
  RoomSession? build() => null;

  Future<void> submit({required String inviteCode, required String displayName}) async {
    state = const AsyncLoading();
    state = await AsyncValue.guard(() async {
      final session = await ref.read(roomsRepositoryProvider).joinRoom(
            inviteCode: inviteCode,
            displayName: displayName,
          );
      await ref.read(sessionControllerProvider.notifier).addOrUpdateSession(session);
      return session;
    });
  }
}

final createRoomControllerProvider = AsyncNotifierProvider<CreateRoomController, RoomSession?>(
  CreateRoomController.new,
);

final joinRoomControllerProvider = AsyncNotifierProvider<JoinRoomController, RoomSession?>(
  JoinRoomController.new,
);
