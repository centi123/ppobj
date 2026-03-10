"""Tests for PrettyPrinter class configuration and output."""

from __future__ import annotations

import io
import json

from ppobj import PrettyPrinter


class TestPrinterIndent:
    def test_default_indent(self):
        printer = PrettyPrinter()
        result = printer.to_json({"a": 1})
        parsed = json.loads(result)
        assert parsed == {"a": 1}
        # Default indent is 2
        assert '  "a"' in result

    def test_indent_4(self):
        printer = PrettyPrinter(indent=4)
        result = printer.to_json({"a": 1})
        assert '    "a"' in result

    def test_indent_override_per_call(self):
        printer = PrettyPrinter(indent=2)
        result = printer.to_json({"a": 1}, indent=4)
        assert '    "a"' in result


class TestPrinterSortKeys:
    def test_sort_keys_false(self):
        printer = PrettyPrinter(sort_keys=False)
        result = printer.to_json({"z": 1, "a": 2})
        assert isinstance(result, str)

    def test_sort_keys_true(self):
        printer = PrettyPrinter(sort_keys=True)
        result = printer.to_json({"z": 1, "a": 2})
        keys = list(json.loads(result).keys())
        assert keys == ["a", "z"]

    def test_sort_keys_override_per_call(self):
        printer = PrettyPrinter(sort_keys=False)
        result = printer.to_json({"z": 1, "a": 2}, sort_keys=True)
        keys = list(json.loads(result).keys())
        assert keys == ["a", "z"]


class TestPrinterOutput:
    def test_pp_writes_to_stdout(self, capsys):
        printer = PrettyPrinter()
        printer.pp(42)
        captured = capsys.readouterr()
        assert "42" in captured.out

    def test_pp_custom_output(self):
        buf = io.StringIO()
        printer = PrettyPrinter(output=buf)
        printer.pp({"key": "value"})
        output = buf.getvalue()
        assert "key" in output
        assert "value" in output


class TestPrinterMaxDepth:
    def test_custom_max_depth(self):
        printer = PrettyPrinter(max_depth=2)
        deep = {"a": {"b": {"c": {"d": "deep"}}}}
        result = printer.to_json(deep)
        assert "max depth" in result


class TestPrinterMaxItems:
    def test_custom_max_items(self):
        printer = PrettyPrinter(max_items=3)
        result = printer.to_dict(list(range(100)))
        assert isinstance(result, list)
        assert len(result) <= 4  # 3 items + truncation msg


class TestPrinterRegistry:
    def test_registry_accessible(self):
        printer = PrettyPrinter()
        assert printer.registry is not None

    def test_custom_handler(self):
        from ppobj._types import JsonSerializable, RecurseFn, SerializeContext
        from ppobj.handlers import BaseHandler

        class AlwaysFortyTwo(BaseHandler):
            def can_handle(self, obj: object) -> bool:
                return isinstance(obj, float)

            def serialize(
                self, obj: object, *, recurse: RecurseFn, context: SerializeContext
            ) -> JsonSerializable:
                return 42

        printer = PrettyPrinter()
        # Default behavior
        assert printer.to_dict(3.14) == 3.14

        # With custom handler — register at position 0 isn't supported,
        # but since PrimitiveHandler catches float first, we need a fresh registry
        from ppobj.handlers import HandlerRegistry
        registry = HandlerRegistry()
        registry.register(AlwaysFortyTwo())

        from ppobj.handlers.fallback_handler import FallbackHandler
        from ppobj.handlers.primitives import PrimitiveHandler
        registry.register(PrimitiveHandler())
        registry.register(FallbackHandler())

        custom_printer = PrettyPrinter(registry=registry)
        assert custom_printer.to_dict(3.14) == 42
