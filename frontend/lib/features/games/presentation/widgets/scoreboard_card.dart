import 'package:flutter/material.dart';

import '../../../../theme/theme.dart';
import '../../domain/game.dart';

/// Marcador (individual o de equipo). Destaca al líder solo cuando va realmente por
/// delante: con todo a cero, o en empate en cabeza, nadie lleva la corona.
class ScoreboardCard extends StatelessWidget {
  const ScoreboardCard({super.key, required this.title, required this.entries, required this.icon});

  final String title;
  final List<ScoreboardEntry> entries;
  final IconData icon;

  bool get _hasClearLeader {
    if (entries.length < 2) return entries.isNotEmpty && entries.first.points > 0;
    return entries.first.points > 0 && entries.first.points > entries[1].points;
  }

  @override
  Widget build(BuildContext context) {
    final tokens = context.tokens;
    final textTheme = Theme.of(context).textTheme;

    return Card(
      child: Padding(
        padding: const EdgeInsets.all(AppSpacing.md),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Icon(icon, size: 20, color: tokens.colors.primary),
                const SizedBox(width: AppSpacing.sm),
                Text(title, style: textTheme.titleMedium),
              ],
            ),
            const SizedBox(height: AppSpacing.sm),
            if (entries.isEmpty)
              Padding(
                padding: const EdgeInsets.symmetric(vertical: AppSpacing.sm),
                child: Text('Todavía no hay nada que puntuar.', style: textTheme.bodySmall),
              )
            else
              for (var i = 0; i < entries.length; i++)
                _ScoreRow(
                  position: i + 1,
                  entry: entries[i],
                  isLeader: i == 0 && _hasClearLeader,
                ),
          ],
        ),
      ),
    );
  }
}

class _ScoreRow extends StatelessWidget {
  const _ScoreRow({required this.position, required this.entry, required this.isLeader});

  final int position;
  final ScoreboardEntry entry;
  final bool isLeader;

  @override
  Widget build(BuildContext context) {
    final tokens = context.tokens;
    final textTheme = Theme.of(context).textTheme;

    return Padding(
      padding: const EdgeInsets.symmetric(vertical: AppSpacing.xs),
      child: Row(
        children: [
          SizedBox(
            width: 24,
            child: Text('$position.', style: textTheme.bodySmall),
          ),
          Expanded(
            child: Row(
              children: [
                Flexible(child: Text(entry.name, style: textTheme.bodyLarge)),
                if (isLeader) ...[
                  const SizedBox(width: AppSpacing.xs),
                  Icon(Icons.emoji_events, size: 16, color: tokens.colors.warning),
                ],
              ],
            ),
          ),
          Text(
            '${entry.points}',
            style: textTheme.titleMedium?.copyWith(color: tokens.colors.primary),
          ),
        ],
      ),
    );
  }
}
