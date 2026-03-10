"""Tests for collections module types."""

from __future__ import annotations

import collections
from collections import OrderedDict, defaultdict, deque

from ppobj import to_dict


class TestOrderedDict:
    def test_ordered_dict(self):
        od = OrderedDict([("b", 2), ("a", 1)])
        result = to_dict(od)
        assert isinstance(result, dict)
        assert list(result.keys()) == ["b", "a"]
        assert result["b"] == 2
        assert result["a"] == 1

    def test_empty_ordered_dict(self):
        result = to_dict(OrderedDict())
        assert result == {}


class TestDefaultDict:
    def test_defaultdict(self):
        dd = defaultdict(list)
        dd["fruits"].append("apple")
        dd["vegs"].append("carrot")
        result = to_dict(dd)
        assert result["fruits"] == ["apple"]
        assert result["vegs"] == ["carrot"]

    def test_empty_defaultdict(self):
        result = to_dict(defaultdict(int))
        assert result == {}


class TestCounter:
    def test_counter(self):
        c = collections.Counter("aabbbcccc")
        result = to_dict(c)
        assert result["a"] == 2
        assert result["b"] == 3
        assert result["c"] == 4

    def test_empty_counter(self):
        result = to_dict(collections.Counter())
        assert result == {}


class TestDeque:
    def test_deque(self):
        d = deque([1, 2, 3])
        result = to_dict(d)
        assert result["__type__"] == "deque"
        assert result["items"] == [1, 2, 3]
        assert result["maxlen"] is None

    def test_deque_with_maxlen(self):
        d = deque([1, 2, 3], maxlen=5)
        result = to_dict(d)
        assert result["maxlen"] == 5

    def test_empty_deque(self):
        result = to_dict(deque())
        assert result["items"] == []


class TestNamedTuple:
    def test_namedtuple(self):
        Point = collections.namedtuple("Point", ["x", "y"])
        p = Point(3, 4)
        result = to_dict(p)
        assert result == {"x": 3, "y": 4}

    def test_namedtuple_nested(self):
        Inner = collections.namedtuple("Inner", ["value"])
        Outer = collections.namedtuple("Outer", ["inner", "label"])
        obj = Outer(inner=Inner(value=42), label="test")
        result = to_dict(obj)
        assert result == {"inner": {"value": 42}, "label": "test"}

    def test_typing_namedtuple(self):
        from typing import NamedTuple

        class Color(NamedTuple):
            r: int
            g: int
            b: int

        c = Color(255, 128, 0)
        result = to_dict(c)
        assert result == {"r": 255, "g": 128, "b": 0}
