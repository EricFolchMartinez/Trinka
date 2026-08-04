import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/network/api_exception.dart';
import '../../../../theme/theme.dart';
import '../../domain/chest.dart';

/// Tarjeta de un cofre en la pantalla de partida. Un fallo al cargarlo no rompe la
/// pantalla entera: se degrada a un aviso discreto.
class ChestTile extends ConsumerWidget {
  const ChestTile({
    super.key,
    required this.title,
    required this.subtitle,
    required this.chestAsync,
    required this.myMembershipId,
    required this.onTap,
  });

  final String title;
  final String subtitle;
  final AsyncValue<Chest> chestAsync;
  final String myMembershipId;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final tokens = context.tokens;
    final textTheme = Theme.of(context).textTheme;

    return chestAsync.when(
      loading: () => const Card(
        child: Padding(
          padding: EdgeInsets.all(AppSpacing.lg),
          child: Center(child: CircularProgressIndicator()),
        ),
      ),
      error: (error, _) => Card(
        child: Padding(
          padding: const EdgeInsets.all(AppSpacing.md),
          child: Row(
            children: [
              Icon(Icons.cloud_off_outlined, color: tokens.colors.onSurfaceMuted),
              const SizedBox(width: AppSpacing.md),
              Expanded(
                child: Text(
                  error is ApiException ? error.message : 'No se ha podido cargar el cofre.',
                  style: textTheme.bodySmall,
                ),
              ),
            ],
          ),
        ),
      ),
      data: (chest) {
        final takenByOther = chest.isReservedByOther(myMembershipId);
        final visual = tokens.rarity(chest.currentLevel.apiValue);
        final enabled = !chest.isOpen && !takenByOther;

        return Card(
          child: InkWell(
            onTap: enabled ? onTap : null,
            borderRadius: BorderRadius.circular(AppRadius.lg),
            child: Padding(
              padding: const EdgeInsets.all(AppSpacing.md),
              child: Row(
                children: [
                  Container(
                    height: 48,
                    width: 48,
                    decoration: BoxDecoration(
                      color: visual.color.withValues(alpha: 0.15),
                      shape: BoxShape.circle,
                    ),
                    child: Icon(
                      chest.isOpen ? visual.icon : Icons.card_giftcard,
                      color: enabled ? visual.color : tokens.colors.onSurfaceMuted,
                    ),
                  ),
                  const SizedBox(width: AppSpacing.md),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(title, style: textTheme.titleMedium),
                        const SizedBox(height: 2),
                        Text(
                          _statusLine(chest, takenByOther),
                          style: textTheme.bodySmall,
                        ),
                      ],
                    ),
                  ),
                  if (enabled) const Icon(Icons.chevron_right),
                ],
              ),
            ),
          ),
        );
      },
    );
  }

  String _statusLine(Chest chest, bool takenByOther) {
    if (chest.isOpen) return 'Ya abierto · ${chest.currentLevel.label}';
    if (takenByOther) return 'Otra persona lo está abriendo';
    if (chest.tapsDone > 0) return 'A medias · quedan ${chest.tapsLeft} toques';
    return subtitle;
  }
}
