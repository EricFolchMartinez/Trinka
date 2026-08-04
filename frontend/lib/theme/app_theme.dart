import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

import 'app_theme_extension.dart';
import 'app_tokens.dart';

/// Construye el [ThemeData] de la app a partir de los tokens. Cambiar de tema visual
/// por completo es sustituir `AppThemeExtension.costaBrava` por otra paleta aquí;
/// las pantallas no necesitan tocarse.
ThemeData buildAppTheme() {
  const tokens = AppThemeExtension.costaBrava;
  final colors = tokens.colors;

  final colorScheme = ColorScheme.light(
    primary: colors.primary,
    onPrimary: colors.onPrimary,
    secondary: colors.secondary,
    onSecondary: colors.onSecondary,
    surface: colors.surface,
    onSurface: colors.onSurface,
    error: colors.error,
    onError: colors.onPrimary,
    outline: colors.outline,
  );

  final textTheme = TextTheme(
    displayLarge: GoogleFonts.getFont(AppFonts.display, fontSize: 48, fontWeight: FontWeight.w700, color: colors.onBackground),
    displayMedium: GoogleFonts.getFont(AppFonts.display, fontSize: 36, fontWeight: FontWeight.w700, color: colors.onBackground),
    headlineLarge: GoogleFonts.getFont(AppFonts.display, fontSize: 28, fontWeight: FontWeight.w600, color: colors.onBackground),
    headlineMedium: GoogleFonts.getFont(AppFonts.display, fontSize: 24, fontWeight: FontWeight.w600, color: colors.onBackground),
    titleLarge: GoogleFonts.getFont(AppFonts.display, fontSize: 20, fontWeight: FontWeight.w600, color: colors.onBackground),
    titleMedium: GoogleFonts.getFont(AppFonts.body, fontSize: 17, fontWeight: FontWeight.w600, color: colors.onBackground),
    bodyLarge: GoogleFonts.getFont(AppFonts.body, fontSize: 16, fontWeight: FontWeight.w500, color: colors.onSurface),
    bodyMedium: GoogleFonts.getFont(AppFonts.body, fontSize: 14, fontWeight: FontWeight.w500, color: colors.onSurface),
    labelLarge: GoogleFonts.getFont(AppFonts.body, fontSize: 15, fontWeight: FontWeight.w700, color: colors.onPrimary),
    labelMedium: GoogleFonts.getFont(AppFonts.body, fontSize: 13, fontWeight: FontWeight.w600, color: colors.onSurfaceMuted),
    bodySmall: GoogleFonts.getFont(AppFonts.body, fontSize: 12, fontWeight: FontWeight.w500, color: colors.onSurfaceMuted),
  );

  return ThemeData(
    useMaterial3: true,
    colorScheme: colorScheme,
    scaffoldBackgroundColor: colors.background,
    textTheme: textTheme,
    extensions: const [AppThemeExtension.costaBrava],
    appBarTheme: AppBarTheme(
      backgroundColor: colors.background,
      foregroundColor: colors.onBackground,
      elevation: 0,
      titleTextStyle: textTheme.headlineMedium,
    ),
    cardTheme: CardThemeData(
      color: colors.surface,
      elevation: 0,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(AppRadius.lg),
        side: BorderSide(color: colors.outline),
      ),
      margin: EdgeInsets.zero,
    ),
    elevatedButtonTheme: ElevatedButtonThemeData(
      style: ElevatedButton.styleFrom(
        backgroundColor: colors.primary,
        foregroundColor: colors.onPrimary,
        padding: const EdgeInsets.symmetric(horizontal: AppSpacing.lg, vertical: AppSpacing.md),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(AppRadius.pill)),
        textStyle: textTheme.labelLarge,
      ),
    ),
    filledButtonTheme: FilledButtonThemeData(
      style: FilledButton.styleFrom(
        backgroundColor: colors.secondary,
        foregroundColor: colors.onSecondary,
        padding: const EdgeInsets.symmetric(horizontal: AppSpacing.lg, vertical: AppSpacing.md),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(AppRadius.pill)),
        textStyle: textTheme.labelLarge,
      ),
    ),
    inputDecorationTheme: InputDecorationTheme(
      filled: true,
      fillColor: colors.surface,
      contentPadding: const EdgeInsets.symmetric(horizontal: AppSpacing.md, vertical: AppSpacing.md),
      border: OutlineInputBorder(
        borderRadius: BorderRadius.circular(AppRadius.md),
        borderSide: BorderSide(color: colors.outline),
      ),
      enabledBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(AppRadius.md),
        borderSide: BorderSide(color: colors.outline),
      ),
      focusedBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(AppRadius.md),
        borderSide: BorderSide(color: colors.primary, width: 2),
      ),
    ),
    snackBarTheme: SnackBarThemeData(
      backgroundColor: colors.onBackground,
      contentTextStyle: textTheme.bodyMedium?.copyWith(color: colors.surface),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(AppRadius.sm)),
      behavior: SnackBarBehavior.floating,
    ),
  );
}
