/// Rareza de un cofre/reto. El orden de declaración es el de progresión: cada toque
/// acertado sube un escalón, y nunca se baja.
enum Rarity {
  comun('comun', 'Común', 5),
  raro('raro', 'Raro', 10),
  epico('epico', 'Épico', 20),
  legendario('legendario', 'Legendario', 35),
  mitico('mitico', 'Mítico', 60);

  const Rarity(this.apiValue, this.label, this.basePot);

  final String apiValue;
  final String label;

  /// Puntos en juego para esta rareza (el "pot" que reparte el reto).
  final int basePot;

  static Rarity fromApi(String value) =>
      Rarity.values.firstWhere((r) => r.apiValue == value, orElse: () => Rarity.comun);
}

enum ChestType {
  personal('personal'),
  bonus('bonus');

  const ChestType(this.apiValue);
  final String apiValue;

  static ChestType fromApi(String value) => value == 'bonus' ? ChestType.bonus : ChestType.personal;
}

enum ChestStatus {
  disponible('disponible'),
  reservado('reservado'),
  abierto('abierto');

  const ChestStatus(this.apiValue);
  final String apiValue;

  static ChestStatus fromApi(String value) =>
      ChestStatus.values.firstWhere((s) => s.apiValue == value, orElse: () => ChestStatus.disponible);
}

const int maxChestTaps = 4;

class Chest {
  const Chest({
    required this.id,
    required this.gameId,
    required this.type,
    required this.playerId,
    required this.status,
    required this.currentLevel,
    required this.tapsDone,
  });

  final String id;
  final String gameId;
  final ChestType type;
  final String? playerId;
  final ChestStatus status;
  final Rarity currentLevel;
  final int tapsDone;

  bool get isOpen => status == ChestStatus.abierto || tapsDone >= maxChestTaps;
  int get tapsLeft => (maxChestTaps - tapsDone).clamp(0, maxChestTaps);

  /// Un cofre bonus sin dueño todavía: lo puede reservar el primero que lo abra.
  bool get isUnclaimedBonus => type == ChestType.bonus && playerId == null;

  bool isReservedByOther(String myMembershipId) =>
      type == ChestType.bonus && playerId != null && playerId != myMembershipId && !isOpen;

  factory Chest.fromJson(Map<String, dynamic> json) => Chest(
        id: json['id'] as String,
        gameId: json['game_id'] as String,
        type: ChestType.fromApi(json['type'] as String),
        playerId: json['player_id'] as String?,
        status: ChestStatus.fromApi(json['status'] as String),
        currentLevel: Rarity.fromApi(json['current_level'] as String),
        tapsDone: json['taps_done'] as int,
      );
}

/// Resultado de un toque. `challengeInstance` solo llega en el cuarto y último toque,
/// que es cuando el servidor decide qué reto sale.
class TapResult {
  const TapResult({
    required this.chest,
    required this.leveledUp,
    required this.poolLow,
    this.challengeInstanceId,
  });

  final Chest chest;
  final bool leveledUp;
  final bool poolLow;
  final String? challengeInstanceId;

  factory TapResult.fromJson(Map<String, dynamic> json) {
    final instance = json['challenge_instance'] as Map<String, dynamic>?;
    return TapResult(
      chest: Chest.fromJson(json['chest'] as Map<String, dynamic>),
      leveledUp: json['leveled_up'] as bool,
      poolLow: (json['pool_low'] as bool?) ?? false,
      challengeInstanceId: instance?['id'] as String?,
    );
  }
}
