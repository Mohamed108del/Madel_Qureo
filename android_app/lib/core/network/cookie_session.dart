import 'dart:convert';
import 'package:http/http.dart' as http;

/// Standard HTTPS cookie-jar HTTP session.
/// Strictly preserves platform TLS certificate validation (no bypasses).
class CookieSession {
  final http.Client _client;
  final Map<String, String> headers;
  final Map<String, String> cookies = {};

  CookieSession({Map<String, String>? initialHeaders, http.Client? client})
      : _client = client ?? http.Client(),
        headers = Map<String, String>.from(initialHeaders ?? {});

  void setCookie(String name, String value) {
    cookies[name] = value;
  }

  void _captureCookies(http.BaseResponse resp) {
    final raw = resp.headers['set-cookie'];
    if (raw == null || raw.isEmpty) return;
    // Split multiple Set-Cookie headers safely (ignoring commas in Expires=Day, DD ...)
    final parts = raw.split(RegExp(r',(?=\s*[A-Za-z0-9_\-]+=)'));
    for (final part in parts) {
      final first = part.split(';').first.trim();
      final eq = first.indexOf('=');
      if (eq > 0) {
        final k = first.substring(0, eq).trim();
        final v = first.substring(eq + 1).trim();
        if (k.isNotEmpty) cookies[k] = v;
      }
    }
  }

  Map<String, String> _buildHeaders([Map<String, String>? extra]) {
    final merged = Map<String, String>.from(headers);
    if (extra != null) merged.addAll(extra);
    if (cookies.isNotEmpty) {
      merged['cookie'] = cookies.entries.map((e) => '${e.key}=${e.value}').join('; ');
    }
    return merged;
  }

  Future<http.Response> send(
    String method,
    String url, {
    Object? jsonBody,
    String? rawBody,
    bool followRedirects = true,
    Duration timeout = const Duration(seconds: 20),
    Map<String, String>? extraHeaders,
  }) async {
    final req = http.Request(method, Uri.parse(url));
    req.followRedirects = followRedirects;
    req.headers.addAll(_buildHeaders(extraHeaders));
    if (jsonBody != null) {
      req.body = jsonEncode(jsonBody);
    } else if (rawBody != null) {
      req.body = rawBody;
    }
    final streamed = await _client.send(req).timeout(timeout);
    _captureCookies(streamed);
    final resp = await http.Response.fromStream(streamed);
    _captureCookies(resp);
    return resp;
  }

  Future<http.Response> get(String url, {bool followRedirects = true}) =>
      send('GET', url, followRedirects: followRedirects);

  Future<http.Response> post(String url, {Object? jsonBody, String? rawBody, bool followRedirects = true}) =>
      send('POST', url, jsonBody: jsonBody, rawBody: rawBody, followRedirects: followRedirects);

  Future<http.Response> put(String url, {Object? jsonBody}) =>
      send('PUT', url, jsonBody: jsonBody);

  static dynamic safeJson(http.Response r) {
    try {
      return jsonDecode(utf8.decode(r.bodyBytes));
    } catch (_) {
      return null;
    }
  }

  void close() => _client.close();
}
