import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

/// Acceso al modo desarrollo. En builds de release no dibuja nada, así que el flujo real
/// de la app queda exactamente igual que si no existiera.
class DevEntryButton extends StatelessWidget {
  const DevEntryButton({super.key});

  @override
  Widget build(BuildContext context) {
    if (!kDebugMode) return const SizedBox.shrink();

    return TextButton.icon(
      onPressed: () => context.push('/dev'),
      icon: const Icon(Icons.science_outlined, size: 18),
      label: const Text('Modo desarrollo'),
    );
  }
}
