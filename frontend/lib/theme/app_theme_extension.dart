import 'package:flutter/material.dart';

import 'app_tokens.dart';

/// Envuelve los tokens de color y rareza en un [ThemeExtension], para que estén
/// disponibles vía `Theme.of(context).extension<AppThemeExtension>()` (o el atajo
/// `context.tokens`, ver `theme_context.dart`), con interpolación automática en
/// las transiciones de tema.
///
/// El espaciado y los radios (`AppSpacing`, `AppRadius`) no varían entre temas, así
/// que se consultan directamente como constantes estáticas, sin pasar por aquí.
class AppThemeExtension extends ThemeExtension<AppThemeExtension> {
  const AppThemeExtension({required this.colors, required this.rarityVisuals});

  final AppColorTokens colors;
  final Map<String, RarityVisual> rarityVisuals;

  static const costaBrava = AppThemeExtension(
    colors: appColorsCostaBrava,
    rarityVisuals: appRarityVisuals,
  );

  RarityVisual rarity(String key) => rarityVisuals[key] ?? rarityVisuals.values.first;

  @override
  AppThemeExtension copyWith({AppColorTokens? colors, Map<String, RarityVisual>? rarityVisuals}) {
    return AppThemeExtension(
      colors: colors ?? this.colors,
      rarityVisuals: rarityVisuals ?? this.rarityVisuals,
    );
  }

  @override
  AppThemeExtension lerp(ThemeExtension<AppThemeExtension>? other, double t) {
    if (other is! AppThemeExtension) return this;
    // Los tokens son discretos (paleta con nombre), no interpolamos color a color:
    // en t < 0.5 se mantiene el tema de origen, evitando colores intermedios "sucios".
    return t < 0.5 ? this : other;
  }
}
