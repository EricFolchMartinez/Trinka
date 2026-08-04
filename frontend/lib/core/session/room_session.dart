/// Identidad de este dispositivo en una sala concreta: el token de jugador (siempre)
/// y, si quien creó/gestiona la sala es este dispositivo, también el token de admin.
///
/// TripChest no tiene una cuenta de jugador global: cada sala a la que te unes te da
/// una identidad distinta, guardada localmente para no volver a pedir nada al reabrir
/// la app. "Mis salas" es, literalmente, la lista de estas sesiones guardadas.
class RoomSession {
  const RoomSession({
    required this.roomId,
    required this.roomName,
    required this.inviteCode,
    required this.membershipId,
    required this.displayName,
    required this.playerToken,
    this.adminToken,
  });

  final String roomId;
  final String roomName;
  final String inviteCode;
  final String membershipId;
  final String displayName;
  final String playerToken;
  final String? adminToken;

  bool get isAdmin => adminToken != null;

  RoomSession copyWith({
    String? roomName,
    String? inviteCode,
    String? displayName,
    String? playerToken,
    String? adminToken,
  }) {
    return RoomSession(
      roomId: roomId,
      roomName: roomName ?? this.roomName,
      inviteCode: inviteCode ?? this.inviteCode,
      membershipId: membershipId,
      displayName: displayName ?? this.displayName,
      playerToken: playerToken ?? this.playerToken,
      adminToken: adminToken ?? this.adminToken,
    );
  }

  factory RoomSession.fromJson(Map<String, dynamic> json) => RoomSession(
        roomId: json['roomId'] as String,
        roomName: json['roomName'] as String,
        inviteCode: json['inviteCode'] as String,
        membershipId: json['membershipId'] as String,
        displayName: json['displayName'] as String,
        playerToken: json['playerToken'] as String,
        adminToken: json['adminToken'] as String?,
      );

  Map<String, dynamic> toJson() => {
        'roomId': roomId,
        'roomName': roomName,
        'inviteCode': inviteCode,
        'membershipId': membershipId,
        'displayName': displayName,
        'playerToken': playerToken,
        'adminToken': adminToken,
      };
}
