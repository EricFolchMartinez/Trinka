import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/network/api_exception.dart';
import '../../../../core/session/session_controller.dart';
import '../../../../core/widgets/async_value_view.dart';
import '../../../../theme/theme.dart';
import '../../domain/dev_scenario.dart';
import '../providers/dev_providers.dart';

/// Pantalla de apoyo para desarrollo: crea de golpe una sala con 4 jugadores, partida,
/// equipos y catálogo de retos, y permite entrar como cualquiera de los 4 con un toque.
///
/// Solo se registra su ruta en builds de depuración (ver `app_router.dart`) y depende de
/// endpoints que el backend deja apagados salvo que se activen a propósito.
class DevScreen extends ConsumerWidget {
  const DevScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final scenarioAsync = ref.watch(devScenarioControllerProvider);
    final activeMembershipId = ref.watch(sessionControllerProvider).activeSession?.membershipId;

    return Scaffold(
      appBar: AppBar(
        title: const Text('Modo desarrollo'),
        actions: [
          IconButton(
            icon: const Icon(Icons.home_outlined),
            tooltip: 'Ir a la app',
            onPressed: () => context.go('/rooms'),
          ),
        ],
      ),
      body: SafeArea(
        child: AsyncValueView<DevScenario?>(
          value: scenarioAsync,
          onRetry: () => ref.invalidate(devScenarioControllerProvider),
          builder: (scenario) => ListView(
            padding: const EdgeInsets.all(AppSpacing.lg),
            children: [
              const _Explanation(),
              const SizedBox(height: AppSpacing.lg),
              FilledButton.icon(
                onPressed: () => ref.read(devScenarioControllerProvider.notifier).seed(),
                icon: const Icon(Icons.auto_fix_high),
                label: Text(scenario == null ? 'Crear escenario de prueba' : 'Crear otro escenario'),
              ),
              if (scenario != null) ...[
                const SizedBox(height: AppSpacing.xl),
                _ScenarioSummary(scenario: scenario),
                const SizedBox(height: AppSpacing.lg),
                Text('Entrar como', style: Theme.of(context).textTheme.titleLarge),
                const SizedBox(height: AppSpacing.sm),
                for (final player in scenario.players) ...[
                  _PlayerTile(
                    player: player,
                    isActive: player.membershipId == activeMembershipId,
                    onTap: () => _becomeAndGo(context, ref, scenario, player),
                  ),
                  const SizedBox(height: AppSpacing.sm),
                ],
              ],
            ],
          ),
        ),
      ),
    );
  }

  Future<void> _becomeAndGo(
    BuildContext context,
    WidgetRef ref,
    DevScenario scenario,
    DevPlayer player,
  ) async {
    try {
      await ref.read(devScenarioControllerProvider.notifier).becomePlayer(scenario, player);
      if (context.mounted) {
        context.go('/rooms/${scenario.roomId}/games/${scenario.gameId}');
      }
    } on ApiException catch (e) {
      if (context.mounted) {
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(e.message)));
      }
    }
  }
}

class _Explanation extends StatelessWidget {
  const _Explanation();

  @override
  Widget build(BuildContext context) {
    final tokens = context.tokens;
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(AppSpacing.md),
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Icon(Icons.science_outlined, color: tokens.colors.secondary),
            const SizedBox(width: AppSpacing.md),
            Expanded(
              child: Text(
                'Crea una sala con 4 jugadores, una partida con las dos parejas ya hechas y '
                'un catálogo de retos de todas las rarezas. Después puedes entrar como '
                'cualquiera de los 4 sin registrar a nadie.',
                style: Theme.of(context).textTheme.bodyMedium,
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _ScenarioSummary extends StatelessWidget {
  const _ScenarioSummary({required this.scenario});

  final DevScenario scenario;

  @override
  Widget build(BuildContext context) {
    final textTheme = Theme.of(context).textTheme;
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(AppSpacing.md),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(scenario.roomName, style: textTheme.titleMedium),
            const SizedBox(height: AppSpacing.xs),
            Text('Partida: ${scenario.gameName}', style: textTheme.bodySmall),
            Text('Código: ${scenario.inviteCode}', style: textTheme.bodySmall),
            Text('PIN de admin: ${scenario.adminPin}', style: textTheme.bodySmall),
          ],
        ),
      ),
    );
  }
}

class _PlayerTile extends StatelessWidget {
  const _PlayerTile({required this.player, required this.isActive, required this.onTap});

  final DevPlayer player;
  final bool isActive;
  final VoidCallback onTap;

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
                backgroundColor: isActive ? tokens.colors.primary : tokens.colors.primaryLight,
                foregroundColor: tokens.colors.onPrimary,
                child: Text(player.displayName[0].toUpperCase()),
              ),
              const SizedBox(width: AppSpacing.md),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(player.displayName, style: textTheme.titleMedium),
                    if (player.isAdmin)
                      Text('Admin de la sala', style: textTheme.bodySmall),
                  ],
                ),
              ),
              if (isActive)
                Chip(
                  label: const Text('Activo'),
                  backgroundColor: tokens.colors.success,
                  labelStyle: textTheme.labelMedium?.copyWith(color: tokens.colors.onPrimary),
                )
              else
                const Icon(Icons.login),
            ],
          ),
        ),
      ),
    );
  }
}
