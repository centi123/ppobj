"""Tests for JSON-native primitive types (passthrough)."""

from __future__ import annotations

from ppobj import to_dict


class TestPrimitives:
    def test_none(self):
        assert to_dict(None) is None

    def test_true(self):
        assert to_dict(True) is True

    def test_false(self):
        assert to_dict(False) is False

    def test_int_zero(self):
        assert to_dict(0) == 0

    def test_int_positive(self):
        assert to_dict(42) == 42

    def test_int_negative(self):
        assert to_dict(-7) == -7

    def test_int_large(self):
        assert to_dict(10**18) == 10**18

    def test_float(self):
        assert to_dict(3.14) == 3.14

    def test_float_negative(self):
        assert to_dict(-0.5) == -0.5

    def test_string_empty(self):
        assert to_dict("") == ""

    def test_string_simple(self):
        assert to_dict("hello") == "hello"

    def test_string_unicode(self):
        assert to_dict("日本語") == "日本語"

    def test_string_with_newlines(self):
        assert to_dict("line1\nline2") == "line1\nline2"
