import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../features/challenges/presentation/screens/challenge_instance_screen.dart';
import '../../features/chests/domain/chest.dart';
import '../../features/chests/presentation/screens/open_chest_screen.dart';
import '../../features/dev/presentation/screens/dev_screen.dart';
import '../../features/games/presentation/screens/create_game_screen.dart';
import '../../features/games/presentation/screens/game_detail_screen.dart';
import '../../features/games/presentation/screens/setup_teams_screen.dart';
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
            routes: [
              GoRoute(
                path: 'games/create',
                builder: (context, state) => CreateGameScreen(roomId: state.pathParameters['roomId']!),
              ),
              GoRoute(
                path: 'games/:gameId',
                builder: (context, state) => GameDetailScreen(
                  roomId: state.pathParameters['roomId']!,
                  gameId: state.pathParameters['gameId']!,
                ),
                routes: [
                  GoRoute(
                    path: 'teams',
                    builder: (context, state) => SetupTeamsScreen(
                      roomId: state.pathParameters['roomId']!,
                      gameId: state.pathParameters['gameId']!,
                    ),
                  ),
                  GoRoute(
                    path: 'chests/:chestType',
                    builder: (context, state) => OpenChestScreen(
                      roomId: state.pathParameters['roomId']!,
                      gameId: state.pathParameters['gameId']!,
                      chestType: ChestType.fromApi(state.pathParameters['chestType']!),
                    ),
                  ),
                  GoRoute(
                    path: 'challenges/:instanceId',
                    builder: (context, state) => ChallengeInstanceScreen(
                      roomId: state.pathParameters['roomId']!,
                      gameId: state.pathParameters['gameId']!,
                      instanceId: state.pathParameters['instanceId']!,
                    ),
                  ),
                ],
              ),
            ],
          ),
        ],
      ),
      // Solo en builds de depuración: no llega a producción ni como ruta existente.
      if (kDebugMode) GoRoute(path: '/dev', builder: (context, state) => const DevScreen()),
    ],
    errorBuilder: (context, state) => Scaffold(
      appBar: AppBar(title: const Text('Página no encontrada')),
      body: Center(child: Text('No existe la ruta ${state.uri}')),
    ),
  );
});
