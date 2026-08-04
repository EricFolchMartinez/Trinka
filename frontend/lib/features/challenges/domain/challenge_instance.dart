import '../../chests/domain/chest.dart';

/// Formato con el que se ha resuelto un reto. Determina qué resultado hay que reportar.
enum MatchFormat {
  equipo('equipo', 'Por equipos'),
  unoVsUno('1v1', '1 contra 1 (doble duelo)'),
  dosVsDos('2v2', '2 contra 2'),
  todosContraTodos('ffa', 'Todos contra todos');

  const MatchFormat(this.apiValue, this.label);

  final String apiValue;
  final String label;

  static MatchFormat fromApi(String value) =>
      MatchFormat.values.firstWhere((f) => f.apiValue == value, orElse: () => MatchFormat.equipo);

  /// Los formatos de dos bandos se reportan con un único ganador/empate; el de duelos
  /// con dos resultados; y el de todos contra todos con un ranking.
  bool get isTwoSided => this == MatchFormat.equipo || this == MatchFormat.dosVsDos;
}

enum ChallengeInstanceStatus {
  pendienteResultado('pendiente_resultado'),
  pendienteConfirmacion('pendiente_confirmacion'),
  confirmado('confirmado');

  const ChallengeInstanceStatus(this.apiValue);
  final String apiValue;

  static ChallengeInstanceStatus fromApi(String value) => ChallengeInstanceStatus.values
      .firstWhere((s) => s.apiValue == value, orElse: () => ChallengeInstanceStatus.pendienteResultado);
}

class ChallengeParticipant {
  const ChallengeParticipant({
    required this.playerId,
    required this.playerName,
    required this.teamId,
    required this.teamName,
    required this.side,
  });

  final String playerId;
  final String playerName;
  final String teamId;
  final String teamName;
  final String? side;

  factory ChallengeParticipant.fromJson(Map<String, dynamic> json) => ChallengeParticipant(
        playerId: json['player_id'] as String,
        playerName: json['player_name'] as String,
        teamId: json['team_id'] as String,
        teamName: json['team_name'] as String,
        side: json['side'] as String?,
      );
}

class ChallengeInstance {
  const ChallengeInstance({
    required this.id,
    required this.gameId,
    required this.resolvedFormat,
    required this.status,
    required this.challengeTitle,
    required this.challengeDescription,
    required this.rarity,
    required this.pot,
    required this.participants,
    required this.result,
    required this.pointsAwarded,
    required this.proposedBy,
    required this.proposedByName,
    required this.confirmedByName,
  });

  final String id;
  final String gameId;
  final MatchFormat resolvedFormat;
  final ChallengeInstanceStatus status;
  final String challengeTitle;
  final String? challengeDescription;
  final Rarity rarity;
  final int pot;
  final List<ChallengeParticipant> participants;
  final Map<String, dynamic>? result;
  final Map<String, dynamic>? pointsAwarded;
  final String? proposedBy;
  final String? proposedByName;
  final String? confirmedByName;

  bool get isPending => status == ChallengeInstanceStatus.pendienteResultado;
  bool get awaitsConfirmation => status == ChallengeInstanceStatus.pendienteConfirmacion;
  bool get isConfirmed => status == ChallengeInstanceStatus.confirmado;

  List<ChallengeParticipant> sideMembers(String side) =>
      participants.where((p) => p.side == side).toList(growable: false);

  /// Nombre del bando, tomado del equipo de sus miembros. En 2 contra 2 los bandos son
  /// aleatorios y pueden mezclar parejas, así que se listan los nombres de los jugadores.
  String sideLabel(String side) {
    final members = sideMembers(side);
    if (members.isEmpty) return side;
    final teams = members.map((m) => m.teamName).toSet();
    if (teams.length == 1) return teams.first;
    return members.map((m) => m.playerName).join(' y ');
  }

  /// Quien propuso no puede confirmar su propio resultado.
  bool canConfirm(String myMembershipId) => awaitsConfirmation && proposedBy != myMembershipId;

  factory ChallengeInstance.fromJson(Map<String, dynamic> json) => ChallengeInstance(
        id: json['id'] as String,
        gameId: json['game_id'] as String,
        resolvedFormat: MatchFormat.fromApi(json['resolved_format'] as String),
        status: ChallengeInstanceStatus.fromApi(json['status'] as String),
        challengeTitle: json['challenge_title'] as String,
        challengeDescription: json['challenge_description'] as String?,
        rarity: Rarity.fromApi(json['challenge_rarity'] as String),
        pot: json['pot'] as int,
        participants: (json['participants'] as List<dynamic>)
            .map((p) => ChallengeParticipant.fromJson(p as Map<String, dynamic>))
            .toList(growable: false),
        result: json['result'] as Map<String, dynamic>?,
        pointsAwarded: json['points_awarded'] as Map<String, dynamic>?,
        proposedBy: json['proposed_by'] as String?,
        proposedByName: json['proposed_by_name'] as String?,
        confirmedByName: json['confirmed_by_name'] as String?,
      );
}
