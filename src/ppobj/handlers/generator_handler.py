"""Handler for generators, iterators, and lazy iterables (map, filter, zip)."""

from __future__ import annotations

import types
from collections.abc import Iterator

from ppobj._types import JsonSerializable, RecurseFn, SerializeContext
from ppobj.constants import TRUNCATED_GENERATOR_TEMPLATE
from ppobj.handlers import BaseHandler

_GENERATOR_TYPES = (types.GeneratorType,)
_LAZY_ITERABLE_TYPES = (map, filter, zip)


class GeneratorHandler(BaseHandler):
    """Serializes generators and lazy iterables by consuming up to max items."""

    def can_handle(self, obj: object) -> bool:
        if isinstance(obj, (*_GENERATOR_TYPES, *_LAZY_ITERABLE_TYPES)):
            return True
        # Generic iterator protocol (but not str, bytes, dict, etc.)
        return (
            hasattr(obj, "__next__")
            and hasattr(obj, "__iter__")
            and not isinstance(obj, (str, bytes, bytearray, dict))
        )

    def serialize(
        self,
        obj: object,
        *,
        recurse: RecurseFn,
        context: SerializeContext,
    ) -> JsonSerializable:
        assert isinstance(obj, Iterator) or hasattr(obj, "__next__")
        return self._consume_iterator(obj, recurse=recurse, context=context)  # type: ignore[arg-type]

    def _consume_iterator(
        self,
        obj: Iterator,  # type: ignore[type-arg]
        *,
        recurse: RecurseFn,
        context: SerializeContext,
    ) -> JsonSerializable:
        items: list[JsonSerializable] = []
        limit = context.max_generator_items
        truncated = False

        for i, item in enumerate(obj):
            if i >= limit:
                truncated = True
                break
            try:
                items.append(recurse(item))
            except Exception:
                from ppobj._safety import safe_repr
                items.append(safe_repr(item))

        if truncated:
            items.append(TRUNCATED_GENERATOR_TEMPLATE.format(count=limit))

        return items
