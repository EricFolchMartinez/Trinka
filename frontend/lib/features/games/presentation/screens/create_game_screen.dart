import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/network/api_exception.dart';
import '../../../../theme/theme.dart';
import '../providers/games_providers.dart';

class CreateGameScreen extends ConsumerStatefulWidget {
  const CreateGameScreen({super.key, required this.roomId});

  final String roomId;

  @override
  ConsumerState<CreateGameScreen> createState() => _CreateGameScreenState();
}

class _CreateGameScreenState extends ConsumerState<CreateGameScreen> {
  final _formKey = GlobalKey<FormState>();
  final _nameController = TextEditingController();

  @override
  void dispose() {
    _nameController.dispose();
    super.dispose();
  }

  void _submit() {
    if (!_formKey.currentState!.validate()) return;
    ref
        .read(createGameControllerProvider.notifier)
        .submit(roomId: widget.roomId, name: _nameController.text.trim());
  }

  @override
  Widget build(BuildContext context) {
    ref.listen(createGameControllerProvider, (previous, next) {
      next.whenOrNull(
        data: (game) {
          if (game != null) context.go('/rooms/${widget.roomId}/games/${game.id}');
        },
        error: (error, _) {
          final message = error is ApiException ? error.message : 'No se ha podido crear la partida.';
          ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(message)));
        },
      );
    });

    final isLoading = ref.watch(createGameControllerProvider).isLoading;

    return Scaffold(
      appBar: AppBar(title: const Text('Nueva partida')),
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(AppSpacing.lg),
          child: Form(
            key: _formKey,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Text(
                  'Cada partida es un viaje distinto, con sus propios equipos, cofres y marcador. '
                  'El histórico de las anteriores no se pierde.',
                  style: Theme.of(context).textTheme.bodyMedium,
                ),
                const SizedBox(height: AppSpacing.lg),
                TextFormField(
                  controller: _nameController,
                  decoration: const InputDecoration(
                    labelText: 'Nombre de la partida',
                    hintText: 'p. ej. Costa Brava Agosto 2026',
                  ),
                  textInputAction: TextInputAction.done,
                  onFieldSubmitted: (_) => _submit(),
                  validator: (v) => (v == null || v.trim().isEmpty) ? 'Ponle un nombre a la partida' : null,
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
                      : const Text('Crear partida'),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
