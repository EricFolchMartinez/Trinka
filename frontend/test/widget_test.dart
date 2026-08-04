import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'package:tripchest/app.dart';
import 'package:tripchest/core/providers.dart';

void main() {
  testWidgets('sin salas guardadas, arranca en la pantalla de bienvenida', (tester) async {
    SharedPreferences.setMockInitialValues({});
    final prefs = await SharedPreferences.getInstance();

    await tester.pumpWidget(
      ProviderScope(
        overrides: [sharedPreferencesProvider.overrideWithValue(prefs)],
        child: const TripChestApp(),
      ),
    );
    await tester.pumpAndSettle();

    expect(find.text('TripChest'), findsOneWidget);
    expect(find.text('Crear una sala'), findsOneWidget);
    expect(find.text('Unirme con un código'), findsOneWidget);
  });
}
