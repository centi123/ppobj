"""Handler for HTTP response objects (httpx and requests).

Uses type-string matching so that httpx/requests do not need to be installed.
"""

from __future__ import annotations

import json

from ppobj._safety import get_type_key, safe_getattr
from ppobj._types import JsonSerializable, RecurseFn, SerializeContext
from ppobj.constants import (
    BYTES_PLACEHOLDER_TEMPLATE,
    HTTPX_RESPONSE_KEY,
    NOT_CONSUMED_PLACEHOLDER,
    REQUESTS_RESPONSE_KEY,
    STREAM_NOT_CONSUMED_PLACEHOLDER,
    TYPE_KEY,
)
from ppobj.handlers import BaseHandler

# Known type keys for HTTP response classes
_HTTP_TYPE_KEYS = frozenset({REQUESTS_RESPONSE_KEY, HTTPX_RESPONSE_KEY})


class HttpHandler(BaseHandler):
    """Serializes httpx.Response and requests.Response objects."""

    def can_handle(self, obj: object) -> bool:
        return get_type_key(obj) in _HTTP_TYPE_KEYS

    def serialize(
        self,
        obj: object,
        *,
        recurse: RecurseFn,
        context: SerializeContext,
    ) -> JsonSerializable:
        type_key = get_type_key(obj)
        if type_key == REQUESTS_RESPONSE_KEY:
            return self._serialize_requests_response(obj, recurse=recurse, context=context)
        return self._serialize_httpx_response(obj, recurse=recurse, context=context)

    def _serialize_requests_response(
        self,
        obj: object,
        *,
        recurse: RecurseFn,
        context: SerializeContext,
    ) -> JsonSerializable:
        result: dict[str, JsonSerializable] = {
            TYPE_KEY: "requests.Response",
            "status_code": safe_getattr(obj, "status_code"),
            "url": safe_getattr(obj, "url", default=""),
            "reason": safe_getattr(obj, "reason"),
            "ok": safe_getattr(obj, "ok"),
            "encoding": safe_getattr(obj, "encoding"),
        }

        # Headers
        result["headers"] = self._serialize_headers(obj)

        # Elapsed
        elapsed = safe_getattr(obj, "elapsed")
        if elapsed is not None:
            result["elapsed"] = str(elapsed)

        # Body — only if content has been consumed
        result["body"] = self._extract_requests_body(obj, context=context)

        # Redirect history
        history = safe_getattr(obj, "history")
        if history:
            result["redirects"] = [recurse(r) for r in history]

        # Cookies
        cookies = safe_getattr(obj, "cookies")
        if cookies is not None:
            try:
                result["cookies"] = dict(cookies)
            except Exception:
                result["cookies"] = str(cookies)

        return result

    def _serialize_httpx_response(
        self,
        obj: object,
        *,
        recurse: RecurseFn,
        context: SerializeContext,
    ) -> JsonSerializable:
        result: dict[str, JsonSerializable] = {
            TYPE_KEY: "httpx.Response",
            "status_code": safe_getattr(obj, "status_code"),
            "url": str(safe_getattr(obj, "url", default="")),
            "reason_phrase": safe_getattr(obj, "reason_phrase"),
            "http_version": safe_getattr(obj, "http_version"),
            "is_redirect": safe_getattr(obj, "is_redirect"),
        }

        # Headers
        result["headers"] = self._serialize_headers(obj)

        # Body
        result["body"] = self._extract_httpx_body(obj, context=context)

        # Elapsed
        elapsed = safe_getattr(obj, "elapsed")
        if elapsed is not None:
            result["elapsed"] = str(elapsed)

        return result

    def _serialize_headers(self, obj: object) -> JsonSerializable:
        """Convert HTTP headers to a plain dict. Works for both httpx and requests."""
        headers = safe_getattr(obj, "headers")
        if headers is None:
            return None
        try:
            return dict(headers)
        except Exception:
            return str(headers)

    def _extract_requests_body(
        self,
        obj: object,
        *,
        context: SerializeContext,
    ) -> JsonSerializable:
        """Extract body from a requests.Response, safely."""
        # Check if content is available: either _content_consumed is True
        # or _content is set directly (e.g., in tests)
        content_consumed = safe_getattr(obj, "_content_consumed", default=False)
        raw_content = safe_getattr(obj, "_content", default=False)
        if not content_consumed and not isinstance(raw_content, (bytes, bytearray)):
            return NOT_CONSUMED_PLACEHOLDER

        content = safe_getattr(obj, "content")
        if content is None:
            return None

        return self._decode_body_bytes(
            content,
            encoding=safe_getattr(obj, "encoding", default="utf-8") or "utf-8",
            context=context,
        )

    def _extract_httpx_body(
        self,
        obj: object,
        *,
        context: SerializeContext,
    ) -> JsonSerializable:
        """Extract body from an httpx.Response, safely."""
        is_stream_consumed = safe_getattr(obj, "is_stream_consumed", default=False)
        if not is_stream_consumed:
            return STREAM_NOT_CONSUMED_PLACEHOLDER

        content = safe_getattr(obj, "content")
        if content is None:
            return None

        return self._decode_body_bytes(content, encoding="utf-8", context=context)

    def _decode_body_bytes(
        self,
        content: object,
        *,
        encoding: str,
        context: SerializeContext,
    ) -> JsonSerializable:
        """Decode bytes content: try JSON parse, fall back to text, then bytes placeholder."""
        if not isinstance(content, (bytes, bytearray)):
            return str(content)

        if len(content) == 0:
            return ""

        try:
            text = content.decode(encoding, errors="replace")
        except Exception:
            return BYTES_PLACEHOLDER_TEMPLATE.format(length=len(content))

        if len(text) > context.max_string_length:
            return text[:context.max_string_length] + "..."

        # Try to parse as JSON for nicer output
        try:
            return json.loads(text)
        except (json.JSONDecodeError, ValueError):
            return text
