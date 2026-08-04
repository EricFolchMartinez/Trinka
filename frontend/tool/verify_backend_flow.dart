// Script de verificación manual (no es parte de la suite de tests): ejercita
// RoomsRepository contra un backend real en marcha, sin pasar por Flutter/widgets.
// Uso: dart run tool/verify_backend_flow.dart
import 'package:tripchest/core/network/api_client.dart';
import 'package:tripchest/core/network/api_exception.dart';
import 'package:tripchest/features/rooms/data/rooms_repository.dart';

Future<void> main() async {
  final repo = RoomsRepository(ApiClient());

  print('→ Creando sala...');
  final created = await repo.createRoom(
    name: 'Viaje verificación script',
    adminDisplayName: 'Eric',
    adminPin: '1234',
  );
  print('✓ Sala creada: ${created.roomName} (código ${created.inviteCode}), '
      'membershipId=${created.membershipId}, isAdmin=${created.isAdmin}');

  print('→ Uniendo un segundo jugador con el código...');
  final joined = await repo.joinRoom(inviteCode: created.inviteCode, displayName: 'Marta');
  print('✓ Marta se unió a "${joined.roomName}", membershipId=${joined.membershipId}, '
      'isAdmin=${joined.isAdmin}');

  print('→ Refrescando la sesión del admin (GET /rooms/mine)...');
  final refreshed = await repo.refresh(created);
  print('✓ Refresco OK: ${refreshed.roomName}');

  print('→ Probando código de invitación inexistente (debe fallar)...');
  try {
    await repo.joinRoom(inviteCode: 'ZZZZZZ', displayName: 'Nadie');
    print('✗ ERROR: debería haber lanzado ApiException');
  } on ApiException catch (e) {
    print('✓ Falló como se esperaba (${e.statusCode}): ${e.message}');
  }

  print('\nTodo verificado contra el backend real.');
}
