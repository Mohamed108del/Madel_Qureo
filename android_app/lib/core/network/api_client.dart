import 'dart:convert';
import 'package:http/http.dart' as http;
import '../config/app_config.dart';

class ApiException implements Exception {
  final int statusCode;
  final String message;
  const ApiException(this.statusCode, this.message);

  @override
  String toString() => message;
}

/// Strictly uses standard platform TLS/HTTPS verification.
/// No certificate validation bypasses are permitted.
class ApiClient {
  final String baseUrl;
  final http.Client _http;
  String? _token;

  ApiClient({String? baseUrl, http.Client? client})
      : baseUrl = (baseUrl ?? AppConfig.apiBaseUrl).replaceAll(RegExp(r'/+$'), ''),
        _http = client ?? http.Client();

  void setToken(String? token) => _token = token;

  Map<String, String> _headers() {
    final map = <String, String>{
      'Content-Type': 'application/json',
      'Accept': 'application/json',
    };
    if (_token != null && _token!.isNotEmpty) {
      map['Authorization'] = 'Bearer $_token';
    }
    return map;
  }

  Future<Map<String, dynamic>> getJson(String path) async {
    final uri = Uri.parse('$baseUrl$path');
    final resp = await _http.get(uri, headers: _headers()).timeout(const Duration(seconds: 20));
    return _decode(resp);
  }

  Future<Map<String, dynamic>> postJson(String path, Map<String, dynamic> body) async {
    final uri = Uri.parse('$baseUrl$path');
    final resp = await _http
        .post(uri, headers: _headers(), body: jsonEncode(body))
        .timeout(const Duration(seconds: 25));
    return _decode(resp);
  }

  Map<String, dynamic> _decode(http.Response resp) {
    Map<String, dynamic> parsed = {};
    try {
      final raw = jsonDecode(utf8.decode(resp.bodyBytes));
      if (raw is Map<String, dynamic>) parsed = raw;
    } catch (_) {}
    if (resp.statusCode < 200 || resp.statusCode >= 300) {
      final msg = parsed['detail']?.toString() ?? 'Request failed (${resp.statusCode})';
      throw ApiException(resp.statusCode, msg);
    }
    return parsed;
  }
}
