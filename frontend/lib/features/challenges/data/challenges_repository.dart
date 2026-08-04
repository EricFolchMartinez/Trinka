import '../../../core/network/api_client.dart';
import '../domain/challenge_instance.dart';

class ChallengesRepository {
  ChallengesRepository(this._client);

  final ApiClient _client;

  Future<ChallengeInstance> getInstance({
    required String instanceId,
    required String playerToken,
  }) async {
    final json = await _client.get('/challenge-instances/$instanceId', token: playerToken);
    return ChallengeInstance.fromJson(json);
  }

  Future<List<ChallengeInstance>> listForGame({
    required String gameId,
    required String playerToken,
  }) async {
    final json = await _client.getList('/games/$gameId/challenge-instances', token: playerToken);
    return json
        .map((i) => ChallengeInstance.fromJson(i as Map<String, dynamic>))
        .toList(growable: false);
  }

  /// El cuerpo depende del formato: un `outcome`, dos `duel_outcomes`, o un `ranking`.
  Future<void> proposeResult({
    required String instanceId,
    required String playerToken,
    String? outcome,
    List<String>? duelOutcomes,
    List<String>? ranking,
  }) async {
    final body = <String, Object>{};
    if (outcome != null) body['outcome'] = outcome;
    if (duelOutcomes != null) body['duel_outcomes'] = duelOutcomes;
    if (ranking != null) body['ranking'] = ranking;

    await _client.post(
      '/challenge-instances/$instanceId/propose-result',
      data: body,
      token: playerToken,
    );
  }

  Future<void> confirmResult({required String instanceId, required String playerToken}) async {
    await _client.post('/challenge-instances/$instanceId/confirm-result', token: playerToken);
  }
}
