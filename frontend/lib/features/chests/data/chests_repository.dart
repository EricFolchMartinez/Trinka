import '../../../core/network/api_client.dart';
import '../domain/chest.dart';

class ChestsRepository {
  ChestsRepository(this._client);

  final ApiClient _client;

  Future<Chest> myChest({required String gameId, required String playerToken}) async {
    final json = await _client.get('/games/$gameId/chests/mine', token: playerToken);
    return Chest.fromJson(json);
  }

  Future<Chest> bonusChest({required String gameId, required String playerToken}) async {
    final json = await _client.get('/games/$gameId/chests/bonus', token: playerToken);
    return Chest.fromJson(json);
  }

  Future<Chest> reserve({required String chestId, required String playerToken}) async {
    final json = await _client.post('/chests/$chestId/reserve', token: playerToken);
    return Chest.fromJson(json);
  }

  Future<TapResult> tap({required String chestId, required String playerToken}) async {
    final json = await _client.post('/chests/$chestId/tap', token: playerToken);
    return TapResult.fromJson(json);
  }
}
