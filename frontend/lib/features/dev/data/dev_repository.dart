import '../../../core/network/api_client.dart';
import '../domain/dev_scenario.dart';

class DevRepository {
  DevRepository(this._client);

  final ApiClient _client;

  Future<DevScenario> seedScenario({String? roomName, String? gameName}) async {
    final json = await _client.post('/dev/seed', data: {
      if (roomName != null && roomName.isNotEmpty) 'room_name': roomName,
      if (gameName != null && gameName.isNotEmpty) 'game_name': gameName,
    });
    return DevScenario.fromJson(json);
  }
}
