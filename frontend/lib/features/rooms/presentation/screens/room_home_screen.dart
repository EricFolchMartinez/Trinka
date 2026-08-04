import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/session/room_session.dart';
import '../../../../core/session/session_controller.dart';
import '../../../../theme/theme.dart';

class RoomHomeScreen extends ConsumerStatefulWidget {
  const RoomHomeScreen({super.key, required this.roomId});

  final String roomId;

  @override
  ConsumerState<RoomHomeScreen> createState() => _RoomHomeScreenState();
}

class _RoomHomeScreenState extends ConsumerState<RoomHomeScreen> {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      final hasSession = ref
          .read(sessionControllerProvider)
          .sessions
          .any((s) => s.roomId == widget.roomId);
      if (hasSession) {
        ref.read(sessionControllerProvider.notifier).setActive(widget.roomId);
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    final sessions = ref.watch(sessionControllerProvider).sessions;
    RoomSession? session;
    for (final s in sessions) {
      if (s.roomId == widget.roomId) session = s;
    }

    if (session == null) return const _RoomNotOnThisDevice();

    return _RoomHomeContent(session: session);
  }
}

class _RoomHomeContent extends StatelessWidget {
  const _RoomHomeContent({required this.session});

  final RoomSession session;

  @override
  Widget build(BuildContext context) {
    final tokens = context.tokens;
    final textTheme = Theme.of(context).textTheme;

    return Scaffold(
      appBar: AppBar(
        title: Text(session.roomName),
        actions: [
          IconButton(
            icon: const Icon(Icons.list_alt_outlined),
            tooltip: 'Mis salas',
            onPressed: () => context.go('/rooms'),
          ),
        ],
      ),
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.all(AppSpacing.lg),
          children: [
            Card(
              child: Padding(
                padding: const EdgeInsets.all(AppSpacing.md),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        Expanded(child: Text('Código de invitación', style: textTheme.titleMedium)),
                        if (session.isAdmin)
                          Chip(
                            label: const Text('Admin'),
                            backgroundColor: tokens.colors.secondaryLight,
                            labelStyle: textTheme.labelMedium?.copyWith(color: tokens.colors.onSecondary),
                          ),
                      ],
                    ),
                    const SizedBox(height: AppSpacing.sm),
                    Row(
                      children: [
                        Expanded(
                          child: Text(
                            session.inviteCode,
                            style: textTheme.headlineMedium?.copyWith(letterSpacing: 4),
                          ),
                        ),
                        IconButton(
                          icon: const Icon(Icons.copy_outlined),
                          tooltip: 'Copiar código',
                          onPressed: () => _copyInviteCode(context),
                        ),
                      ],
                    ),
                    const SizedBox(height: AppSpacing.xs),
                    Text(
                      'Compártelo por WhatsApp para que se unan tus amigos.',
                      style: textTheme.bodySmall,
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: AppSpacing.lg),
            Card(
              child: Padding(
                padding: const EdgeInsets.all(AppSpacing.lg),
                child: Column(
                  children: [
                    Icon(Icons.construction_outlined, color: tokens.colors.onSurfaceMuted, size: 40),
                    const SizedBox(height: AppSpacing.sm),
                    Text(
                      'Partidas, cofres y retos llegan en la próxima entrega.',
                      style: textTheme.bodyMedium,
                      textAlign: TextAlign.center,
                    ),
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }

  void _copyInviteCode(BuildContext context) {
    Clipboard.setData(ClipboardData(text: session.inviteCode));
    ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Código copiado')));
  }
}

class _RoomNotOnThisDevice extends StatelessWidget {
  const _RoomNotOnThisDevice();

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Sala no encontrada')),
      body: Center(
        child: Padding(
          padding: const EdgeInsets.all(AppSpacing.lg),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              const Text('Esta sala no está guardada en este dispositivo.'),
              const SizedBox(height: AppSpacing.md),
              ElevatedButton(onPressed: () => context.go('/rooms'), child: const Text('Ir a mis salas')),
            ],
          ),
        ),
      ),
    );
  }
}
