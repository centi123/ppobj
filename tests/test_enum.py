"""Tests for Enum types."""

from __future__ import annotations

import enum

from ppobj import to_dict


class Color(enum.Enum):
    RED = 1
    GREEN = 2
    BLUE = 3


class Priority(enum.IntEnum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3


class Permission(enum.Flag):
    READ = 1
    WRITE = 2
    EXECUTE = 4


class TestEnum:
    def test_basic_enum(self):
        result = to_dict(Color.RED)
        assert result["__type__"] == "Color"
        assert result["name"] == "RED"
        assert result["value"] == 1

    def test_int_enum(self):
        result = to_dict(Priority.HIGH)
        assert result["__type__"] == "Priority"
        assert result["name"] == "HIGH"
        assert result["value"] == 3

    def test_flag_enum(self):
        result = to_dict(Permission.READ)
        assert result["name"] == "READ"
        assert result["value"] == 1

    def test_combined_flags(self):
        combined = Permission.READ | Permission.WRITE
        result = to_dict(combined)
        assert result["value"] == 3

    def test_enum_with_string_value(self):
        class Status(enum.Enum):
            ACTIVE = "active"
            INACTIVE = "inactive"

        result = to_dict(Status.ACTIVE)
        assert result["name"] == "ACTIVE"
        assert result["value"] == "active"
