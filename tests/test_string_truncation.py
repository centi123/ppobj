"""Tests for max_string_length enforcement in PrimitiveHandler."""

from __future__ import annotations

from ppobj import PrettyPrinter, to_dict


class TestStringTruncation:
    """Strings exceeding max_string_length are truncated."""

    def test_short_string_unchanged(self) -> None:
        result = to_dict("hello")
        assert result == "hello"

    def test_long_string_truncated(self) -> None:
        p = PrettyPrinter(max_string_length=20)
        long_str = "a" * 100
        result = p.to_dict(long_str)
        assert isinstance(result, str)
        assert len(result) < 100
        assert "truncated" in result

    def test_string_at_limit_not_truncated(self) -> None:
        p = PrettyPrinter(max_string_length=10)
        result = p.to_dict("a" * 10)
        assert result == "a" * 10

    def test_string_over_limit_truncated(self) -> None:
        p = PrettyPrinter(max_string_length=10)
        result = p.to_dict("a" * 11)
        assert isinstance(result, str)
        assert "truncated" in result
        assert result.startswith("a" * 10)

    def test_truncation_message_includes_length(self) -> None:
        p = PrettyPrinter(max_string_length=5)
        result = p.to_dict("a" * 50)
        assert isinstance(result, str)
        assert "50" in result  # original length mentioned

    def test_string_in_dict_truncated(self) -> None:
        p = PrettyPrinter(max_string_length=10)
        obj = {"data": "x" * 100}
        result = p.to_dict(obj)
        assert isinstance(result, dict)
        assert "truncated" in str(result["data"])

    def test_default_max_string_length(self) -> None:
        # Default is 10,000 — strings under that should pass through
        result = to_dict("a" * 9999)
        assert result == "a" * 9999

    def test_default_truncates_very_long(self) -> None:
        result = to_dict("a" * 20000)
        assert isinstance(result, str)
        assert "truncated" in result
