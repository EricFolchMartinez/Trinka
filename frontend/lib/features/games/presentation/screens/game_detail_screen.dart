import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/session/session_controller.dart';
import '../../../../core/widgets/async_value_view.dart';
import '../../../../theme/theme.dart';
import '../../domain/game.dart';
import '../providers/games_providers.dart';
import '../widgets/scoreboard_card.dart';

class GameDetailScreen extends ConsumerWidget {
  const GameDetailScreen({super.key, required this.roomId, required this.gameId});

  final String roomId;
  final String gameId;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final args = GameDetailArgs(roomId: roomId, gameId: gameId);
    final detailAsync = ref.watch(gameDetailProvider(args));

    final sessions = ref.watch(sessionControllerProvider).sessions;
    final isAdmin = sessions.any((s) => s.roomId == roomId && s.isAdmin);

    return Scaffold(
      appBar: AppBar(
        title: detailAsync.maybeWhen(
          data: (detail) => Text(detail.game.name),
          orElse: () => const Text('Partida'),
        ),
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            tooltip: 'Actualizar',
            onPressed: () => ref.invalidate(gameDetailProvider(args)),
          ),
        ],
      ),
      body: SafeArea(
        child: RefreshIndicator(
          onRefresh: () async => ref.invalidate(gameDetailProvider(args)),
          child: AsyncValueView<GameDetail>(
            value: detailAsync,
            onRetry: () => ref.invalidate(gameDetailProvider(args)),
            builder: (detail) => ListView(
              padding: const EdgeInsets.all(AppSpacing.lg),
              children: [
                if (!detail.hasTeams)
                  _TeamsNotReady(
                    isAdmin: isAdmin,
                    onConfigure: () => context.push('/rooms/$roomId/games/$gameId/teams'),
                  )
                else
                  ScoreboardCard(
                    title: 'Marcador por equipos',
                    icon: Icons.groups_outlined,
                    entries: detail.teamScoreboard,
                  ),
                const SizedBox(height: AppSpacing.md),
                ScoreboardCard(
                  title: 'Marcador individual',
                  icon: Icons.person_outline,
                  entries: detail.individualScoreboard,
                ),
                const SizedBox(height: AppSpacing.lg),
                _ComingSoonCard(enabled: detail.hasTeams),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

class _TeamsNotReady extends StatelessWidget {
  const _TeamsNotReady({required this.isAdmin, required this.onConfigure});

  final bool isAdmin;
  final VoidCallback onConfigure;

  @override
  Widget build(BuildContext context) {
    final tokens = context.tokens;
    final textTheme = Theme.of(context).textTheme;

    return Card(
      child: Padding(
        padding: const EdgeInsets.all(AppSpacing.lg),
        child: Column(
          children: [
            Icon(Icons.groups_outlined, size: 40, color: tokens.colors.secondary),
            const SizedBox(height: AppSpacing.sm),
            Text('Faltan los equipos', style: textTheme.titleMedium),
            const SizedBox(height: AppSpacing.xs),
            Text(
              isAdmin
                  ? 'Define las dos parejas para poder empezar a abrir cofres.'
                  : 'El admin de la sala tiene que definir las dos parejas.',
              style: textTheme.bodyMedium,
              textAlign: TextAlign.center,
            ),
            if (isAdmin) ...[
              const SizedBox(height: AppSpacing.md),
              FilledButton.icon(
                onPressed: onConfigure,
                icon: const Icon(Icons.group_add_outlined),
                label: const Text('Configurar equipos'),
              ),
            ],
          ],
        ),
      ),
    );
  }
}

class _ComingSoonCard extends StatelessWidget {
  const _ComingSoonCard({required this.enabled});

  final bool enabled;

  @override
  Widget build(BuildContext context) {
    final tokens = context.tokens;
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(AppSpacing.lg),
        child: Column(
          children: [
            Icon(
              Icons.card_giftcard_outlined,
              size: 40,
              color: enabled ? tokens.colors.primary : tokens.colors.onSurfaceMuted,
            ),
            const SizedBox(height: AppSpacing.sm),
            Text(
              enabled
                  ? 'Los cofres y los retos llegan en la próxima entrega.'
                  : 'Cuando haya equipos, aquí aparecerán los cofres del día.',
              style: Theme.of(context).textTheme.bodyMedium,
              textAlign: TextAlign.center,
            ),
          ],
        ),
      ),
    );
  }
}
