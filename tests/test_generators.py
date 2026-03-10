"""Tests for generators, iterators, and lazy iterables."""

from __future__ import annotations

from ppobj import to_dict
from ppobj.constants import DEFAULT_GENERATOR_MAX_ITEMS


def finite_gen():
    yield 1
    yield 2
    yield 3


def infinite_gen():
    i = 0
    while True:
        yield i
        i += 1


class TestGenerators:
    def test_finite_generator(self):
        result = to_dict(finite_gen())
        assert result == [1, 2, 3]

    def test_infinite_generator_truncated(self):
        result = to_dict(infinite_gen())
        assert len(result) == DEFAULT_GENERATOR_MAX_ITEMS + 1  # items + truncation message
        assert result[0] == 0
        assert isinstance(result[-1], str)
        assert "truncated" in result[-1]

    def test_empty_generator(self):
        result = to_dict(x for x in [])
        assert result == []

    def test_map_object(self):
        result = to_dict(map(str, [1, 2, 3]))
        assert result == ["1", "2", "3"]

    def test_filter_object(self):
        result = to_dict(filter(lambda x: x > 2, [1, 2, 3, 4]))
        assert result == [3, 4]

    def test_zip_object(self):
        result = to_dict(zip([1, 2], ["a", "b"], strict=False))
        # zip yields tuples which are serialized as lists
        assert result == [[1, "a"], [2, "b"]]

    def test_iter_list(self):
        result = to_dict(iter([10, 20, 30]))
        assert result == [10, 20, 30]

    def test_generator_expression(self):
        result = to_dict(x * 2 for x in range(5))
        assert result == [0, 2, 4, 6, 8]
