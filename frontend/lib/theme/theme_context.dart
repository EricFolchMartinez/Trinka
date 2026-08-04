import 'package:flutter/material.dart';

import 'app_theme_extension.dart';

/// Atajo ergonómico: `context.tokens.colors.primary` en vez de
/// `Theme.of(context).extension<AppThemeExtension>()!.colors.primary`.
extension AppThemeContext on BuildContext {
  AppThemeExtension get tokens => Theme.of(this).extension<AppThemeExtension>()!;
}
