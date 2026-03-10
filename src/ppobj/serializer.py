"""Core serialization engine.

Orchestrates recursive conversion of any Python object to a JSON-serializable
structure, using the handler registry for type dispatch.
"""

from __future__ import annotations

from ppobj._safety import get_type_name, safe_repr
from ppobj._types import JsonSerializable, SerializeContext
from ppobj.constants import (
    ATTR_VISIBILITY_PUBLIC,
    CIRCULAR_REF_TEMPLATE,
    DEFAULT_GENERATOR_MAX_ITEMS,
    DEFAULT_MAX_DEPTH,
    DEFAULT_MAX_ITEMS,
    DEFAULT_MAX_STRING_LENGTH,
    MAX_DEPTH_TEMPLATE,
    TYPE_KEY,
)
from ppobj.handlers import HandlerRegistry


class Serializer:
    """Converts any Python object to a JSON-serializable structure.

    Uses a :class:`HandlerRegistry` to dispatch serialization to the
    appropriate handler for each object type.  Handles circular references
    and depth limits internally.
    """

    def __init__(
        self,
        registry: HandlerRegistry,
        *,
        max_depth: int = DEFAULT_MAX_DEPTH,
        max_items: int = DEFAULT_MAX_ITEMS,
        max_string_length: int = DEFAULT_MAX_STRING_LENGTH,
        max_generator_items: int = DEFAULT_GENERATOR_MAX_ITEMS,
        attr_visibility: str = ATTR_VISIBILITY_PUBLIC,
        include_callables: bool = False,
        exclude_attrs: frozenset[str] = frozenset(),
        include_attrs: frozenset[str] = frozenset(),
        show_type: bool = True,
    ) -> None:
        self._registry = registry
        self._max_depth = max_depth
        self._max_items = max_items
        self._max_string_length = max_string_length
        self._max_generator_items = max_generator_items
        self._attr_visibility = attr_visibility
        self._include_callables = include_callables
        self._exclude_attrs = exclude_attrs
        self._include_attrs = include_attrs
        self._show_type = show_type

    def serialize(self, obj: object) -> JsonSerializable:
        """Entry point: convert *obj* to a JSON-serializable value."""
        result = self._serialize_recursive(obj, seen=set(), depth=0)
        if not self._show_type:
            result = _strip_type_keys(result)
        return result

    def _serialize_recursive(
        self,
        obj: object,
        *,
        seen: set[int],
        depth: int,
    ) -> JsonSerializable:
        """Recursively serialize *obj*, tracking circular refs and depth."""
        obj_id = id(obj)
        track = not isinstance(obj, (str, int, float, bool, type(None)))

        # Circular reference detection (skip for immutable singletons)
        if track:
            if obj_id in seen:
                return CIRCULAR_REF_TEMPLATE.format(type_name=get_type_name(obj))
            seen.add(obj_id)

        # Depth limit
        if depth > self._max_depth:
            if track:
                seen.discard(obj_id)
            return MAX_DEPTH_TEMPLATE.format(
                depth=self._max_depth,
                type_name=get_type_name(obj),
            )

        # Build the recurse callback for handlers
        context = SerializeContext(
            max_items=self._max_items,
            max_string_length=self._max_string_length,
            max_generator_items=self._max_generator_items,
            attr_visibility=self._attr_visibility,
            include_callables=self._include_callables,
            exclude_attrs=self._exclude_attrs,
            include_attrs=self._include_attrs,
            show_type=self._show_type,
        )

        def recurse(child: object) -> JsonSerializable:
            return self._serialize_recursive(child, seen=seen, depth=depth + 1)

        # Find and invoke handler
        handler = self._registry.get_handler(obj)
        try:
            if handler is not None:
                try:
                    return handler.serialize(obj, recurse=recurse, context=context)
                except Exception:
                    return safe_repr(obj)

            # No handler matched (should not happen with FallbackHandler registered)
            return safe_repr(obj)
        finally:
            if track:
                seen.discard(obj_id)


def _strip_type_keys(value: JsonSerializable) -> JsonSerializable:
    """Recursively remove all ``__type__`` keys from the serialized structure."""
    if isinstance(value, dict):
        return {k: _strip_type_keys(v) for k, v in value.items() if k != TYPE_KEY}
    if isinstance(value, list):
        return [_strip_type_keys(item) for item in value]
    return value
