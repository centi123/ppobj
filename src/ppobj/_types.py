"""Type aliases used throughout ppobj."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any, Protocol

# JSON-serializable types (the output domain of serialization)
JsonPrimitive = str | int | float | bool | None
JsonSerializable = JsonPrimitive | dict[str, Any] | list[Any]


class RecurseFn(Protocol):
    """Callback signature for recursive serialization."""

    def __call__(self, obj: object) -> JsonSerializable: ...


class SerializeContext:
    """Immutable context passed to handlers for accessing serialization settings."""

    __slots__ = (
        "max_items",
        "max_string_length",
        "max_generator_items",
        "attr_visibility",
        "include_callables",
        "exclude_attrs",
        "include_attrs",
        "show_type",
    )

    def __init__(
        self,
        *,
        max_items: int,
        max_string_length: int,
        max_generator_items: int,
        attr_visibility: str,
        include_callables: bool,
        exclude_attrs: frozenset[str],
        include_attrs: frozenset[str],
        show_type: bool = True,
    ) -> None:
        self.max_items = max_items
        self.max_string_length = max_string_length
        self.max_generator_items = max_generator_items
        self.attr_visibility = attr_visibility
        self.include_callables = include_callables
        self.exclude_attrs = exclude_attrs
        self.include_attrs = include_attrs
        self.show_type = show_type


# Type for handler callables used in the registry
HandlerSerializeFn = Callable[[object, RecurseFn, SerializeContext], JsonSerializable]
