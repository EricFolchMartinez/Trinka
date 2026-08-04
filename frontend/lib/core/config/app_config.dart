/// URL base de la API. En builds reales se sobreescribe con:
///   flutter build web --dart-define=API_BASE_URL=https://retos.ericfolch.com/api
/// En desarrollo apunta por defecto al backend local.
///
/// Se usa `127.0.0.1` y no `localhost` a propósito: en Windows, `localhost` resuelve
/// primero a IPv6 (`::1`), mientras que uvicorn escucha solo en IPv4 por defecto. Si
/// además otro servicio (p. ej. Docker Desktop) ocupa ese puerto en IPv6, el navegador
/// conecta con él en vez de con el backend y la petición muere sin respuesta.
/// El puerto 8010 evita el 8000, que Docker Desktop suele tener publicado.
class AppConfig {
  const AppConfig._();

  static const String apiBaseUrl = String.fromEnvironment(
    'API_BASE_URL',
    defaultValue: 'http://127.0.0.1:8010',
  );
}
