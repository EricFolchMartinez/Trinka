/// Estado de una partida. Se mapea desde el `status` que devuelve la API.
enum GameStatus {
  active,
  finished;

  static GameStatus fromApi(String value) =>
      value == 'finished' ? GameStatus.finished : GameStatus.active;

  String get label => this == GameStatus.active ? 'En curso' : 'Finalizada';
}

class Game {
  const Game({
    required this.id,
    required this.roomId,
    required this.name,
    required this.timezone,
    required this.status,
    required this.createdAt,
  });

  final String id;
  final String roomId;
  final String name;
  final String timezone;
  final GameStatus status;
  final DateTime createdAt;

  factory Game.fromJson(Map<String, dynamic> json) => Game(
        id: json['id'] as String,
        roomId: json['room_id'] as String,
        name: json['name'] as String,
        timezone: json['timezone'] as String,
        status: GameStatus.fromApi(json['status'] as String),
        createdAt: DateTime.parse(json['created_at'] as String),
      );
}

class Team {
  const Team({
    required this.id,
    required this.name,
    required this.member1Id,
    required this.member2Id,
  });

  final String id;
  final String name;
  final String member1Id;
  final String member2Id;

  factory Team.fromJson(Map<String, dynamic> json) => Team(
        id: json['id'] as String,
        name: json['name'] as String,
        member1Id: json['member_1_id'] as String,
        member2Id: json['member_2_id'] as String,
      );
}

class ScoreboardEntry {
  const ScoreboardEntry({required this.id, required this.name, required this.points});

  final String id;
  final String name;
  final int points;

  factory ScoreboardEntry.fromJson(Map<String, dynamic> json) => ScoreboardEntry(
        id: json['id'] as String,
        name: json['name'] as String,
        points: json['points'] as int,
      );
}

/// Vista completa de una partida: la partida, sus equipos y los dos marcadores.
class GameDetail {
  const GameDetail({
    required this.game,
    required this.teams,
    required this.individualScoreboard,
    required this.teamScoreboard,
  });

  final Game game;
  final List<Team> teams;
  final List<ScoreboardEntry> individualScoreboard;
  final List<ScoreboardEntry> teamScoreboard;

  /// La partida necesita exactamente 2 equipos antes de poder jugar retos.
  bool get hasTeams => teams.length == 2;

  factory GameDetail.fromJson(Map<String, dynamic> json) => GameDetail(
        game: Game.fromJson(json),
        teams: (json['teams'] as List<dynamic>)
            .map((t) => Team.fromJson(t as Map<String, dynamic>))
            .toList(growable: false),
        individualScoreboard: (json['individual_scoreboard'] as List<dynamic>)
            .map((e) => ScoreboardEntry.fromJson(e as Map<String, dynamic>))
            .toList(growable: false),
        teamScoreboard: (json['team_scoreboard'] as List<dynamic>)
            .map((e) => ScoreboardEntry.fromJson(e as Map<String, dynamic>))
            .toList(growable: false),
      );
}

class RoomMember {
  const RoomMember({required this.id, required this.displayName});

  final String id;
  final String displayName;

  factory RoomMember.fromJson(Map<String, dynamic> json) => RoomMember(
        id: json['id'] as String,
        displayName: json['display_name'] as String,
      );
}
