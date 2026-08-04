import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/widgets/dev_entry_button.dart';
import '../../../../theme/theme.dart';

class WelcomeScreen extends StatelessWidget {
  const WelcomeScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final tokens = context.tokens;
    final textTheme = Theme.of(context).textTheme;

    return Scaffold(
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(AppSpacing.lg),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Icon(Icons.beach_access, size: 96, color: tokens.colors.secondary),
              const SizedBox(height: AppSpacing.md),
              Text('TripChest', style: textTheme.displayMedium, textAlign: TextAlign.center),
              const SizedBox(height: AppSpacing.sm),
              Text(
                'Retos, cofres y marcador para vuestros viajes',
                style: textTheme.bodyLarge?.copyWith(color: tokens.colors.onSurfaceMuted),
                textAlign: TextAlign.center,
              ),
              const SizedBox(height: AppSpacing.xxl),
              ElevatedButton.icon(
                onPressed: () => context.push('/rooms/create'),
                icon: const Icon(Icons.add_circle_outline),
                label: const Text('Crear una sala'),
              ),
              const SizedBox(height: AppSpacing.md),
              OutlinedButton.icon(
                onPressed: () => context.push('/rooms/join'),
                icon: const Icon(Icons.group_add_outlined),
                label: const Text('Unirme con un código'),
              ),
              const SizedBox(height: AppSpacing.lg),
              const Center(child: DevEntryButton()),
            ],
          ),
        ),
      ),
    );
  }
}
