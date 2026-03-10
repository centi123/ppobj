"""Tests for circular reference detection and depth limits."""

from __future__ import annotations

from ppobj import PrettyPrinter, to_dict


class TestCircularDicts:
    def test_self_referencing_dict(self, circular_dict):
        result = to_dict(circular_dict)
        assert result["key"] == "value"
        assert "circular reference" in result["self"]

    def test_mutual_reference_dicts(self):
        a: dict = {"name": "a"}
        b: dict = {"name": "b"}
        a["ref"] = b
        b["ref"] = a
        result = to_dict(a)
        assert result["name"] == "a"
        assert result["ref"]["name"] == "b"
        assert "circular reference" in result["ref"]["ref"]


class TestCircularLists:
    def test_self_referencing_list(self, circular_list):
        result = to_dict(circular_list)
        assert result[0] == 1
        assert result[1] == 2
        assert result[2] == 3
        assert "circular reference" in result[3]


class TestCircularObjects:
    def test_mutual_reference_nodes(self, mutual_ref_nodes):
        a, b = mutual_ref_nodes
        result = to_dict(a)
        assert result["name"] == "A"
        assert result["children"][0]["name"] == "B"
        # B's child reference back to A should be caught
        assert "circular reference" in str(result["children"][0]["children"][0])


class TestDepthLimits:
    def test_max_depth_exceeded(self):
        printer = PrettyPrinter(max_depth=3)
        # Build a deeply nested dict
        obj: dict = {"level": 0}
        current = obj
        for i in range(1, 10):
            child: dict = {"level": i}
            current["child"] = child
            current = child

        result = printer.to_dict(obj)
        # Should not crash, and at some depth should contain max depth message
        assert result["level"] == 0
        json_str = printer.to_json(obj)
        assert "max depth" in json_str

    def test_exactly_at_max_depth(self):
        printer = PrettyPrinter(max_depth=5)
        obj = {"a": {"b": {"c": "deep"}}}
        result = printer.to_dict(obj)
        assert result["a"]["b"]["c"] == "deep"
