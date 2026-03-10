"""Tests for edge cases and unusual objects."""

from __future__ import annotations

import pathlib
import re
import uuid
from decimal import Decimal

from ppobj import PrettyPrinter, to_dict, to_json


class TestTypeObjects:
    def test_class_itself(self):
        result = to_dict(int)
        assert isinstance(result, (str, dict))

    def test_custom_class(self):
        class MyClass:
            pass

        result = to_dict(MyClass)
        assert isinstance(result, (str, dict))


class TestCallables:
    def test_lambda(self):
        result = to_dict(lambda x: x)
        assert isinstance(result, (str, dict))

    def test_function(self):
        def my_func():
            pass

        result = to_dict(my_func)
        assert isinstance(result, (str, dict))

    def test_builtin_function(self):
        result = to_dict(len)
        assert isinstance(result, (str, dict))


class TestStdlibTypes:
    def test_path(self):
        result = to_dict(pathlib.Path("/home/user/file.txt"))
        assert result == "/home/user/file.txt"

    def test_path_relative(self):
        result = to_dict(pathlib.PurePosixPath("src/main.py"))
        assert result == "src/main.py"

    def test_uuid(self):
        u = uuid.UUID("12345678-1234-5678-1234-567812345678")
        result = to_dict(u)
        assert result == "12345678-1234-5678-1234-567812345678"

    def test_decimal(self):
        result = to_dict(Decimal("3.14"))
        assert result == 3.14

    def test_decimal_infinity(self):
        result = to_dict(Decimal("Infinity"))
        assert result == "Infinity"

    def test_decimal_nan(self):
        result = to_dict(Decimal("NaN"))
        assert result == "NaN"

    def test_regex_pattern(self):
        pattern = re.compile(r"\d{3}-\d{4}", re.IGNORECASE)
        result = to_dict(pattern)
        assert result["__type__"] == "re.Pattern"
        assert result["pattern"] == r"\d{3}-\d{4}"
        assert result["flags"] & re.IGNORECASE


class TestContainerEdgeCases:
    def test_empty_dict(self):
        assert to_dict({}) == {}

    def test_empty_list(self):
        assert to_dict([]) == []

    def test_empty_tuple(self):
        assert to_dict(()) == []

    def test_nested_empty(self):
        result = to_dict({"a": [], "b": {}, "c": None})
        assert result == {"a": [], "b": {}, "c": None}

    def test_dict_with_non_string_keys(self):
        result = to_dict({1: "one", 2: "two"})
        assert result == {"1": "one", "2": "two"}

    def test_deeply_nested_dict(self):
        obj: dict = {}
        current = obj
        for _i in range(50):
            child: dict = {}
            current["nested"] = child
            current = child
        current["leaf"] = "deep"
        # Should not crash, even with deep nesting
        result = to_json(obj)
        assert isinstance(result, str)

    def test_large_dict_truncated(self):
        printer = PrettyPrinter(max_items=5)
        big = {f"key_{i}": i for i in range(100)}
        result = printer.to_dict(big)
        assert isinstance(result, dict)
        # Should have 5 items + truncation marker
        assert len(result) <= 6

    def test_large_list_truncated(self):
        printer = PrettyPrinter(max_items=10)
        big = list(range(1000))
        result = printer.to_dict(big)
        assert isinstance(result, list)
        assert len(result) <= 11  # 10 items + truncation message

    def test_tuple_serialized_as_list(self):
        result = to_dict((1, 2, 3))
        assert result == [1, 2, 3]


class TestMixedTypes:
    def test_complex_nested_structure(self):
        import datetime
        import enum
        from dataclasses import dataclass

        class Status(enum.Enum):
            ACTIVE = "active"

        @dataclass
        class Record:
            id: int
            status: Status
            created: datetime.datetime
            tags: set

        obj = Record(
            id=1,
            status=Status.ACTIVE,
            created=datetime.datetime(2024, 1, 1, 12, 0),
            tags={"python", "test"},
        )
        result = to_dict(obj)
        assert result["id"] == 1
        assert result["status"]["name"] == "ACTIVE"
        assert result["created"] == "2024-01-01T12:00:00"
        assert result["tags"]["__type__"] == "set"


class TestNoneAndBoolEdgeCases:
    def test_none_in_dict(self):
        result = to_dict({"value": None})
        assert result == {"value": None}

    def test_false_in_dict(self):
        result = to_dict({"flag": False})
        assert result == {"flag": False}

    def test_zero_in_list(self):
        result = to_dict([0, "", None, False])
        assert result == [0, "", None, False]
