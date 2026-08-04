import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/session/session_controller.dart';
import '../../../../core/widgets/async_value_view.dart';
import '../../../../theme/theme.dart';
import '../../../challenges/domain/challenge_instance.dart';
import '../../../challenges/presentation/providers/challenges_providers.dart';
import '../../../chests/presentation/providers/chests_providers.dart';
import '../../../chests/presentation/widgets/chest_tile.dart';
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
    final chestArgs = ChestArgs(roomId: roomId, gameId: gameId);
    final detailAsync = ref.watch(gameDetailProvider(args));

    final sessionState = ref.watch(sessionControllerProvider);
    final isAdmin = sessionState.sessions.any((s) => s.roomId == roomId && s.isAdmin);
    final myMembershipId = sessionState.activeSession?.membershipId ?? '';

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
                if (detail.hasTeams) ...[
                  const SizedBox(height: AppSpacing.lg),
                  Text('Cofres de hoy', style: Theme.of(context).textTheme.titleLarge),
                  const SizedBox(height: AppSpacing.sm),
                  ChestTile(
                    title: 'Tu cofre personal',
                    subtitle: 'Garantizado, uno al día',
                    chestAsync: ref.watch(myChestProvider(chestArgs)),
                    myMembershipId: myMembershipId,
                    onTap: () => context.push('/rooms/$roomId/games/$gameId/chests/personal'),
                  ),
                  const SizedBox(height: AppSpacing.sm),
                  ChestTile(
                    title: 'Cofre bonus',
                    subtitle: 'Compartido: se lo queda el primero que lo abra',
                    chestAsync: ref.watch(bonusChestProvider(chestArgs)),
                    myMembershipId: myMembershipId,
                    onTap: () => context.push('/rooms/$roomId/games/$gameId/chests/bonus'),
                  ),
                  const SizedBox(height: AppSpacing.lg),
                  Text('Retos', style: Theme.of(context).textTheme.titleLarge),
                  const SizedBox(height: AppSpacing.sm),
                  _ChallengeList(roomId: roomId, gameId: gameId),
                ],
              ],
            ),
          ),
        ),
      ),
    );
  }
}

/// Retos ya salidos de un cofre. Los pendientes van primero: son los que reclaman acción.
class _ChallengeList extends ConsumerWidget {
  const _ChallengeList({required this.roomId, required this.gameId});

  final String roomId;
  final String gameId;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final args = GameDetailArgs(roomId: roomId, gameId: gameId);
    final instancesAsync = ref.watch(gameChallengeInstancesProvider(args));
    final tokens = context.tokens;
    final textTheme = Theme.of(context).textTheme;

    return AsyncValueView<List<ChallengeInstance>>(
      value: instancesAsync,
      onRetry: () => ref.invalidate(gameChallengeInstancesProvider(args)),
      builder: (instances) {
        if (instances.isEmpty) {
          return Card(
            child: Padding(
              padding: const EdgeInsets.all(AppSpacing.lg),
              child: Text(
                'Todavía no ha salido ningún reto. Abre un cofre para empezar.',
                style: textTheme.bodyMedium,
                textAlign: TextAlign.center,
              ),
            ),
          );
        }

        final sorted = [...instances]
          ..sort((a, b) => (a.isConfirmed ? 1 : 0).compareTo(b.isConfirmed ? 1 : 0));

        return Column(
          children: [
            for (final instance in sorted) ...[
              Card(
                child: InkWell(
                  onTap: () =>
                      context.push('/rooms/$roomId/games/$gameId/challenges/${instance.id}'),
                  borderRadius: BorderRadius.circular(AppRadius.lg),
                  child: Padding(
                    padding: const EdgeInsets.all(AppSpacing.md),
                    child: Row(
                      children: [
                        Icon(
                          instance.isConfirmed ? Icons.verified : Icons.hourglass_top,
                          color: instance.isConfirmed
                              ? tokens.colors.success
                              : tokens.colors.warning,
                        ),
                        const SizedBox(width: AppSpacing.md),
                        Expanded(
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text(instance.challengeTitle, style: textTheme.titleMedium),
                              const SizedBox(height: 2),
                              Text(_statusLabel(instance), style: textTheme.bodySmall),
                            ],
                          ),
                        ),
                        const Icon(Icons.chevron_right),
                      ],
                    ),
                  ),
                ),
              ),
              const SizedBox(height: AppSpacing.sm),
            ],
          ],
        );
      },
    );
  }

  String _statusLabel(ChallengeInstance instance) {
    if (instance.isConfirmed) return 'Confirmado · ${instance.rarity.label}';
    if (instance.awaitsConfirmation) return 'Pendiente de confirmar';
    return 'Falta reportar el resultado';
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
