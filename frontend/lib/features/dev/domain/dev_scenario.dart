import '../../../core/session/room_session.dart';

class DevPlayer {
  const DevPlayer({
    required this.membershipId,
    required this.displayName,
    required this.isAdmin,
    required this.playerToken,
    this.adminToken,
  });

  final String membershipId;
  final String displayName;
  final bool isAdmin;
  final String playerToken;
  final String? adminToken;

  factory DevPlayer.fromJson(Map<String, dynamic> json) => DevPlayer(
        membershipId: json['membership_id'] as String,
        displayName: json['display_name'] as String,
        isAdmin: json['is_admin'] as bool,
        playerToken: json['player_token'] as String,
        adminToken: json['admin_token'] as String?,
      );

  Map<String, dynamic> toJson() => {
        'membership_id': membershipId,
        'display_name': displayName,
        'is_admin': isAdmin,
        'player_token': playerToken,
        'admin_token': adminToken,
      };
}

class DevScenario {
  const DevScenario({
    required this.roomId,
    required this.roomName,
    required this.inviteCode,
    required this.adminPin,
    required this.gameId,
    required this.gameName,
    required this.players,
  });

  final String roomId;
  final String roomName;
  final String inviteCode;
  final String adminPin;
  final String gameId;
  final String gameName;
  final List<DevPlayer> players;

  factory DevScenario.fromJson(Map<String, dynamic> json) => DevScenario(
        roomId: json['room_id'] as String,
        roomName: json['room_name'] as String,
        inviteCode: json['invite_code'] as String,
        adminPin: json['admin_pin'] as String,
        gameId: json['game_id'] as String,
        gameName: json['game_name'] as String,
        players: (json['players'] as List<dynamic>)
            .map((p) => DevPlayer.fromJson(p as Map<String, dynamic>))
            .toList(growable: false),
      );

  Map<String, dynamic> toJson() => {
        'room_id': roomId,
        'room_name': roomName,
        'invite_code': inviteCode,
        'admin_pin': adminPin,
        'game_id': gameId,
        'game_name': gameName,
        'players': players.map((p) => p.toJson()).toList(growable: false),
      };

  /// Convierte a la misma [RoomSession] que produciría el flujo normal de la app, para
  /// que a partir de aquí todo funcione exactamente igual que si te hubieras unido a mano.
  RoomSession sessionFor(DevPlayer player) => RoomSession(
        roomId: roomId,
        roomName: roomName,
        inviteCode: inviteCode,
        membershipId: player.membershipId,
        displayName: player.displayName,
        playerToken: player.playerToken,
        adminToken: player.adminToken,
      );
}
