import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../providers.dart';
import 'room_session.dart';
import 'session_storage.dart';

class SessionState {
  const SessionState({required this.sessions, required this.activeRoomId});

  final List<RoomSession> sessions;
  final String? activeRoomId;

  RoomSession? get activeSession {
    final id = activeRoomId;
    if (id == null) return null;
    for (final session in sessions) {
      if (session.roomId == id) return session;
    }
    return null;
  }

  static const empty = SessionState(sessions: [], activeRoomId: null);
}

/// Mantiene en memoria (reactivo para la UI) el estado ya persistido por
/// [SessionStorage]: la lista de salas del dispositivo y cuál está activa.
class SessionController extends Notifier<SessionState> {
  late final SessionStorage _storage;

  @override
  SessionState build() {
    _storage = ref.watch(sessionStorageProvider);
    return SessionState(sessions: _storage.loadSessions(), activeRoomId: _storage.activeRoomId);
  }

  Future<void> addOrUpdateSession(RoomSession session, {bool makeActive = true}) async {
    await _storage.saveSession(session);
    if (makeActive) {
      await _storage.setActiveRoomId(session.roomId);
    }
    state = SessionState(
      sessions: _storage.loadSessions(),
      activeRoomId: makeActive ? session.roomId : state.activeRoomId,
    );
  }

  Future<void> setActive(String roomId) async {
    await _storage.setActiveRoomId(roomId);
    state = SessionState(sessions: state.sessions, activeRoomId: roomId);
  }

  Future<void> removeSession(String roomId) async {
    await _storage.removeSession(roomId);
    state = SessionState(sessions: _storage.loadSessions(), activeRoomId: _storage.activeRoomId);
  }
}

final sessionControllerProvider = NotifierProvider<SessionController, SessionState>(SessionController.new);
