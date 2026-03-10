"""Tests for the width-aware compact JSON formatter."""

from __future__ import annotations

import json

from ppobj import PrettyPrinter, to_json


class TestCompactFormatting:
    """Compact mode collapses small structures onto one line."""

    def test_small_dict_compacts(self) -> None:
        result = to_json({"a": 1, "b": 2}, compact=True)
        assert result == '{"a": 1, "b": 2}'

    def test_small_list_compacts(self) -> None:
        result = to_json([1, 2, 3], compact=True)
        assert result == "[1, 2, 3]"

    def test_large_dict_expands(self) -> None:
        # A dict too wide for 80 chars should expand
        d = {f"key_{i}": f"value_{i}" for i in range(10)}
        result = to_json(d, compact=True)
        assert "\n" in result

    def test_nested_dict_with_scalar_values(self) -> None:
        result = to_json({"name": "Alice", "age": 30}, compact=True)
        assert result == '{"name": "Alice", "age": 30}'

    def test_nested_container_not_inlined(self) -> None:
        # Nested containers with containers inside should expand
        d = {"a": {"b": {"c": 1}}}
        result = to_json(d, compact=True)
        assert "\n" in result

    def test_empty_dict(self) -> None:
        assert to_json({}, compact=True) == "{}"

    def test_empty_list(self) -> None:
        assert to_json([], compact=True) == "[]"

    def test_bool_values_compact(self) -> None:
        result = to_json({"active": True, "deleted": False}, compact=True)
        assert result == '{"active": true, "deleted": false}'

    def test_null_value_compact(self) -> None:
        result = to_json({"value": None}, compact=True)
        assert result == '{"value": null}'


class TestWidthParameter:
    """The width parameter controls when structures collapse."""

    def test_narrow_width_forces_expansion(self) -> None:
        # {"a": 1, "b": 2} is 16 chars, exceeds width=10
        result = to_json({"a": 1, "b": 2}, width=10)
        assert "\n" in result

    def test_wide_width_allows_compaction(self) -> None:
        result = to_json({"a": 1, "b": 2, "c": 3}, width=200)
        assert "\n" not in result

    def test_width_on_printer(self) -> None:
        p = PrettyPrinter(width=200)
        result = p.to_json({"a": 1, "b": 2})
        assert "\n" not in result

    def test_width_override_per_call(self) -> None:
        p = PrettyPrinter(width=10)  # narrow
        # Override to wide
        result = p.to_json({"a": 1}, width=200)
        assert "\n" not in result


class TestTypeKeyOrdering:
    """__type__ key always appears first regardless of sort_keys."""

    def test_type_key_first_with_sort(self) -> None:
        from ppobj.formatter import format_json

        data = {"__type__": "MyClass", "zebra": 1, "alpha": 2}
        result = format_json(data, sort_keys=True, compact=True)
        # __type__ should come before alpha despite sorting
        type_pos = result.index('"__type__"')
        alpha_pos = result.index('"alpha"')
        assert type_pos < alpha_pos

    def test_type_key_first_expanded(self) -> None:
        from ppobj.formatter import format_json

        data = {"__type__": "MyClass", "zebra": 1, "alpha": 2}
        result = format_json(data, sort_keys=True)
        lines = result.strip().split("\n")
        # First content line should be __type__
        assert '"__type__"' in lines[1]


class TestFormatterConsistency:
    """Formatter output should be valid JSON (for JSON-compatible values)."""

    def test_primitives_valid_json(self) -> None:
        for val in [42, 3.14, "hello", True, False, None]:
            result = to_json(val)
            parsed = json.loads(result)
            assert parsed == val

    def test_dict_valid_json(self) -> None:
        d = {"key": "value", "num": 42, "flag": True}
        result = to_json(d, compact=True)
        parsed = json.loads(result)
        assert parsed == d

    def test_nested_valid_json(self) -> None:
        d = {"a": [1, 2, 3], "b": {"c": "d"}}
        result = to_json(d)
        parsed = json.loads(result)
        assert parsed == d

    def test_expanded_valid_json(self) -> None:
        d = {"a": [1, 2, 3], "b": {"c": "d"}}
        result = to_json(d, compact=True)
        parsed = json.loads(result)
        assert parsed == d

    def test_unicode_preserved(self) -> None:
        result = to_json({"emoji": "Hello"})
        assert "Hello" in result

    def test_special_chars_escaped(self) -> None:
        result = to_json("line1\nline2\ttab")
        parsed = json.loads(result)
        assert parsed == "line1\nline2\ttab"

    def test_list_of_dicts_valid_json(self) -> None:
        data = [{"a": 1}, {"b": 2}]
        result = to_json(data, compact=True)
        parsed = json.loads(result)
        assert parsed == data


class TestDefaultBehavior:
    """Default (non-compact) mode should produce indented output."""

    def test_default_expands_dict(self) -> None:
        result = to_json({"a": 1})
        assert "\n" in result
        assert "  " in result  # default indent=2

    def test_default_expands_list(self) -> None:
        result = to_json([1, 2, 3])
        assert "\n" in result

    def test_indent_4(self) -> None:
        result = to_json({"a": 1}, indent=4)
        assert "    " in result
