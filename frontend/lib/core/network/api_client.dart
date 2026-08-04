import 'package:dio/dio.dart';

import '../config/app_config.dart';
import 'api_exception.dart';

/// Envoltorio fino sobre Dio: centraliza base URL, timeouts y la traducción de
/// errores HTTP a [ApiException]. El token de autenticación se pasa explícitamente
/// en cada llamada (no vía interceptor global) porque la identidad en TripChest es
/// por sala — un mismo dispositivo puede tener un token de jugador distinto por cada
/// sala a la que se ha unido, y a veces también un token de admin.
class ApiClient {
  ApiClient({Dio? dio})
      : _dio = dio ??
            Dio(
              BaseOptions(
                baseUrl: AppConfig.apiBaseUrl,
                connectTimeout: const Duration(seconds: 10),
                receiveTimeout: const Duration(seconds: 10),
              ),
            );

  final Dio _dio;

  Options _options(String? token) =>
      Options(headers: token == null ? null : {'Authorization': 'Bearer $token'});

  Future<Map<String, dynamic>> get(
    String path, {
    String? token,
    Map<String, dynamic>? query,
  }) => _send(() => _dio.get(path, queryParameters: query, options: _options(token)));

  Future<List<dynamic>> getList(
    String path, {
    String? token,
    Map<String, dynamic>? query,
  }) => _sendList(() => _dio.get(path, queryParameters: query, options: _options(token)));

  Future<Map<String, dynamic>> post(String path, {Object? data, String? token}) =>
      _send(() => _dio.post(path, data: data, options: _options(token)));

  Future<Map<String, dynamic>> patch(String path, {Object? data, String? token}) =>
      _send(() => _dio.patch(path, data: data, options: _options(token)));

  Future<Map<String, dynamic>> _send(Future<Response<dynamic>> Function() request) async {
    final response = await _guarded(request);
    return Map<String, dynamic>.from(response.data as Map);
  }

  Future<List<dynamic>> _sendList(Future<Response<dynamic>> Function() request) async {
    final response = await _guarded(request);
    return List<dynamic>.from(response.data as List);
  }

  Future<Response<dynamic>> _guarded(Future<Response<dynamic>> Function() request) async {
    try {
      return await request();
    } on DioException catch (e) {
      throw _translate(e);
    }
  }

  ApiException _translate(DioException e) {
    final response = e.response;
    if (response == null) {
      return ApiException.network(_networkMessage(e));
    }

    final data = response.data;
    final detail = data is Map && data['detail'] is String
        ? data['detail'] as String
        : 'Error inesperado del servidor (${response.statusCode}).';
    return ApiException(statusCode: response.statusCode, message: detail);
  }

  /// Incluye siempre la URL del servidor: un fallo de conexión casi nunca es "no tienes
  /// internet", sino que el backend no está levantado o se está apuntando al sitio
  /// equivocado, y sin la URL a la vista eso es muy difícil de diagnosticar.
  String _networkMessage(DioException e) {
    final server = AppConfig.apiBaseUrl;
    switch (e.type) {
      case DioExceptionType.connectionTimeout:
      case DioExceptionType.sendTimeout:
      case DioExceptionType.receiveTimeout:
        return 'El servidor ($server) está tardando en responder.';
      case DioExceptionType.connectionError:
        return 'No se ha podido conectar con el servidor ($server). '
            'Comprueba que está levantado y que la app apunta a la dirección correcta.';
      default:
        return 'Error de red inesperado al contactar con $server.';
    }
  }
}
