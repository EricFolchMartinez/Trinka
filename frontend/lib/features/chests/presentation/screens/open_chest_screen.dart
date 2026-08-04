import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/network/api_exception.dart';
import '../../../../core/session/session_controller.dart';
import '../../../../core/widgets/async_value_view.dart';
import '../../../../theme/theme.dart';
import '../../domain/chest.dart';
import '../providers/chests_providers.dart';
import '../widgets/rarity_badge.dart';

/// Ritual de apertura: 4 toques, cada uno resuelto en el servidor. El cliente nunca
/// decide si sube de nivel — solo pide "toque siguiente" y pinta lo que responde la API.
class OpenChestScreen extends ConsumerStatefulWidget {
  const OpenChestScreen({
    super.key,
    required this.roomId,
    required this.gameId,
    required this.chestType,
  });

  final String roomId;
  final String gameId;
  final ChestType chestType;

  @override
  ConsumerState<OpenChestScreen> createState() => _OpenChestScreenState();
}

class _OpenChestScreenState extends ConsumerState<OpenChestScreen> with SingleTickerProviderStateMixin {
  late final AnimationController _shake = AnimationController(
    vsync: this,
    duration: const Duration(milliseconds: 320),
  );

  Chest? _chest;
  bool _isTapping = false;
  bool? _lastTapLeveledUp;
  String? _challengeInstanceId;
  bool _poolLow = false;

  ChestArgs get _args => ChestArgs(roomId: widget.roomId, gameId: widget.gameId);

  @override
  void dispose() {
    _shake.dispose();
    super.dispose();
  }

  Future<void> _reserveAndTap(Chest chest) async {
    if (chest.isUnclaimedBonus) {
      final reserved = await ref
          .read(chestsRepositoryProvider)
          .reserve(chestId: chest.id, playerToken: _playerToken);
      setState(() => _chest = reserved);
      return;
    }
    await _tap(chest);
  }

  String get _playerToken {
    final sessions = ref.read(sessionControllerProvider).sessions;
    return sessions.firstWhere((s) => s.roomId == widget.roomId).playerToken;
  }

  Future<void> _tap(Chest chest) async {
    if (_isTapping || chest.isOpen) return;
    setState(() => _isTapping = true);

    try {
      final result = await ref
          .read(chestsRepositoryProvider)
          .tap(chestId: chest.id, playerToken: _playerToken);

      if (!mounted) return;
      setState(() {
        _chest = result.chest;
        _lastTapLeveledUp = result.leveledUp;
        _challengeInstanceId = result.challengeInstanceId ?? _challengeInstanceId;
        _poolLow = result.poolLow || _poolLow;
        _isTapping = false;
      });
      if (result.leveledUp) _shake.forward(from: 0);
    } on ApiException catch (e) {
      if (!mounted) return;
      setState(() => _isTapping = false);
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(e.message)));
    }
  }

  @override
  Widget build(BuildContext context) {
    final provider = widget.chestType == ChestType.personal
        ? myChestProvider(_args)
        : bonusChestProvider(_args);
    final chestAsync = ref.watch(provider);
    final myMembershipId = ref.watch(sessionControllerProvider).activeSession?.membershipId ?? '';

    return Scaffold(
      appBar: AppBar(
        title: Text(widget.chestType == ChestType.personal ? 'Tu cofre de hoy' : 'Cofre bonus'),
        leading: IconButton(
          icon: const Icon(Icons.close),
          onPressed: () {
            invalidateChests(ref, _args);
            context.pop();
          },
        ),
      ),
      body: SafeArea(
        child: AsyncValueView<Chest>(
          value: chestAsync,
          onRetry: () => ref.invalidate(provider),
          builder: (loaded) {
            final chest = _chest ?? loaded;

            if (chest.isReservedByOther(myMembershipId)) {
              return const _ReservedByOther();
            }

            return _OpeningBody(
              chest: chest,
              shake: _shake,
              isTapping: _isTapping,
              lastTapLeveledUp: _lastTapLeveledUp,
              poolLow: _poolLow,
              challengeInstanceId: _challengeInstanceId,
              onTap: () => _reserveAndTap(chest),
              onSeeChallenge: () {
                final id = _challengeInstanceId;
                if (id == null) return;
                invalidateChests(ref, _args);
                context.pushReplacement(
                  '/rooms/${widget.roomId}/games/${widget.gameId}/challenges/$id',
                );
              },
            );
          },
        ),
      ),
    );
  }
}

class _OpeningBody extends StatelessWidget {
  const _OpeningBody({
    required this.chest,
    required this.shake,
    required this.isTapping,
    required this.lastTapLeveledUp,
    required this.poolLow,
    required this.challengeInstanceId,
    required this.onTap,
    required this.onSeeChallenge,
  });

  final Chest chest;
  final AnimationController shake;
  final bool isTapping;
  final bool? lastTapLeveledUp;
  final bool poolLow;
  final String? challengeInstanceId;
  final VoidCallback onTap;
  final VoidCallback onSeeChallenge;

  @override
  Widget build(BuildContext context) {
    final tokens = context.tokens;
    final textTheme = Theme.of(context).textTheme;
    final visual = tokens.rarity(chest.currentLevel.apiValue);
    final needsReserve = chest.isUnclaimedBonus;

    return Padding(
      padding: const EdgeInsets.all(AppSpacing.lg),
      child: Column(
        children: [
          RarityBadge(rarity: chest.currentLevel, showPot: true),
          const SizedBox(height: AppSpacing.xl),
          Expanded(
            child: Center(
              child: GestureDetector(
                onTap: (chest.isOpen || isTapping) ? null : onTap,
                child: AnimatedBuilder(
                  animation: shake,
                  builder: (context, child) {
                    final t = shake.value;
                    final scale = 1 + 0.12 * (t < 0.5 ? t * 2 : (1 - t) * 2);
                    return Transform.scale(scale: scale, child: child);
                  },
                  child: AnimatedContainer(
                    duration: const Duration(milliseconds: 300),
                    height: 200,
                    width: 200,
                    decoration: BoxDecoration(
                      color: visual.color.withValues(alpha: 0.15),
                      shape: BoxShape.circle,
                      border: Border.all(color: visual.color, width: 4),
                    ),
                    child: Icon(
                      chest.isOpen ? visual.icon : Icons.card_giftcard,
                      size: 96,
                      color: visual.color,
                    ),
                  ),
                ),
              ),
            ),
          ),
          _TapDots(tapsDone: chest.tapsDone),
          const SizedBox(height: AppSpacing.md),
          Text(
            _statusText(chest, needsReserve, lastTapLeveledUp),
            style: textTheme.bodyLarge,
            textAlign: TextAlign.center,
          ),
          if (poolLow) ...[
            const SizedBox(height: AppSpacing.sm),
            Text(
              'El pool de retos de esta rareza está agotado y se ha reciclado uno ya jugado. '
              'Avisa al admin para que añada más.',
              style: textTheme.bodySmall?.copyWith(color: tokens.colors.warning),
              textAlign: TextAlign.center,
            ),
          ],
          const SizedBox(height: AppSpacing.lg),
          if (chest.isOpen && challengeInstanceId != null)
            ElevatedButton.icon(
              onPressed: onSeeChallenge,
              icon: const Icon(Icons.flag_outlined),
              label: const Text('Ver el reto'),
            )
          else if (chest.isOpen)
            Text('Este cofre ya estaba abierto.', style: textTheme.bodySmall)
          else
            ElevatedButton(
              onPressed: isTapping ? null : onTap,
              child: isTapping
                  ? const SizedBox(
                      height: 20,
                      width: 20,
                      child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white),
                    )
                  : Text(needsReserve ? 'Reservar este cofre' : 'Tocar (${chest.tapsLeft} restantes)'),
            ),
        ],
      ),
    );
  }

  String _statusText(Chest chest, bool needsReserve, bool? leveledUp) {
    if (needsReserve) {
      return 'Nadie lo ha reclamado todavía. Si lo reservas, es tuyo por hoy.';
    }
    if (chest.isOpen) {
      return '¡Cofre abierto! Rareza final: ${chest.currentLevel.label}.';
    }
    if (leveledUp == null) {
      return 'Toca el cofre 4 veces. En cada toque puede subir de rareza.';
    }
    return leveledUp ? '¡Ha subido a ${chest.currentLevel.label}!' : 'Esta vez no ha subido.';
  }
}

/// Los 4 toques, para que se vea de un vistazo cuántos quedan.
class _TapDots extends StatelessWidget {
  const _TapDots({required this.tapsDone});

  final int tapsDone;

  @override
  Widget build(BuildContext context) {
    final tokens = context.tokens;
    return Row(
      mainAxisAlignment: MainAxisAlignment.center,
      children: [
        for (var i = 0; i < maxChestTaps; i++)
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: AppSpacing.xs),
            child: Container(
              height: 12,
              width: 12,
              decoration: BoxDecoration(
                shape: BoxShape.circle,
                color: i < tapsDone ? tokens.colors.primary : tokens.colors.outline,
              ),
            ),
          ),
      ],
    );
  }
}

class _ReservedByOther extends StatelessWidget {
  const _ReservedByOther();

  @override
  Widget build(BuildContext context) {
    final tokens = context.tokens;
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(AppSpacing.lg),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(Icons.lock_clock, size: 56, color: tokens.colors.onSurfaceMuted),
            const SizedBox(height: AppSpacing.md),
            Text(
              'Otra persona se ha adelantado y ya está abriendo el cofre bonus de hoy.',
              style: Theme.of(context).textTheme.bodyLarge,
              textAlign: TextAlign.center,
            ),
          ],
        ),
      ),
    );
  }
}
