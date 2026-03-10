"""Tests for dataclass instances."""

from __future__ import annotations

from dataclasses import dataclass, field

from ppobj import to_dict


class TestDataclass:
    def test_simple_dataclass(self, simple_user):
        result = to_dict(simple_user)
        assert result == {"name": "Alice", "email": "alice@example.com", "age": 30}

    def test_nested_dataclass(self, nested_user):
        result = to_dict(nested_user)
        assert result["user"]["name"] == "Bob"
        assert result["address"]["city"] == "Springfield"

    def test_dataclass_with_defaults(self):
        @dataclass
        class Config:
            debug: bool = False
            retries: int = 3
            tags: list = field(default_factory=list)

        result = to_dict(Config())
        assert result == {"debug": False, "retries": 3, "tags": []}

    def test_frozen_dataclass(self):
        @dataclass(frozen=True)
        class Immutable:
            x: int
            y: int

        result = to_dict(Immutable(1, 2))
        assert result == {"x": 1, "y": 2}

    def test_slotted_dataclass(self):
        @dataclass(slots=True)
        class Slotted:
            name: str
            value: float

        result = to_dict(Slotted("test", 3.14))
        assert result == {"name": "test", "value": 3.14}

    def test_dataclass_with_nested_list(self):
        @dataclass
        class Team:
            name: str
            members: list

        result = to_dict(Team("dev", ["Alice", "Bob"]))
        assert result == {"name": "dev", "members": ["Alice", "Bob"]}

    def test_dataclass_class_itself_not_handled(self):
        """The dataclass *class* (not an instance) should not be handled as a dataclass."""

        @dataclass
        class Foo:
            x: int

        result = to_dict(Foo)
        # Should fall through to fallback, not crash
        assert isinstance(result, (str, dict))
