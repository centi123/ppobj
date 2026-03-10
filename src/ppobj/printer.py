"""PrettyPrinter facade — the main user-facing class.

Composes a :class:`Serializer` with ``json.dumps`` to produce
formatted JSON output.
"""

from __future__ import annotations

import json
import sys
from typing import TextIO

from ppobj._types import JsonSerializable
from ppobj.constants import (
    ATTR_VISIBILITY_PUBLIC,
    DEFAULT_GENERATOR_MAX_ITEMS,
    DEFAULT_INDENT,
    DEFAULT_MAX_DEPTH,
    DEFAULT_MAX_ITEMS,
    DEFAULT_MAX_STRING_LENGTH,
)
from ppobj.handlers import HandlerRegistry, build_default_registry
from ppobj.serializer import Serializer


class PrettyPrinter:
    """Configurable pretty-printer for arbitrary Python objects.

    Provides :meth:`pp` (print to stream), :meth:`to_json` (return string),
    and :meth:`to_dict` (return JSON-serializable structure).
    """

    def __init__(
        self,
        *,
        indent: int = DEFAULT_INDENT,
        max_depth: int = DEFAULT_MAX_DEPTH,
        max_items: int = DEFAULT_MAX_ITEMS,
        max_string_length: int = DEFAULT_MAX_STRING_LENGTH,
        max_generator_items: int = DEFAULT_GENERATOR_MAX_ITEMS,
        sort_keys: bool = False,
        output: TextIO | None = None,
        registry: HandlerRegistry | None = None,
        attr_visibility: str = ATTR_VISIBILITY_PUBLIC,
        include_callables: bool = False,
        exclude_attrs: frozenset[str] | None = None,
        include_attrs: frozenset[str] | None = None,
    ) -> None:
        self._indent = indent
        self._sort_keys = sort_keys
        self._output = output  # None means use sys.stdout at call time

        self._registry = registry or build_default_registry()
        self._serializer = Serializer(
            self._registry,
            max_depth=max_depth,
            max_items=max_items,
            max_string_length=max_string_length,
            max_generator_items=max_generator_items,
            attr_visibility=attr_visibility,
            include_callables=include_callables,
            exclude_attrs=exclude_attrs or frozenset(),
            include_attrs=include_attrs or frozenset(),
        )

    @property
    def registry(self) -> HandlerRegistry:
        """Access the handler registry for custom handler registration."""
        return self._registry

    def pp(
        self, obj: object, /, *, indent: int | None = None, sort_keys: bool | None = None
    ) -> None:
        """Pretty-print *obj* as formatted JSON to the output stream."""
        json_str = self.to_json(obj, indent=indent, sort_keys=sort_keys)
        print(json_str, file=self._output or sys.stdout)

    def to_json(
        self,
        obj: object,
        /,
        *,
        indent: int | None = None,
        sort_keys: bool | None = None,
    ) -> str:
        """Return *obj* as a formatted JSON string."""
        data = self.to_dict(obj)
        return json.dumps(
            data,
            indent=indent if indent is not None else self._indent,
            ensure_ascii=False,
            sort_keys=sort_keys if sort_keys is not None else self._sort_keys,
            default=str,
        )

    def to_dict(self, obj: object, /) -> JsonSerializable:
        """Return *obj* as a JSON-serializable structure."""
        return self._serializer.serialize(obj)
