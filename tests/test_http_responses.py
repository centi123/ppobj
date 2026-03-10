"""Comprehensive tests for HTTP response serialization (httpx and requests)."""

from __future__ import annotations

import httpx
import requests.models

from ppobj import to_dict


def _make_requests_response(
    status_code: int = 200,
    body: bytes = b"",
    url: str = "https://example.com",
    encoding: str = "utf-8",
    headers: dict | None = None,
    reason: str | None = None,
) -> requests.models.Response:
    resp = requests.models.Response()
    resp.status_code = status_code
    resp._content = body
    resp.url = url
    resp.encoding = encoding
    if reason is not None:
        resp.reason = reason
    if headers:
        for k, v in headers.items():
            resp.headers[k] = v
    return resp


def _make_httpx_response(
    status_code: int = 200,
    text: str = "",
    url: str = "https://example.com",
    headers: dict | None = None,
) -> httpx.Response:
    return httpx.Response(
        status_code=status_code,
        text=text,
        request=httpx.Request("GET", url),
        headers=headers or {},
    )


class TestRequestsResponseSuccess:
    def test_200_json_body(self):
        resp = _make_requests_response(
            body=b'{"message": "ok"}',
            headers={"Content-Type": "application/json"},
        )
        result = to_dict(resp)
        assert result["__type__"] == "requests.Response"
        assert result["status_code"] == 200
        assert result["ok"] is True
        assert result["body"] == {"message": "ok"}

    def test_200_text_body(self):
        resp = _make_requests_response(body=b"Hello, World!")
        result = to_dict(resp)
        assert result["body"] == "Hello, World!"

    def test_200_empty_body(self):
        resp = _make_requests_response(body=b"")
        result = to_dict(resp)
        assert result["body"] == ""

    def test_url_preserved(self):
        resp = _make_requests_response(url="https://api.example.com/v2/users")
        result = to_dict(resp)
        assert result["url"] == "https://api.example.com/v2/users"

    def test_encoding(self):
        resp = _make_requests_response(encoding="latin-1")
        result = to_dict(resp)
        assert result["encoding"] == "latin-1"


class TestRequestsResponseErrors:
    def test_404_error(self):
        resp = _make_requests_response(
            status_code=404,
            body=b'{"error": "not found"}',
            reason="Not Found",
        )
        result = to_dict(resp)
        assert result["status_code"] == 404
        assert result["ok"] is False
        assert result["reason"] == "Not Found"
        assert result["body"]["error"] == "not found"

    def test_500_error(self):
        resp = _make_requests_response(
            status_code=500,
            body=b"Internal Server Error",
            reason="Internal Server Error",
        )
        result = to_dict(resp)
        assert result["status_code"] == 500
        assert result["body"] == "Internal Server Error"

    def test_401_unauthorized(self):
        resp = _make_requests_response(
            status_code=401,
            body=b'{"detail": "Authentication required"}',
        )
        result = to_dict(resp)
        assert result["status_code"] == 401
        assert result["ok"] is False

    def test_429_rate_limit(self):
        resp = _make_requests_response(
            status_code=429,
            body=b'{"retry_after": 30}',
            headers={"Retry-After": "30"},
        )
        result = to_dict(resp)
        assert result["status_code"] == 429
        assert result["headers"]["Retry-After"] == "30"


class TestRequestsResponseHeaders:
    def test_headers_serialized(self):
        resp = _make_requests_response(
            headers={
                "Content-Type": "application/json",
                "X-Request-Id": "abc-123",
                "Cache-Control": "no-cache",
            },
        )
        result = to_dict(resp)
        assert result["headers"]["Content-Type"] == "application/json"
        assert result["headers"]["X-Request-Id"] == "abc-123"


class TestRequestsResponseCookies:
    def test_cookies_serialized(self):
        resp = _make_requests_response()
        resp.cookies.set("session", "abc123")
        resp.cookies.set("theme", "dark")
        result = to_dict(resp)
        assert result["cookies"]["session"] == "abc123"
        assert result["cookies"]["theme"] == "dark"


class TestRequestsResponseRedirects:
    def test_redirect_history(self):
        redirect = _make_requests_response(
            status_code=301,
            url="https://old.example.com",
            body=b"",
        )
        final = _make_requests_response(
            status_code=200,
            url="https://new.example.com",
            body=b"final",
        )
        final.history = [redirect]
        result = to_dict(final)
        assert len(result["redirects"]) == 1
        assert result["redirects"][0]["status_code"] == 301
        assert result["redirects"][0]["url"] == "https://old.example.com"

    def test_multiple_redirects(self):
        r1 = _make_requests_response(status_code=301, url="https://a.com", body=b"")
        r2 = _make_requests_response(status_code=302, url="https://b.com", body=b"")
        final = _make_requests_response(url="https://c.com", body=b"done")
        final.history = [r1, r2]
        result = to_dict(final)
        assert len(result["redirects"]) == 2


class TestRequestsResponseBodyEdgeCases:
    def test_large_body_truncated(self):
        from ppobj import PrettyPrinter

        big_body = b"x" * 20_000
        resp = _make_requests_response(body=big_body)
        printer = PrettyPrinter(max_string_length=100)
        result = printer.to_dict(resp)
        # Body should be truncated
        assert isinstance(result["body"], str)
        assert len(result["body"]) < 20_000

    def test_binary_content(self):
        binary = bytes(range(256))
        resp = _make_requests_response(body=binary)
        result = to_dict(resp)
        # Should still produce a result (decoded with errors="replace")
        assert isinstance(result["body"], str)

    def test_unconsumed_body(self):
        resp = requests.models.Response()
        resp.status_code = 200
        # Don't set _content at all
        result = to_dict(resp)
        assert result["body"] == "<not yet consumed>"


class TestHttpxResponseSuccess:
    def test_200_json_body(self):
        resp = _make_httpx_response(
            text='{"status": "ok"}',
            headers={"content-type": "application/json"},
        )
        result = to_dict(resp)
        assert result["__type__"] == "httpx.Response"
        assert result["status_code"] == 200
        assert result["body"] == {"status": "ok"}

    def test_200_text_body(self):
        resp = _make_httpx_response(text="Hello, World!")
        result = to_dict(resp)
        assert result["body"] == "Hello, World!"

    def test_url_preserved(self):
        resp = _make_httpx_response(url="https://api.example.com/v2/data")
        result = to_dict(resp)
        assert result["url"] == "https://api.example.com/v2/data"

    def test_reason_phrase(self):
        resp = _make_httpx_response()
        result = to_dict(resp)
        assert result["reason_phrase"] == "OK"

    def test_http_version(self):
        resp = _make_httpx_response()
        result = to_dict(resp)
        assert result["http_version"] == "HTTP/1.1"


class TestHttpxResponseErrors:
    def test_404_error(self):
        resp = _make_httpx_response(status_code=404, text='{"error": "not found"}')
        result = to_dict(resp)
        assert result["status_code"] == 404

    def test_500_error(self):
        resp = _make_httpx_response(status_code=500, text="Server Error")
        result = to_dict(resp)
        assert result["status_code"] == 500
        assert result["body"] == "Server Error"

    def test_403_forbidden(self):
        resp = _make_httpx_response(
            status_code=403,
            text='{"detail": "forbidden"}',
        )
        result = to_dict(resp)
        assert result["status_code"] == 403

    def test_503_service_unavailable(self):
        resp = _make_httpx_response(status_code=503, text="Maintenance")
        result = to_dict(resp)
        assert result["status_code"] == 503


class TestHttpxResponseHeaders:
    def test_headers_serialized(self):
        resp = _make_httpx_response(
            headers={
                "content-type": "application/json",
                "x-request-id": "xyz-789",
            },
        )
        result = to_dict(resp)
        assert "content-type" in result["headers"]
        assert result["headers"]["x-request-id"] == "xyz-789"


class TestHttpxResponseStream:
    def test_stream_not_consumed(self):
        resp = httpx.Response(
            status_code=200,
            stream=httpx.ByteStream(b"streaming data"),
            request=httpx.Request("GET", "https://example.com"),
        )
        result = to_dict(resp)
        assert result["body"] == "<stream not consumed>"

    def test_stream_consumed(self):
        resp = httpx.Response(
            status_code=200,
            stream=httpx.ByteStream(b"streaming data"),
            request=httpx.Request("GET", "https://example.com"),
        )
        resp.read()  # consume the stream
        result = to_dict(resp)
        assert result["body"] == "streaming data"


class TestHttpxResponseRedirect:
    def test_redirect_flag(self):
        resp = _make_httpx_response(status_code=301)
        result = to_dict(resp)
        assert result["is_redirect"] is True

    def test_non_redirect(self):
        resp = _make_httpx_response(status_code=200)
        result = to_dict(resp)
        assert result["is_redirect"] is False
