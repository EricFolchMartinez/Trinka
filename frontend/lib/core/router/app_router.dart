import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../features/rooms/presentation/screens/create_room_screen.dart';
import '../../features/rooms/presentation/screens/join_room_screen.dart';
import '../../features/rooms/presentation/screens/my_rooms_screen.dart';
import '../../features/rooms/presentation/screens/room_home_screen.dart';
import '../../features/rooms/presentation/screens/welcome_screen.dart';
import '../session/session_controller.dart';

final goRouterProvider = Provider<GoRouter>((ref) {
  return GoRouter(
    initialLocation: '/',
    routes: [
      GoRoute(
        path: '/',
        builder: (context, state) => const WelcomeScreen(),
        redirect: (context, state) {
          final hasSessions = ref.read(sessionControllerProvider).sessions.isNotEmpty;
          return hasSessions ? '/rooms' : null;
        },
      ),
      GoRoute(
        path: '/rooms',
        builder: (context, state) => const MyRoomsScreen(),
        routes: [
          GoRoute(path: 'create', builder: (context, state) => const CreateRoomScreen()),
          GoRoute(
            path: 'join',
            builder: (context, state) =>
                JoinRoomScreen(initialInviteCode: state.uri.queryParameters['code']),
          ),
          GoRoute(
            path: ':roomId',
            builder: (context, state) => RoomHomeScreen(roomId: state.pathParameters['roomId']!),
          ),
        ],
      ),
    ],
    errorBuilder: (context, state) => Scaffold(
      appBar: AppBar(title: const Text('Página no encontrada')),
      body: Center(child: Text('No existe la ruta ${state.uri}')),
    ),
  );
});
