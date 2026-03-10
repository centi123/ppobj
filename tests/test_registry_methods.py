"""Tests for HandlerRegistry prepend, insert_before, and unregister."""

from __future__ import annotations

import pytest

from ppobj import PrettyPrinter
from ppobj._types import JsonSerializable, RecurseFn, SerializeContext
from ppobj.handlers import BaseHandler, HandlerRegistry, build_default_registry
from ppobj.handlers.primitives import PrimitiveHandler


class _IntDoubler(BaseHandler):
    """Test handler that doubles integers."""

    def can_handle(self, obj: object) -> bool:
        return isinstance(obj, int) and not isinstance(obj, bool)

    def serialize(
        self, obj: object, *, recurse: RecurseFn, context: SerializeContext
    ) -> JsonSerializable:
        return obj * 2  # type: ignore[return-value]


class _AlwaysHandler(BaseHandler):
    """Test handler that always matches."""

    def can_handle(self, obj: object) -> bool:
        return True

    def serialize(
        self, obj: object, *, recurse: RecurseFn, context: SerializeContext
    ) -> JsonSerializable:
        return "always"


class TestPrepend:

    def test_prepend_takes_priority(self) -> None:
        registry = build_default_registry()
        registry.prepend(_IntDoubler())
        handler = registry.get_handler(42)
        assert isinstance(handler, _IntDoubler)

    def test_prepend_on_empty_registry(self) -> None:
        registry = HandlerRegistry()
        registry.prepend(_AlwaysHandler())
        handler = registry.get_handler("anything")
        assert isinstance(handler, _AlwaysHandler)

    def test_prepend_with_printer(self) -> None:
        p = PrettyPrinter()
        p.registry.prepend(_IntDoubler())
        result = p.to_dict(5)
        assert result == 10


class TestInsertBefore:

    def test_insert_before_primitive(self) -> None:
        registry = build_default_registry()
        registry.insert_before(PrimitiveHandler, _IntDoubler())
        handler = registry.get_handler(42)
        assert isinstance(handler, _IntDoubler)

    def test_insert_before_missing_raises(self) -> None:
        registry = HandlerRegistry()
        with pytest.raises(ValueError, match="IntDoubler"):
            registry.insert_before(_IntDoubler, _AlwaysHandler())

    def test_insert_before_preserves_order(self) -> None:
        registry = build_default_registry()
        registry.insert_before(PrimitiveHandler, _IntDoubler())
        # Strings should still be handled by PrimitiveHandler (after IntDoubler)
        handler = registry.get_handler("hello")
        assert isinstance(handler, PrimitiveHandler)


class TestUnregister:

    def test_unregister_existing(self) -> None:
        registry = build_default_registry()
        registry.unregister(PrimitiveHandler)
        handler = registry.get_handler(42)
        # Should fall through to another handler (not PrimitiveHandler)
        assert not isinstance(handler, PrimitiveHandler)

    def test_unregister_missing_raises(self) -> None:
        registry = HandlerRegistry()
        with pytest.raises(ValueError, match="IntDoubler"):
            registry.unregister(_IntDoubler)


class TestPpReturnValue:
    """pp() should return the original object for inline debugging."""

    def test_pp_returns_object(self) -> None:
        import io

        p = PrettyPrinter(output=io.StringIO())
        obj = {"key": "value"}
        result = p.pp(obj)
        assert result is obj

    def test_module_pp_returns_object(self, capsys) -> None:
        from ppobj import pp

        obj = [1, 2, 3]
        result = pp(obj)
        assert result is obj

    def test_pp_return_usable_inline(self, capsys) -> None:
        from ppobj import pp

        data = {"x": 42}
        # Simulate inline usage
        extracted = dict(pp(data))
        assert extracted == data


class TestPformatAlias:
    """pformat should be an alias for to_json."""

    def test_pformat_exists(self) -> None:
        from ppobj import pformat
        assert callable(pformat)

    def test_pformat_same_as_to_json(self) -> None:
        from ppobj import pformat, to_json
        obj = {"hello": "world"}
        assert pformat(obj) == to_json(obj)
