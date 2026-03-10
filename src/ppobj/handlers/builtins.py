"""Handler for built-in non-primitive types: set, frozenset, bytes, complex, range."""

from __future__ import annotations

from itertools import islice

from ppobj._types import JsonSerializable, RecurseFn, SerializeContext
from ppobj.constants import DEFAULT_BYTES_PREVIEW_LENGTH, TYPE_KEY
from ppobj.handlers import BaseHandler

_HANDLED_TYPES = (set, frozenset, bytes, bytearray, memoryview, complex, range)


class BuiltinsHandler(BaseHandler):
    """Serializes set, frozenset, bytes, bytearray, memoryview, complex, and range."""

    def can_handle(self, obj: object) -> bool:
        return isinstance(obj, _HANDLED_TYPES)

    def serialize(
        self,
        obj: object,
        *,
        recurse: RecurseFn,
        context: SerializeContext,
    ) -> JsonSerializable:
        if isinstance(obj, (set, frozenset)):
            return self._serialize_set(obj, recurse=recurse, context=context)
        if isinstance(obj, (bytes, bytearray)):
            return self._serialize_bytes(obj)
        if isinstance(obj, memoryview):
            return self._serialize_memoryview(obj)
        if isinstance(obj, complex):
            return self._serialize_complex(obj)
        if isinstance(obj, range):
            return self._serialize_range(obj)
        return str(obj)  # pragma: no cover

    def _serialize_set(
        self,
        obj: set | frozenset,  # type: ignore[type-arg]
        *,
        recurse: RecurseFn,
        context: SerializeContext,
    ) -> JsonSerializable:
        type_name = type(obj).__qualname__
        items = [recurse(item) for item in islice(obj, context.max_items)]
        result: dict[str, JsonSerializable] = {
            TYPE_KEY: type_name,
            "length": len(obj),
            "items": items,
        }
        return result

    def _serialize_bytes(self, obj: bytes | bytearray) -> JsonSerializable:
        length = len(obj)
        result: dict[str, JsonSerializable] = {
            TYPE_KEY: type(obj).__qualname__,
            "length": length,
        }
        if length > 0:
            preview_bytes = bytes(obj[:DEFAULT_BYTES_PREVIEW_LENGTH])
            result["preview"] = preview_bytes.hex()
        return result

    def _serialize_memoryview(self, obj: memoryview) -> JsonSerializable:
        return {
            TYPE_KEY: "memoryview",
            "length": len(obj),
            "format": obj.format,
            "itemsize": obj.itemsize,
        }

    def _serialize_complex(self, obj: complex) -> JsonSerializable:
        return {"real": obj.real, "imag": obj.imag}

    def _serialize_range(self, obj: range) -> JsonSerializable:
        return {
            TYPE_KEY: "range",
            "start": obj.start,
            "stop": obj.stop,
            "step": obj.step,
        }
