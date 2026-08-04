import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/network/api_exception.dart';
import '../../../../core/session/session_controller.dart';
import '../../../../core/widgets/async_value_view.dart';
import '../../../../theme/theme.dart';
import '../../../chests/presentation/widgets/rarity_badge.dart';
import '../../domain/challenge_instance.dart';
import '../providers/challenges_providers.dart';

class ChallengeInstanceScreen extends ConsumerWidget {
  const ChallengeInstanceScreen({
    super.key,
    required this.roomId,
    required this.gameId,
    required this.instanceId,
  });

  final String roomId;
  final String gameId;
  final String instanceId;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final args = InstanceArgs(roomId: roomId, instanceId: instanceId);
    final instanceAsync = ref.watch(challengeInstanceProvider(args));
    final myMembershipId = ref.watch(sessionControllerProvider).activeSession?.membershipId ?? '';

    return Scaffold(
      appBar: AppBar(
        title: const Text('Reto'),
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            tooltip: 'Actualizar',
            onPressed: () => ref.invalidate(challengeInstanceProvider(args)),
          ),
        ],
      ),
      body: SafeArea(
        child: AsyncValueView<ChallengeInstance>(
          value: instanceAsync,
          onRetry: () => ref.invalidate(challengeInstanceProvider(args)),
          builder: (instance) => ListView(
            padding: const EdgeInsets.all(AppSpacing.lg),
            children: [
              _ChallengeHeader(instance: instance),
              const SizedBox(height: AppSpacing.lg),
              _LineupCard(instance: instance),
              const SizedBox(height: AppSpacing.lg),
              if (instance.isPending)
                _ProposeResultSection(roomId: roomId, gameId: gameId, instance: instance)
              else if (instance.awaitsConfirmation)
                _ConfirmSection(
                  roomId: roomId,
                  gameId: gameId,
                  instance: instance,
                  canConfirm: instance.canConfirm(myMembershipId),
                )
              else
                _ConfirmedSection(instance: instance),
            ],
          ),
        ),
      ),
    );
  }
}

class _ChallengeHeader extends StatelessWidget {
  const _ChallengeHeader({required this.instance});

  final ChallengeInstance instance;

  @override
  Widget build(BuildContext context) {
    final textTheme = Theme.of(context).textTheme;
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(AppSpacing.md),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            RarityBadge(rarity: instance.rarity, showPot: true),
            const SizedBox(height: AppSpacing.md),
            Text(instance.challengeTitle, style: textTheme.headlineMedium),
            if (instance.challengeDescription != null) ...[
              const SizedBox(height: AppSpacing.sm),
              Text(instance.challengeDescription!, style: textTheme.bodyMedium),
            ],
            const SizedBox(height: AppSpacing.sm),
            Text(instance.resolvedFormat.label, style: textTheme.labelMedium),
          ],
        ),
      ),
    );
  }
}

/// Quién juega contra quién, según el formato que ha sorteado el servidor.
class _LineupCard extends StatelessWidget {
  const _LineupCard({required this.instance});

  final ChallengeInstance instance;

  @override
  Widget build(BuildContext context) {
    final textTheme = Theme.of(context).textTheme;

    return Card(
      child: Padding(
        padding: const EdgeInsets.all(AppSpacing.md),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text('Enfrentamiento', style: textTheme.titleMedium),
            const SizedBox(height: AppSpacing.sm),
            if (instance.resolvedFormat == MatchFormat.todosContraTodos)
              Text(
                instance.participants.map((p) => p.playerName).join(' · '),
                style: textTheme.bodyLarge,
              )
            else if (instance.resolvedFormat == MatchFormat.unoVsUno) ...[
              _VersusRow(
                left: instance.sideLabel('duel_1_a'),
                right: instance.sideLabel('duel_1_b'),
                caption: 'Duelo 1',
              ),
              const SizedBox(height: AppSpacing.sm),
              _VersusRow(
                left: instance.sideLabel('duel_2_a'),
                right: instance.sideLabel('duel_2_b'),
                caption: 'Duelo 2',
              ),
            ] else
              _VersusRow(
                left: instance.sideLabel('side_a'),
                right: instance.sideLabel('side_b'),
                caption: null,
              ),
          ],
        ),
      ),
    );
  }
}

class _VersusRow extends StatelessWidget {
  const _VersusRow({required this.left, required this.right, required this.caption});

  final String left;
  final String right;
  final String? caption;

  @override
  Widget build(BuildContext context) {
    final tokens = context.tokens;
    final textTheme = Theme.of(context).textTheme;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        if (caption != null) Text(caption!, style: textTheme.bodySmall),
        Row(
          children: [
            Expanded(child: Text(left, style: textTheme.bodyLarge)),
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: AppSpacing.sm),
              child: Text('vs', style: textTheme.labelMedium?.copyWith(color: tokens.colors.secondary)),
            ),
            Expanded(child: Text(right, style: textTheme.bodyLarge, textAlign: TextAlign.right)),
          ],
        ),
      ],
    );
  }
}

class _ProposeResultSection extends ConsumerStatefulWidget {
  const _ProposeResultSection({required this.roomId, required this.gameId, required this.instance});

  final String roomId;
  final String gameId;
  final ChallengeInstance instance;

  @override
  ConsumerState<_ProposeResultSection> createState() => _ProposeResultSectionState();
}

class _ProposeResultSectionState extends ConsumerState<_ProposeResultSection> {
  String? _outcome;
  String? _duel1;
  String? _duel2;
  List<String> _ranking = [];

  @override
  void initState() {
    super.initState();
    if (widget.instance.resolvedFormat == MatchFormat.todosContraTodos) {
      _ranking = widget.instance.participants.map((p) => p.playerId).toList();
    }
  }

  bool get _isComplete {
    switch (widget.instance.resolvedFormat) {
      case MatchFormat.equipo:
      case MatchFormat.dosVsDos:
        return _outcome != null;
      case MatchFormat.unoVsUno:
        return _duel1 != null && _duel2 != null;
      case MatchFormat.todosContraTodos:
        return _ranking.length == widget.instance.participants.length;
    }
  }

  Future<void> _submit() async {
    final format = widget.instance.resolvedFormat;
    final ok = await ref.read(challengeResultControllerProvider.notifier).propose(
          roomId: widget.roomId,
          gameId: widget.gameId,
          instanceId: widget.instance.id,
          outcome: format.isTwoSided ? _outcome : null,
          duelOutcomes: format == MatchFormat.unoVsUno ? [_duel1!, _duel2!] : null,
          ranking: format == MatchFormat.todosContraTodos ? _ranking : null,
        );

    if (!mounted) return;
    if (ok) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Resultado propuesto. Falta que lo confirme el otro lado.')),
      );
    } else {
      final error = ref.read(challengeResultControllerProvider).error;
      final message = error is ApiException ? error.message : 'No se ha podido enviar el resultado.';
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(message)));
    }
  }

  @override
  Widget build(BuildContext context) {
    final instance = widget.instance;
    final textTheme = Theme.of(context).textTheme;
    final isLoading = ref.watch(challengeResultControllerProvider).isLoading;

    return Card(
      child: Padding(
        padding: const EdgeInsets.all(AppSpacing.md),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Text('¿Cómo ha quedado?', style: textTheme.titleMedium),
            const SizedBox(height: AppSpacing.xs),
            Text(
              'Cuando lo envíes, alguien del otro lado tendrá que confirmarlo para que '
              'cuenten los puntos.',
              style: textTheme.bodySmall,
            ),
            const SizedBox(height: AppSpacing.md),
            if (instance.resolvedFormat.isTwoSided)
              _OutcomePicker(
                sideALabel: instance.sideLabel('side_a'),
                sideBLabel: instance.sideLabel('side_b'),
                value: _outcome,
                onChanged: (v) => setState(() => _outcome = v),
              )
            else if (instance.resolvedFormat == MatchFormat.unoVsUno) ...[
              Text('Duelo 1', style: textTheme.labelMedium),
              _OutcomePicker(
                sideALabel: instance.sideLabel('duel_1_a'),
                sideBLabel: instance.sideLabel('duel_1_b'),
                value: _duel1,
                onChanged: (v) => setState(() => _duel1 = v),
              ),
              const SizedBox(height: AppSpacing.md),
              Text('Duelo 2', style: textTheme.labelMedium),
              _OutcomePicker(
                sideALabel: instance.sideLabel('duel_2_a'),
                sideBLabel: instance.sideLabel('duel_2_b'),
                value: _duel2,
                onChanged: (v) => setState(() => _duel2 = v),
              ),
            ] else
              _RankingPicker(
                participants: instance.participants,
                ranking: _ranking,
                onReorder: (order) => setState(() => _ranking = order),
              ),
            const SizedBox(height: AppSpacing.lg),
            ElevatedButton(
              onPressed: (!_isComplete || isLoading) ? null : _submit,
              child: isLoading
                  ? const SizedBox(
                      height: 20,
                      width: 20,
                      child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white),
                    )
                  : const Text('Proponer resultado'),
            ),
          ],
        ),
      ),
    );
  }
}

class _OutcomePicker extends StatelessWidget {
  const _OutcomePicker({
    required this.sideALabel,
    required this.sideBLabel,
    required this.value,
    required this.onChanged,
  });

  final String sideALabel;
  final String sideBLabel;
  final String? value;
  final ValueChanged<String> onChanged;

  @override
  Widget build(BuildContext context) {
    return RadioGroup<String>(
      groupValue: value,
      onChanged: (v) {
        if (v != null) onChanged(v);
      },
      child: Column(
        children: [
          RadioListTile<String>(
            value: 'side_a',
            title: Text('Gana $sideALabel'),
            contentPadding: EdgeInsets.zero,
          ),
          RadioListTile<String>(
            value: 'side_b',
            title: Text('Gana $sideBLabel'),
            contentPadding: EdgeInsets.zero,
          ),
          const RadioListTile<String>(
            value: 'draw',
            title: Text('Empate'),
            contentPadding: EdgeInsets.zero,
          ),
        ],
      ),
    );
  }
}

/// Ranking de 1º a 4º: se arrastra para ordenar, que es más rápido que rellenar puestos.
class _RankingPicker extends StatelessWidget {
  const _RankingPicker({
    required this.participants,
    required this.ranking,
    required this.onReorder,
  });

  final List<ChallengeParticipant> participants;
  final List<String> ranking;
  final ValueChanged<List<String>> onReorder;

  @override
  Widget build(BuildContext context) {
    final byId = {for (final p in participants) p.playerId: p};
    final textTheme = Theme.of(context).textTheme;

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text('Arrastra para ordenar del 1º al último', style: textTheme.bodySmall),
        const SizedBox(height: AppSpacing.sm),
        ReorderableListView(
          shrinkWrap: true,
          physics: const NeverScrollableScrollPhysics(),
          buildDefaultDragHandles: true,
          onReorder: (oldIndex, newIndex) {
            final updated = [...ranking];
            if (newIndex > oldIndex) newIndex -= 1;
            updated.insert(newIndex, updated.removeAt(oldIndex));
            onReorder(updated);
          },
          children: [
            for (var i = 0; i < ranking.length; i++)
              ListTile(
                key: ValueKey(ranking[i]),
                leading: CircleAvatar(child: Text('${i + 1}')),
                title: Text(byId[ranking[i]]?.playerName ?? 'Jugador'),
              ),
          ],
        ),
      ],
    );
  }
}

class _ConfirmSection extends ConsumerWidget {
  const _ConfirmSection({
    required this.roomId,
    required this.gameId,
    required this.instance,
    required this.canConfirm,
  });

  final String roomId;
  final String gameId;
  final ChallengeInstance instance;
  final bool canConfirm;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final tokens = context.tokens;
    final textTheme = Theme.of(context).textTheme;
    final isLoading = ref.watch(challengeResultControllerProvider).isLoading;

    return Card(
      child: Padding(
        padding: const EdgeInsets.all(AppSpacing.md),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Row(
              children: [
                Icon(Icons.hourglass_top, color: tokens.colors.warning),
                const SizedBox(width: AppSpacing.sm),
                Expanded(
                  child: Text('Pendiente de confirmar', style: textTheme.titleMedium),
                ),
              ],
            ),
            const SizedBox(height: AppSpacing.sm),
            Text(_resultSummary(instance), style: textTheme.bodyLarge),
            const SizedBox(height: AppSpacing.xs),
            Text(
              'Propuesto por ${instance.proposedByName ?? "alguien"}.',
              style: textTheme.bodySmall,
            ),
            const SizedBox(height: AppSpacing.lg),
            if (canConfirm)
              ElevatedButton.icon(
                onPressed: isLoading
                    ? null
                    : () async {
                        final ok = await ref.read(challengeResultControllerProvider.notifier).confirm(
                              roomId: roomId,
                              gameId: gameId,
                              instanceId: instance.id,
                            );
                        if (!context.mounted) return;
                        if (ok) {
                          ScaffoldMessenger.of(context).showSnackBar(
                            const SnackBar(content: Text('Resultado confirmado. Puntos aplicados.')),
                          );
                        } else {
                          final error = ref.read(challengeResultControllerProvider).error;
                          final message =
                              error is ApiException ? error.message : 'No se ha podido confirmar.';
                          ScaffoldMessenger.of(context)
                              .showSnackBar(SnackBar(content: Text(message)));
                        }
                      },
                icon: const Icon(Icons.check),
                label: const Text('Confirmar resultado'),
              )
            else
              Text(
                'Tú lo has propuesto, así que tiene que confirmarlo alguien del otro lado.',
                style: textTheme.bodySmall,
              ),
          ],
        ),
      ),
    );
  }
}

class _ConfirmedSection extends StatelessWidget {
  const _ConfirmedSection({required this.instance});

  final ChallengeInstance instance;

  @override
  Widget build(BuildContext context) {
    final tokens = context.tokens;
    final textTheme = Theme.of(context).textTheme;
    final players = (instance.pointsAwarded?['players'] as Map<String, dynamic>?) ?? {};
    final byId = {for (final p in instance.participants) p.playerId: p};

    return Card(
      child: Padding(
        padding: const EdgeInsets.all(AppSpacing.md),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Icon(Icons.verified, color: tokens.colors.success),
                const SizedBox(width: AppSpacing.sm),
                Text('Resultado confirmado', style: textTheme.titleMedium),
              ],
            ),
            const SizedBox(height: AppSpacing.sm),
            Text(_resultSummary(instance), style: textTheme.bodyLarge),
            if (instance.confirmedByName != null) ...[
              const SizedBox(height: AppSpacing.xs),
              Text('Confirmado por ${instance.confirmedByName}.', style: textTheme.bodySmall),
            ],
            const SizedBox(height: AppSpacing.md),
            Text('Puntos repartidos', style: textTheme.labelMedium),
            const SizedBox(height: AppSpacing.xs),
            for (final entry in players.entries)
              Padding(
                padding: const EdgeInsets.symmetric(vertical: 2),
                child: Row(
                  children: [
                    Expanded(child: Text(byId[entry.key]?.playerName ?? 'Jugador')),
                    Text(
                      '+${entry.value}',
                      style: textTheme.titleMedium?.copyWith(color: tokens.colors.primary),
                    ),
                  ],
                ),
              ),
          ],
        ),
      ),
    );
  }
}

String _resultSummary(ChallengeInstance instance) {
  final result = instance.result;
  if (result == null) return 'Sin resultado.';

  String outcomeText(String outcome, String aLabel, String bLabel) {
    if (outcome == 'draw') return 'Empate';
    return outcome == 'side_a' ? 'Gana $aLabel' : 'Gana $bLabel';
  }

  switch (instance.resolvedFormat) {
    case MatchFormat.equipo:
    case MatchFormat.dosVsDos:
      return outcomeText(
        result['outcome'] as String? ?? '',
        instance.sideLabel('side_a'),
        instance.sideLabel('side_b'),
      );
    case MatchFormat.unoVsUno:
      final outcomes = (result['duel_outcomes'] as List<dynamic>?)?.cast<String>() ?? const [];
      if (outcomes.length < 2) return 'Sin resultado.';
      final d1 = outcomeText(outcomes[0], instance.sideLabel('duel_1_a'), instance.sideLabel('duel_1_b'));
      final d2 = outcomeText(outcomes[1], instance.sideLabel('duel_2_a'), instance.sideLabel('duel_2_b'));
      return 'Duelo 1: $d1 · Duelo 2: $d2';
    case MatchFormat.todosContraTodos:
      final ranking = (result['ranking'] as List<dynamic>?)?.cast<String>() ?? const [];
      final byId = {for (final p in instance.participants) p.playerId: p};
      return ranking
          .asMap()
          .entries
          .map((e) => '${e.key + 1}. ${byId[e.value]?.playerName ?? "Jugador"}')
          .join(' · ');
  }
}
