"""Integration tests with real HTTP requests.

These tests make actual network calls. They are marked with @pytest.mark.network
so they can be skipped in offline environments:
    pytest -m "not network"
"""

from __future__ import annotations

import json

import httpx
import pytest
import requests

from ppobj import to_dict, to_json

pytestmark = pytest.mark.network

# Shared client to avoid SSL issues in some environments
_httpx_client = httpx.Client(verify=False)
_requests_session = requests.Session()
_requests_session.verify = False


class TestRealHttpxRequests:
    """Test ppobj with real httpx responses."""

    def test_json_api(self):
        resp = _httpx_client.get("https://httpbin.org/json")
        result = to_dict(resp)
        assert result["__type__"] == "httpx.Response"
        assert result["status_code"] == 200
        assert isinstance(result["body"], dict)
        json_str = to_json(resp)
        parsed = json.loads(json_str)
        assert parsed["status_code"] == 200

    def test_html_page(self):
        resp = _httpx_client.get("https://httpbin.org/html")
        result = to_dict(resp)
        assert result["status_code"] == 200
        assert isinstance(result["body"], str)
        assert "Herman Melville" in result["body"]

    def test_404_page(self):
        resp = _httpx_client.get("https://httpbin.org/status/404")
        result = to_dict(resp)
        assert result["status_code"] == 404

    def test_redirect_chain(self):
        resp = _httpx_client.get("https://httpbin.org/redirect/2", follow_redirects=True)
        result = to_dict(resp)
        assert result["status_code"] == 200

    def test_custom_headers_in_response(self):
        resp = _httpx_client.get(
            "https://httpbin.org/response-headers",
            params={"X-Custom": "test-value"},
        )
        result = to_dict(resp)
        assert result["status_code"] == 200
        assert "headers" in result

    def test_large_response(self):
        resp = _httpx_client.get("https://httpbin.org/bytes/5000")
        result = to_dict(resp)
        assert result["status_code"] == 200
        assert "body" in result

    def test_gzip_response(self):
        resp = _httpx_client.get("https://httpbin.org/gzip")
        result = to_dict(resp)
        assert result["status_code"] == 200
        assert isinstance(result["body"], dict)
        assert result["body"]["gzipped"] is True

    def test_utf8_response(self):
        resp = _httpx_client.get("https://httpbin.org/encoding/utf8")
        result = to_dict(resp)
        assert result["status_code"] == 200
        assert isinstance(result["body"], str)

    def test_post_with_json_body(self):
        resp = _httpx_client.post("https://httpbin.org/post", json={"key": "value"})
        result = to_dict(resp)
        assert result["status_code"] == 200
        assert result["body"]["json"] == {"key": "value"}


class TestRealRequestsRequests:
    """Test ppobj with real requests responses."""

    def test_json_api(self):
        resp = _requests_session.get("https://httpbin.org/json")
        result = to_dict(resp)
        assert result["__type__"] == "requests.Response"
        assert result["status_code"] == 200
        assert isinstance(result["body"], dict)

    def test_html_page(self):
        resp = _requests_session.get("https://httpbin.org/html")
        result = to_dict(resp)
        assert result["status_code"] == 200
        assert isinstance(result["body"], str)

    def test_404_page(self):
        resp = _requests_session.get("https://httpbin.org/status/404")
        result = to_dict(resp)
        assert result["status_code"] == 404

    def test_redirect_chain(self):
        resp = _requests_session.get("https://httpbin.org/redirect/3")
        result = to_dict(resp)
        assert result["status_code"] == 200
        assert "redirects" in result
        assert len(result["redirects"]) == 3

    def test_post_form_data(self):
        resp = _requests_session.post(
            "https://httpbin.org/post",
            data={"username": "test", "password": "secret"},
        )
        result = to_dict(resp)
        assert result["status_code"] == 200
        assert result["body"]["form"] == {"username": "test", "password": "secret"}

    def test_cookies_in_response(self):
        resp = _requests_session.get(
            "https://httpbin.org/cookies/set",
            params={"session": "abc123"},
            allow_redirects=True,
        )
        result = to_dict(resp)
        assert result["status_code"] == 200

    def test_custom_headers(self):
        resp = _requests_session.get(
            "https://httpbin.org/headers",
            headers={"X-Test": "hello"},
        )
        result = to_dict(resp)
        assert result["status_code"] == 200
        assert result["body"]["headers"]["X-Test"] == "hello"


class TestBadSSLResponses:
    """Test with badssl.com — various SSL/TLS error conditions."""

    def test_expired_cert_httpx(self):
        try:
            httpx.get("https://expired.badssl.com/")
            result = None
        except Exception as exc:
            result = to_dict(exc)
        if result is not None:
            assert isinstance(result, (dict, str))
            json_str = to_json(result)
            assert isinstance(json_str, str)

    def test_expired_cert_requests(self):
        try:
            requests.get("https://expired.badssl.com/")
            result = None
        except Exception as exc:
            result = to_dict(exc)
        if result is not None:
            assert isinstance(result, (dict, str))

    def test_wrong_host_cert(self):
        try:
            httpx.get("https://wrong.host.badssl.com/")
            result = None
        except Exception as exc:
            result = to_dict(exc)
        if result is not None:
            assert isinstance(result, (dict, str))

    def test_self_signed_cert(self):
        try:
            httpx.get("https://self-signed.badssl.com/")
            result = None
        except Exception as exc:
            result = to_dict(exc)
        if result is not None:
            assert isinstance(result, (dict, str))

    def test_valid_ssl_httpx(self):
        resp = _httpx_client.get("https://badssl.com/")
        result = to_dict(resp)
        assert result["status_code"] == 200
        assert isinstance(result["body"], str)

    def test_incomplete_chain_httpx(self):
        try:
            httpx.get("https://incomplete-chain.badssl.com/")
            result = None
        except Exception as exc:
            result = to_dict(exc)
        if result is not None:
            json_str = to_json(result)
            assert isinstance(json_str, str)


class TestConnectionErrors:
    """Test serialization of connection-related exceptions."""

    def test_connection_refused_httpx(self):
        try:
            httpx.get("http://localhost:1", timeout=2)
        except Exception as exc:
            result = to_dict(exc)
            assert isinstance(result, (dict, str))
            json_str = to_json(exc)
            assert isinstance(json_str, str)

    def test_timeout_httpx(self):
        try:
            httpx.get("https://httpbin.org/delay/10", timeout=1)
        except Exception as exc:
            result = to_dict(exc)
            assert isinstance(result, (dict, str))

    def test_dns_failure_httpx(self):
        try:
            httpx.get("https://this-domain-does-not-exist-12345.com", timeout=5)
        except Exception as exc:
            result = to_dict(exc)
            assert isinstance(result, (dict, str))

    def test_connection_refused_requests(self):
        try:
            requests.get("http://localhost:1", timeout=2)
        except Exception as exc:
            result = to_dict(exc)
            assert isinstance(result, (dict, str))

    def test_timeout_requests(self):
        try:
            requests.get("https://httpbin.org/delay/10", timeout=1)
        except Exception as exc:
            result = to_dict(exc)
            assert isinstance(result, (dict, str))
