import 'package:flutter/material.dart';

import '../../../../theme/theme.dart';
import '../../domain/chest.dart';

/// Distintivo de rareza. El color y el icono salen de los tokens de tema, para que
/// cambiar la estética de las rarezas sea editar `app_tokens.dart` y nada más.
class RarityBadge extends StatelessWidget {
  const RarityBadge({super.key, required this.rarity, this.showPot = false});

  final Rarity rarity;
  final bool showPot;

  @override
  Widget build(BuildContext context) {
    final visual = context.tokens.rarity(rarity.apiValue);
    final textTheme = Theme.of(context).textTheme;

    return Container(
      padding: const EdgeInsets.symmetric(horizontal: AppSpacing.md, vertical: AppSpacing.sm),
      decoration: BoxDecoration(
        color: visual.color.withValues(alpha: 0.15),
        borderRadius: BorderRadius.circular(AppRadius.pill),
        border: Border.all(color: visual.color),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(visual.icon, size: 18, color: visual.color),
          const SizedBox(width: AppSpacing.sm),
          Text(
            showPot ? '${visual.label} · ${rarity.basePot} pts' : visual.label,
            style: textTheme.labelMedium?.copyWith(color: visual.color),
          ),
        ],
      ),
    );
  }
}
