import '../../../core/network/api_client.dart';
import '../domain/game.dart';

class GamesRepository {
  GamesRepository(this._client);

  final ApiClient _client;

  Future<List<Game>> listGames({required String roomId, required String playerToken}) async {
    final json = await _client.getList('/rooms/$roomId/games', token: playerToken);
    return json.map((g) => Game.fromJson(g as Map<String, dynamic>)).toList(growable: false);
  }

  Future<GameDetail> getGame({required String gameId, required String playerToken}) async {
    final json = await _client.get('/games/$gameId', token: playerToken);
    return GameDetail.fromJson(json);
  }

  Future<List<RoomMember>> listMembers({required String roomId, required String playerToken}) async {
    final json = await _client.getList('/rooms/$roomId/members', token: playerToken);
    return json.map((m) => RoomMember.fromJson(m as Map<String, dynamic>)).toList(growable: false);
  }

  Future<Game> createGame({
    required String roomId,
    required String adminToken,
    required String name,
    String timezone = 'Europe/Madrid',
  }) async {
    final json = await _client.post(
      '/rooms/$roomId/games',
      data: {'name': name, 'timezone': timezone},
      token: adminToken,
    );
    return Game.fromJson(json);
  }

  Future<Team> createTeam({
    required String gameId,
    required String adminToken,
    required String name,
    required String member1Id,
    required String member2Id,
  }) async {
    final json = await _client.post(
      '/games/$gameId/teams',
      data: {'name': name, 'member_1_id': member1Id, 'member_2_id': member2Id},
      token: adminToken,
    );
    return Team.fromJson(json);
  }
}
