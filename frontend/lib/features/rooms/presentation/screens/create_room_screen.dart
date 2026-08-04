import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/network/api_exception.dart';
import '../../../../theme/theme.dart';
import '../providers/rooms_providers.dart';

class CreateRoomScreen extends ConsumerStatefulWidget {
  const CreateRoomScreen({super.key});

  @override
  ConsumerState<CreateRoomScreen> createState() => _CreateRoomScreenState();
}

class _CreateRoomScreenState extends ConsumerState<CreateRoomScreen> {
  final _formKey = GlobalKey<FormState>();
  final _roomNameController = TextEditingController();
  final _displayNameController = TextEditingController();
  final _pinController = TextEditingController();
  bool _obscurePin = true;

  @override
  void dispose() {
    _roomNameController.dispose();
    _displayNameController.dispose();
    _pinController.dispose();
    super.dispose();
  }

  void _submit() {
    if (!_formKey.currentState!.validate()) return;
    ref.read(createRoomControllerProvider.notifier).submit(
          roomName: _roomNameController.text.trim(),
          adminDisplayName: _displayNameController.text.trim(),
          adminPin: _pinController.text.trim(),
        );
  }

  @override
  Widget build(BuildContext context) {
    ref.listen(createRoomControllerProvider, (previous, next) {
      next.whenOrNull(
        data: (session) {
          if (session != null) context.go('/rooms/${session.roomId}');
        },
        error: (error, _) {
          final message = error is ApiException ? error.message : 'No se ha podido crear la sala.';
          ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(message)));
        },
      );
    });

    final state = ref.watch(createRoomControllerProvider);
    final isLoading = state.isLoading;

    return Scaffold(
      appBar: AppBar(title: const Text('Crear sala')),
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(AppSpacing.lg),
          child: Form(
            key: _formKey,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Text(
                  'Serás el admin de esta sala: podrás crear partidas, gestionar retos y ajustar puntos.',
                  style: Theme.of(context).textTheme.bodyMedium,
                ),
                const SizedBox(height: AppSpacing.lg),
                TextFormField(
                  controller: _roomNameController,
                  decoration: const InputDecoration(labelText: 'Nombre de la sala', hintText: 'p. ej. Los de siempre'),
                  textInputAction: TextInputAction.next,
                  validator: (v) => (v == null || v.trim().isEmpty) ? 'Ponle un nombre a la sala' : null,
                ),
                const SizedBox(height: AppSpacing.md),
                TextFormField(
                  controller: _displayNameController,
                  decoration: const InputDecoration(labelText: 'Tu nombre', hintText: 'Como quieres que te vean'),
                  textInputAction: TextInputAction.next,
                  validator: (v) => (v == null || v.trim().isEmpty) ? 'Introduce tu nombre' : null,
                ),
                const SizedBox(height: AppSpacing.md),
                TextFormField(
                  controller: _pinController,
                  decoration: InputDecoration(
                    labelText: 'PIN de administrador',
                    hintText: 'Al menos 4 dígitos',
                    suffixIcon: IconButton(
                      icon: Icon(_obscurePin ? Icons.visibility_outlined : Icons.visibility_off_outlined),
                      onPressed: () => setState(() => _obscurePin = !_obscurePin),
                    ),
                  ),
                  obscureText: _obscurePin,
                  keyboardType: TextInputType.number,
                  textInputAction: TextInputAction.done,
                  onFieldSubmitted: (_) => _submit(),
                  validator: (v) {
                    if (v == null || v.trim().length < 4) return 'Mínimo 4 dígitos';
                    if (!RegExp(r'^[0-9]+$').hasMatch(v.trim())) return 'Solo números';
                    return null;
                  },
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
                      : const Text('Crear sala'),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
