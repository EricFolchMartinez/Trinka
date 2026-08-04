import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/network/api_exception.dart';
import '../../../../core/widgets/async_value_view.dart';
import '../../../../theme/theme.dart';
import '../../domain/game.dart';
import '../providers/games_providers.dart';

class SetupTeamsScreen extends ConsumerStatefulWidget {
  const SetupTeamsScreen({super.key, required this.roomId, required this.gameId});

  final String roomId;
  final String gameId;

  @override
  ConsumerState<SetupTeamsScreen> createState() => _SetupTeamsScreenState();
}

class _SetupTeamsScreenState extends ConsumerState<SetupTeamsScreen> {
  final _teamAName = TextEditingController(text: 'Equipo A');
  final _teamBName = TextEditingController(text: 'Equipo B');

  String? _a1;
  String? _a2;
  String? _b1;
  String? _b2;

  @override
  void dispose() {
    _teamAName.dispose();
    _teamBName.dispose();
    super.dispose();
  }

  /// Un jugador no puede estar en dos sitios a la vez: cada desplegable oculta a
  /// quienes ya están asignados en otra posición.
  List<RoomMember> _availableFor(List<RoomMember> members, String? current, List<String?> takenElsewhere) {
    final taken = takenElsewhere.whereType<String>().toSet();
    return members.where((m) => m.id == current || !taken.contains(m.id)).toList(growable: false);
  }

  String? get _validationError {
    if (_a1 == null || _a2 == null || _b1 == null || _b2 == null) {
      return 'Asigna los cuatro jugadores';
    }
    if (_teamAName.text.trim().isEmpty || _teamBName.text.trim().isEmpty) {
      return 'Los dos equipos necesitan un nombre';
    }
    return null;
  }

  void _submit() {
    final error = _validationError;
    if (error != null) {
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(error)));
      return;
    }
    ref.read(createTeamsControllerProvider.notifier).submit(
          roomId: widget.roomId,
          gameId: widget.gameId,
          teamAName: _teamAName.text.trim(),
          teamAMember1: _a1!,
          teamAMember2: _a2!,
          teamBName: _teamBName.text.trim(),
          teamBMember1: _b1!,
          teamBMember2: _b2!,
        );
  }

  @override
  Widget build(BuildContext context) {
    ref.listen(createTeamsControllerProvider, (previous, next) {
      next.whenOrNull(
        data: (created) {
          if (created) context.go('/rooms/${widget.roomId}/games/${widget.gameId}');
        },
        error: (error, _) {
          final message = error is ApiException ? error.message : 'No se han podido crear los equipos.';
          ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(message)));
        },
      );
    });

    final membersAsync = ref.watch(roomMembersProvider(widget.roomId));
    final isLoading = ref.watch(createTeamsControllerProvider).isLoading;

    return Scaffold(
      appBar: AppBar(title: const Text('Configurar equipos')),
      body: SafeArea(
        child: AsyncValueView<List<RoomMember>>(
          value: membersAsync,
          onRetry: () => ref.invalidate(roomMembersProvider(widget.roomId)),
          builder: (members) {
            if (members.length < 4) {
              return _NotEnoughPlayers(count: members.length);
            }
            return ListView(
              padding: const EdgeInsets.all(AppSpacing.lg),
              children: [
                Text(
                  'Las parejas son fijas durante toda la partida. Los retos de modo "equipo" '
                  'se juegan siempre entre estas dos.',
                  style: Theme.of(context).textTheme.bodyMedium,
                ),
                const SizedBox(height: AppSpacing.lg),
                _TeamFieldset(
                  nameController: _teamAName,
                  member1: _a1,
                  member2: _a2,
                  member1Options: _availableFor(members, _a1, [_a2, _b1, _b2]),
                  member2Options: _availableFor(members, _a2, [_a1, _b1, _b2]),
                  onMember1Changed: (v) => setState(() => _a1 = v),
                  onMember2Changed: (v) => setState(() => _a2 = v),
                ),
                const SizedBox(height: AppSpacing.lg),
                _TeamFieldset(
                  nameController: _teamBName,
                  member1: _b1,
                  member2: _b2,
                  member1Options: _availableFor(members, _b1, [_a1, _a2, _b2]),
                  member2Options: _availableFor(members, _b2, [_a1, _a2, _b1]),
                  onMember1Changed: (v) => setState(() => _b1 = v),
                  onMember2Changed: (v) => setState(() => _b2 = v),
                ),
                const SizedBox(height: AppSpacing.xl),
                ElevatedButton(
                  onPressed: isLoading ? null : _submit,
                  child: isLoading
                      ? const SizedBox(
                          height: 20,
                          width: 20,
                          child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white),
                        )
                      : const Text('Guardar equipos'),
                ),
              ],
            );
          },
        ),
      ),
    );
  }
}

class _TeamFieldset extends StatelessWidget {
  const _TeamFieldset({
    required this.nameController,
    required this.member1,
    required this.member2,
    required this.member1Options,
    required this.member2Options,
    required this.onMember1Changed,
    required this.onMember2Changed,
  });

  final TextEditingController nameController;
  final String? member1;
  final String? member2;
  final List<RoomMember> member1Options;
  final List<RoomMember> member2Options;
  final ValueChanged<String?> onMember1Changed;
  final ValueChanged<String?> onMember2Changed;

  @override
  Widget build(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(AppSpacing.md),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            TextField(
              controller: nameController,
              decoration: const InputDecoration(labelText: 'Nombre del equipo'),
            ),
            const SizedBox(height: AppSpacing.md),
            DropdownButtonFormField<String>(
              initialValue: member1,
              decoration: const InputDecoration(labelText: 'Jugador 1'),
              items: [
                for (final m in member1Options)
                  DropdownMenuItem(value: m.id, child: Text(m.displayName)),
              ],
              onChanged: onMember1Changed,
            ),
            const SizedBox(height: AppSpacing.md),
            DropdownButtonFormField<String>(
              initialValue: member2,
              decoration: const InputDecoration(labelText: 'Jugador 2'),
              items: [
                for (final m in member2Options)
                  DropdownMenuItem(value: m.id, child: Text(m.displayName)),
              ],
              onChanged: onMember2Changed,
            ),
          ],
        ),
      ),
    );
  }
}

class _NotEnoughPlayers extends StatelessWidget {
  const _NotEnoughPlayers({required this.count});

  final int count;

  @override
  Widget build(BuildContext context) {
    final tokens = context.tokens;
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(AppSpacing.lg),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(Icons.group_add_outlined, size: 48, color: tokens.colors.onSurfaceMuted),
            const SizedBox(height: AppSpacing.md),
            Text(
              'Hacen falta 4 jugadores en la sala para formar las dos parejas. '
              'Ahora mismo hay $count.',
              style: Theme.of(context).textTheme.bodyMedium,
              textAlign: TextAlign.center,
            ),
            const SizedBox(height: AppSpacing.sm),
            Text(
              'Comparte el código de invitación para que se unan.',
              style: Theme.of(context).textTheme.bodySmall,
              textAlign: TextAlign.center,
            ),
          ],
        ),
      ),
    );
  }
}
