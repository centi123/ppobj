"""Tests for the top-level public API."""

from __future__ import annotations

import json

import ppobj
from ppobj import pp, to_dict, to_json


class TestVersion:
    def test_version_exists(self):
        assert hasattr(ppobj, "__version__")
        assert isinstance(ppobj.__version__, str)

    def test_version_format(self):
        parts = ppobj.__version__.split(".")
        assert len(parts) == 3
        assert all(p.isdigit() for p in parts)


class TestPpFunction:
    def test_pp_prints_to_stdout(self, capsys):
        pp({"hello": "world"})
        captured = capsys.readouterr()
        assert "hello" in captured.out
        assert "world" in captured.out

    def test_pp_with_indent(self, capsys):
        pp({"a": 1}, indent=4)
        captured = capsys.readouterr()
        assert '    "a"' in captured.out

    def test_pp_with_sort_keys(self, capsys):
        pp({"z": 1, "a": 2}, sort_keys=True)
        captured = capsys.readouterr()
        output = json.loads(captured.out)
        assert list(output.keys()) == ["a", "z"]


class TestToJsonFunction:
    def test_returns_string(self):
        result = to_json(42)
        assert isinstance(result, str)

    def test_valid_json(self):
        result = to_json({"key": [1, 2, 3]})
        parsed = json.loads(result)
        assert parsed == {"key": [1, 2, 3]}

    def test_indent_parameter(self):
        result = to_json({"a": 1}, indent=4)
        assert '    "a"' in result

    def test_sort_keys_parameter(self):
        result = to_json({"z": 1, "a": 2}, sort_keys=True)
        keys = list(json.loads(result).keys())
        assert keys == ["a", "z"]


class TestToDictFunction:
    def test_dict_passthrough(self):
        assert to_dict({"a": 1}) == {"a": 1}

    def test_list_passthrough(self):
        assert to_dict([1, 2, 3]) == [1, 2, 3]

    def test_none_passthrough(self):
        assert to_dict(None) is None

    def test_nested_structure(self):
        obj = {"users": [{"name": "Alice"}, {"name": "Bob"}]}
        result = to_dict(obj)
        assert result["users"][0]["name"] == "Alice"


class TestAllExports:
    def test_all_exports_importable(self):
        for name in ppobj.__all__:
            assert hasattr(ppobj, name), f"Missing export: {name}"
