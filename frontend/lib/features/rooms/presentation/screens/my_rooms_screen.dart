import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/session/room_session.dart';
import '../../../../core/session/session_controller.dart';
import '../../../../core/widgets/dev_entry_button.dart';
import '../../../../theme/theme.dart';

class MyRoomsScreen extends ConsumerWidget {
  const MyRoomsScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final sessions = ref.watch(sessionControllerProvider).sessions;

    return Scaffold(
      appBar: AppBar(
        title: const Text('Mis salas'),
        actions: [
          const DevEntryButton(),
          IconButton(
            icon: const Icon(Icons.group_add_outlined),
            tooltip: 'Unirme a otra sala',
            onPressed: () => context.push('/rooms/join'),
          ),
        ],
      ),
      floatingActionButton: FloatingActionButton.extended(
        onPressed: () => context.push('/rooms/create'),
        icon: const Icon(Icons.add),
        label: const Text('Nueva sala'),
      ),
      body: sessions.isEmpty
          ? _EmptyState(onCreate: () => context.push('/rooms/create'), onJoin: () => context.push('/rooms/join'))
          : SafeArea(
              child: ListView.separated(
                padding: const EdgeInsets.all(AppSpacing.md),
                itemCount: sessions.length,
                separatorBuilder: (_, _) => const SizedBox(height: AppSpacing.sm),
                itemBuilder: (context, index) {
                  final session = sessions[index];
                  return _RoomCard(
                    session: session,
                    onTap: () => context.go('/rooms/${session.roomId}'),
                    onRemove: () => ref.read(sessionControllerProvider.notifier).removeSession(session.roomId),
                  );
                },
              ),
            ),
    );
  }
}

class _RoomCard extends StatelessWidget {
  const _RoomCard({required this.session, required this.onTap, required this.onRemove});

  final RoomSession session;
  final VoidCallback onTap;
  final VoidCallback onRemove;

  @override
  Widget build(BuildContext context) {
    final tokens = context.tokens;
    final textTheme = Theme.of(context).textTheme;

    return Card(
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(AppRadius.lg),
        child: Padding(
          padding: const EdgeInsets.all(AppSpacing.md),
          child: Row(
            children: [
              CircleAvatar(
                backgroundColor: tokens.colors.primaryLight,
                foregroundColor: tokens.colors.onPrimary,
                child: Text(session.roomName.isEmpty ? '?' : session.roomName[0].toUpperCase()),
              ),
              const SizedBox(width: AppSpacing.md),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(session.roomName, style: textTheme.titleMedium),
                    const SizedBox(height: 2),
                    Text(
                      session.isAdmin ? 'Admin · ${session.displayName}' : session.displayName,
                      style: textTheme.bodySmall,
                    ),
                  ],
                ),
              ),
              IconButton(
                icon: const Icon(Icons.close),
                tooltip: 'Olvidar sala en este dispositivo',
                onPressed: () => _confirmRemove(context),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Future<void> _confirmRemove(BuildContext context) async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('¿Olvidar esta sala?'),
        content: Text('Dejarás de ver "${session.roomName}" en este dispositivo. Podrás volver a unirte con el código.'),
        actions: [
          TextButton(onPressed: () => Navigator.of(context).pop(false), child: const Text('Cancelar')),
          TextButton(onPressed: () => Navigator.of(context).pop(true), child: const Text('Olvidar')),
        ],
      ),
    );
    if (confirmed == true) onRemove();
  }
}

class _EmptyState extends StatelessWidget {
  const _EmptyState({required this.onCreate, required this.onJoin});

  final VoidCallback onCreate;
  final VoidCallback onJoin;

  @override
  Widget build(BuildContext context) {
    final tokens = context.tokens;
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(AppSpacing.lg),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(Icons.sailing_outlined, size: 64, color: tokens.colors.onSurfaceMuted),
            const SizedBox(height: AppSpacing.md),
            Text('Todavía no estás en ninguna sala', style: Theme.of(context).textTheme.titleMedium),
            const SizedBox(height: AppSpacing.lg),
            ElevatedButton(onPressed: onCreate, child: const Text('Crear una sala')),
            const SizedBox(height: AppSpacing.sm),
            OutlinedButton(onPressed: onJoin, child: const Text('Unirme con un código')),
          ],
        ),
      ),
    );
  }
}
