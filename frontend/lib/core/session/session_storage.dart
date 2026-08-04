import 'dart:convert';

import 'package:shared_preferences/shared_preferences.dart';

import 'room_session.dart';

/// Persistencia local de las [RoomSession] del dispositivo. Degrada con gracia:
/// si `shared_preferences` no tiene nada guardado, simplemente no hay salas.
class SessionStorage {
  SessionStorage(this._prefs);

  final SharedPreferences _prefs;

  static const _sessionsKey = 'tripchest.room_sessions.v1';
  static const _activeRoomKey = 'tripchest.active_room_id.v1';

  List<RoomSession> loadSessions() {
    final raw = _prefs.getStringList(_sessionsKey) ?? const <String>[];
    return raw
        .map((entry) => RoomSession.fromJson(jsonDecode(entry) as Map<String, dynamic>))
        .toList(growable: false);
  }

  Future<void> saveSession(RoomSession session) async {
    final sessions = loadSessions().toList();
    final index = sessions.indexWhere((s) => s.roomId == session.roomId);
    if (index >= 0) {
      sessions[index] = session;
    } else {
      sessions.add(session);
    }
    await _persist(sessions);
  }

  Future<void> removeSession(String roomId) async {
    final sessions = loadSessions().where((s) => s.roomId != roomId).toList();
    await _persist(sessions);
    if (activeRoomId == roomId) {
      await setActiveRoomId(null);
    }
  }

  Future<void> _persist(List<RoomSession> sessions) {
    return _prefs.setStringList(
      _sessionsKey,
      sessions.map((s) => jsonEncode(s.toJson())).toList(growable: false),
    );
  }

  String? get activeRoomId => _prefs.getString(_activeRoomKey);

  Future<void> setActiveRoomId(String? roomId) {
    return roomId == null ? _prefs.remove(_activeRoomKey) : _prefs.setString(_activeRoomKey, roomId);
  }
}
