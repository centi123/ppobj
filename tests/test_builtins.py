"""Tests for built-in non-primitive types: set, frozenset, bytes, complex, range, memoryview."""

from __future__ import annotations

from ppobj import to_dict


class TestSet:
    def test_empty_set(self):
        result = to_dict(set())
        assert result["__type__"] == "set"
        assert result["length"] == 0
        assert result["items"] == []

    def test_int_set(self):
        result = to_dict({1, 2, 3})
        assert result["__type__"] == "set"
        assert result["length"] == 3
        assert sorted(result["items"]) == [1, 2, 3]

    def test_string_set(self):
        result = to_dict({"a", "b"})
        assert result["__type__"] == "set"
        assert result["length"] == 2
        assert sorted(result["items"]) == ["a", "b"]


class TestFrozenset:
    def test_empty_frozenset(self):
        result = to_dict(frozenset())
        assert result["__type__"] == "frozenset"
        assert result["items"] == []

    def test_frozenset(self):
        result = to_dict(frozenset({10, 20}))
        assert result["__type__"] == "frozenset"
        assert result["length"] == 2
        assert sorted(result["items"]) == [10, 20]


class TestBytes:
    def test_empty_bytes(self):
        result = to_dict(b"")
        assert result["__type__"] == "bytes"
        assert result["length"] == 0

    def test_short_bytes(self):
        result = to_dict(b"\x01\x02\x03")
        assert result["__type__"] == "bytes"
        assert result["length"] == 3
        assert result["preview"] == "010203"

    def test_long_bytes_preview_truncated(self):
        data = bytes(range(256))
        result = to_dict(data)
        assert result["length"] == 256
        # Preview should be first 64 bytes
        assert len(result["preview"]) == 128  # 64 bytes = 128 hex chars


class TestBytearray:
    def test_bytearray(self):
        result = to_dict(bytearray(b"hello"))
        assert result["__type__"] == "bytearray"
        assert result["length"] == 5


class TestMemoryview:
    def test_memoryview(self):
        data = b"hello"
        result = to_dict(memoryview(data))
        assert result["__type__"] == "memoryview"
        assert result["length"] == 5
        assert result["format"] == "B"


class TestComplex:
    def test_complex(self):
        result = to_dict(complex(3, 4))
        assert result == {"real": 3.0, "imag": 4.0}

    def test_complex_zero(self):
        result = to_dict(complex(0, 0))
        assert result == {"real": 0.0, "imag": 0.0}

    def test_complex_negative(self):
        result = to_dict(complex(-1, -2))
        assert result == {"real": -1.0, "imag": -2.0}


class TestRange:
    def test_range_simple(self):
        result = to_dict(range(10))
        assert result == {"__type__": "range", "start": 0, "stop": 10, "step": 1}

    def test_range_with_step(self):
        result = to_dict(range(0, 100, 5))
        assert result == {"__type__": "range", "start": 0, "stop": 100, "step": 5}

    def test_range_negative(self):
        result = to_dict(range(10, 0, -1))
        assert result == {"__type__": "range", "start": 10, "stop": 0, "step": -1}
