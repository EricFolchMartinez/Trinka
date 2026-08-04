import '../../../core/network/api_client.dart';
import '../../../core/session/room_session.dart';

class RoomsRepository {
  RoomsRepository(this._client);

  final ApiClient _client;

  Future<RoomSession> createRoom({
    required String name,
    required String adminDisplayName,
    required String adminPin,
  }) async {
    final json = await _client.post(
      '/rooms',
      data: {'name': name, 'admin_display_name': adminDisplayName, 'admin_pin': adminPin},
    );
    return _sessionFromCreateOrJoin(json);
  }

  Future<RoomSession> joinRoom({required String inviteCode, required String displayName}) async {
    final json = await _client.post(
      '/rooms/${inviteCode.trim().toUpperCase()}/join',
      data: {'display_name': displayName},
    );
    return _sessionFromCreateOrJoin(json);
  }

  /// Refresca el nombre de la sala por si el admin lo cambió, y valida que el token
  /// de jugador siga siendo válido (lanza [ApiException] con 401 si no).
  Future<RoomSession> refresh(RoomSession session) async {
    final json = await _client.get('/rooms/mine', token: session.playerToken);
    final room = json['room'] as Map<String, dynamic>;
    return session.copyWith(roomName: room['name'] as String, inviteCode: room['invite_code'] as String);
  }

  Future<RoomSession> adminLogin(RoomSession session, {required String adminPin}) async {
    final json = await _client.post('/rooms/${session.roomId}/admin/login', data: {'admin_pin': adminPin});
    return session.copyWith(adminToken: json['admin_token'] as String);
  }

  RoomSession _sessionFromCreateOrJoin(Map<String, dynamic> json) {
    final room = json['room'] as Map<String, dynamic>;
    final membership = json['membership'] as Map<String, dynamic>;
    return RoomSession(
      roomId: room['id'] as String,
      roomName: room['name'] as String,
      inviteCode: room['invite_code'] as String,
      membershipId: membership['id'] as String,
      displayName: membership['display_name'] as String,
      playerToken: json['player_token'] as String,
      adminToken: json['admin_token'] as String?,
    );
  }
}
