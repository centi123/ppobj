"""Tests for custom/arbitrary objects."""

from __future__ import annotations

from ppobj import to_dict

from .conftest import Node, PlainObject, SlottedPoint


class TestDictBasedObjects:
    def test_plain_object(self):
        obj = PlainObject("test", 42)
        result = to_dict(obj)
        assert result["name"] == "test"
        assert result["value"] == 42

    def test_object_with_nested_objects(self):
        class Outer:
            def __init__(self):
                self.inner = PlainObject("nested", 99)

        result = to_dict(Outer())
        assert result["inner"]["name"] == "nested"

    def test_object_skips_private_attrs(self):
        class WithPrivate:
            def __init__(self):
                self.public = "visible"
                self._private = "hidden"
                self.__dunder_like = "also hidden"

        result = to_dict(WithPrivate())
        assert "public" in result
        assert "_private" not in result


class TestSlottedObjects:
    def test_slotted_object(self):
        p = SlottedPoint(1.0, 2.0, "origin")
        result = to_dict(p)
        assert result["x"] == 1.0
        assert result["y"] == 2.0
        assert result["label"] == "origin"


class TestNoPublicAttrs:
    def test_object_with_only_private_attrs(self):
        class Private:
            def __init__(self):
                self._data = "secret"

        result = to_dict(Private())
        # Should produce some representation, not crash
        assert isinstance(result, (str, dict, list))


class TestProblematicObjects:
    def test_property_that_raises(self):
        class Explosive:
            def __init__(self):
                self.safe_attr = "ok"

            @property
            def dangerous(self):
                raise RuntimeError("boom")

        obj = Explosive()
        result = to_dict(obj)
        # Should serialize the safe attr at minimum, not crash
        assert result["safe_attr"] == "ok"

    def test_repr_that_raises(self):
        class BadRepr:
            def __repr__(self):
                raise RuntimeError("repr failed")

        result = to_dict(BadRepr())
        # Should not crash, produces some result
        assert isinstance(result, (str, dict))

    def test_len_that_raises(self):
        class BadLen:
            def __len__(self):
                raise RuntimeError("len failed")

        result = to_dict(BadLen())
        assert isinstance(result, (str, dict))


class TestNodeTree:
    def test_simple_tree(self):
        root = Node("root")
        child1 = Node("child1")
        child2 = Node("child2")
        root.children = [child1, child2]

        result = to_dict(root)
        assert result["name"] == "root"
        assert len(result["children"]) == 2
        assert result["children"][0]["name"] == "child1"
