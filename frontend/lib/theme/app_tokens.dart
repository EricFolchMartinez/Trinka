import 'package:flutter/material.dart';

/// Única fuente de verdad para color, tipografía, espaciado y radios.
///
/// Para cambiar de tema visual por completo (p. ej. dejar "Verano / Costa Brava"),
/// basta con editar los valores de este archivo — ningún widget de `features/`
/// debe tener un color, tamaño o radio escrito a mano.

class AppColorTokens {
  const AppColorTokens({
    required this.primary,
    required this.primaryLight,
    required this.primaryDark,
    required this.secondary,
    required this.secondaryLight,
    required this.background,
    required this.surface,
    required this.surfaceVariant,
    required this.onPrimary,
    required this.onSecondary,
    required this.onBackground,
    required this.onSurface,
    required this.onSurfaceMuted,
    required this.success,
    required this.warning,
    required this.error,
    required this.outline,
  });

  final Color primary;
  final Color primaryLight;
  final Color primaryDark;
  final Color secondary;
  final Color secondaryLight;
  final Color background;
  final Color surface;
  final Color surfaceVariant;
  final Color onPrimary;
  final Color onSecondary;
  final Color onBackground;
  final Color onSurface;
  final Color onSurfaceMuted;
  final Color success;
  final Color warning;
  final Color error;
  final Color outline;
}

/// Paleta "Verano / Costa Brava": azules mediterráneos + coral, sobre fondo cálido
/// tipo arena.
const appColorsCostaBrava = AppColorTokens(
  primary: Color(0xFF1B6FA8),
  primaryLight: Color(0xFF5FA8D9),
  primaryDark: Color(0xFF0D4A75),
  secondary: Color(0xFFFF7A59),
  secondaryLight: Color(0xFFFFA48A),
  background: Color(0xFFF7F4EC),
  surface: Color(0xFFFFFFFF),
  surfaceVariant: Color(0xFFEFE8D8),
  onPrimary: Color(0xFFFFFFFF),
  onSecondary: Color(0xFFFFFFFF),
  onBackground: Color(0xFF1F2A33),
  onSurface: Color(0xFF1F2A33),
  onSurfaceMuted: Color(0xFF5C6B73),
  success: Color(0xFF4CAF7D),
  warning: Color(0xFFF2A93B),
  error: Color(0xFFD64550),
  outline: Color(0xFFD8CEB4),
);

class AppSpacing {
  const AppSpacing._();

  static const double xs = 4;
  static const double sm = 8;
  static const double md = 16;
  static const double lg = 24;
  static const double xl = 32;
  static const double xxl = 48;
}

class AppRadius {
  const AppRadius._();

  static const double sm = 8;
  static const double md = 16;
  static const double lg = 24;
  static const double pill = 999;
}

class AppFonts {
  const AppFonts._();

  /// Tipografía redondeada para titulares, puntos y cifras destacadas.
  static const String display = 'Baloo 2';

  /// Tipografía redondeada, más neutra, para cuerpo de texto y etiquetas.
  static const String body = 'Quicksand';
}

/// Rareza de reto/cofre → color e icono, con progresión de playa/verano:
/// de la arena (común) al brillo dorado (mítico).
class RarityVisual {
  const RarityVisual({required this.color, required this.icon, required this.label});

  final Color color;
  final IconData icon;
  final String label;
}

const Map<String, RarityVisual> appRarityVisuals = {
  'comun': RarityVisual(color: Color(0xFFCBBA8C), icon: Icons.grain, label: 'Común'),
  'raro': RarityVisual(color: Color(0xFF3FB6C9), icon: Icons.water, label: 'Raro'),
  'epico': RarityVisual(color: Color(0xFF1B6FA8), icon: Icons.beach_access, label: 'Épico'),
  'legendario': RarityVisual(color: Color(0xFFFF7A59), icon: Icons.wb_sunny, label: 'Legendario'),
  'mitico': RarityVisual(color: Color(0xFFE8B93F), icon: Icons.auto_awesome, label: 'Mítico'),
};
