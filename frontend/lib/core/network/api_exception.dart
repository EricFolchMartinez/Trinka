/// Error de la API ya traducido a un mensaje legible (extraído del `detail` que
/// devuelven los `DomainError` del backend), para que la UI no tenga que conocer
/// la forma de la respuesta HTTP.
class ApiException implements Exception {
  const ApiException({required this.statusCode, required this.message});

  /// Sin conexión / timeout / error de red antes de recibir respuesta.
  const ApiException.network(this.message) : statusCode = null;

  final int? statusCode;
  final String message;

  bool get isNetworkError => statusCode == null;

  @override
  String toString() => message;
}
