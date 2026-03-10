"""Fallback handler — always matches. Used as the last handler in the registry.

Attempts multiple strategies to serialize unknown objects:
1. __slots__ extraction
2. __dict__ extraction (skip private keys)
3. Iterable consumption
4. safe_repr() as final fallback
"""

from __future__ import annotations

from itertools import islice

from ppobj._safety import safe_getattr, safe_repr, should_include_attr
from ppobj._types import JsonSerializable, RecurseFn, SerializeContext
from ppobj.constants import TRUNCATED_ITEMS_TEMPLATE, TYPE_KEY
from ppobj.handlers import BaseHandler


class FallbackHandler(BaseHandler):
    """Catches everything not handled by more specific handlers."""

    def can_handle(self, obj: object) -> bool:
        return True

    def serialize(
        self,
        obj: object,
        *,
        recurse: RecurseFn,
        context: SerializeContext,
    ) -> JsonSerializable:
        # Strategy 1: dict / list / tuple (common containers)
        if isinstance(obj, dict):
            return self._serialize_dict(obj, recurse=recurse, context=context)
        if isinstance(obj, (list, tuple)):
            return self._serialize_sequence(obj, recurse=recurse, context=context)

        # Strategy 2: __slots__ extraction
        slots = safe_getattr(obj, "__slots__")
        if slots is not None:
            result = self._extract_slots(obj, slots, recurse=recurse, context=context)
            if result:
                return result

        # Strategy 3: __dict__ extraction
        obj_dict = safe_getattr(obj, "__dict__")
        if isinstance(obj_dict, dict) and obj_dict:
            return self._extract_dict_attrs(obj, obj_dict, recurse=recurse, context=context)

        # Strategy 4: Iterable
        if hasattr(obj, "__iter__"):
            return self._try_iterate(obj, recurse=recurse, context=context)

        # Final fallback
        return safe_repr(obj)

    def _serialize_dict(
        self,
        obj: dict,  # type: ignore[type-arg]
        *,
        recurse: RecurseFn,
        context: SerializeContext,
    ) -> JsonSerializable:
        result: dict[str, JsonSerializable] = {}
        for i, (k, v) in enumerate(obj.items()):
            if i >= context.max_items:
                remaining = len(obj) - context.max_items
                result["..."] = TRUNCATED_ITEMS_TEMPLATE.format(
                    remaining=remaining, total=len(obj)
                )
                break
            key = str(k) if not isinstance(k, str) else k
            try:
                result[key] = recurse(v)
            except Exception:
                result[key] = safe_repr(v)
        return result

    def _serialize_sequence(
        self,
        obj: list | tuple,  # type: ignore[type-arg]
        *,
        recurse: RecurseFn,
        context: SerializeContext,
    ) -> JsonSerializable:
        items: list[JsonSerializable] = []
        total = len(obj)
        for item in islice(obj, context.max_items):
            try:
                items.append(recurse(item))
            except Exception:
                items.append(safe_repr(item))
        if total > context.max_items:
            remaining = total - context.max_items
            items.append(TRUNCATED_ITEMS_TEMPLATE.format(remaining=remaining, total=total))
        return items

    def _extract_slots(
        self,
        obj: object,
        slots: object,
        *,
        recurse: RecurseFn,
        context: SerializeContext,
    ) -> dict[str, JsonSerializable] | None:
        """Extract values from __slots__. Returns None if no included attributes found."""
        if not hasattr(slots, "__iter__"):
            return None
        result: dict[str, JsonSerializable] = {}
        for slot in slots:  # type: ignore[union-attr]
            if not isinstance(slot, str):
                continue
            val = safe_getattr(obj, slot)
            if val is None:
                continue
            if not should_include_attr(slot, val, context):
                continue
            try:
                result[slot] = recurse(val)
            except Exception:
                result[slot] = safe_repr(val)
        return result or None

    def _extract_dict_attrs(
        self,
        obj: object,
        obj_dict: dict,  # type: ignore[type-arg]
        *,
        recurse: RecurseFn,
        context: SerializeContext,
    ) -> JsonSerializable:
        """Extract attributes from __dict__ according to context filtering rules."""
        result: dict[str, JsonSerializable] = {
            TYPE_KEY: type(obj).__qualname__,
        }
        for key, val in obj_dict.items():
            if not isinstance(key, str):
                try:
                    result[str(key)] = recurse(val)
                except Exception:
                    result[str(key)] = safe_repr(val)
                continue
            if not should_include_attr(key, val, context):
                continue
            try:
                result[key] = recurse(val)
            except Exception:
                result[key] = safe_repr(val)
        return result

    def _try_iterate(
        self,
        obj: object,
        *,
        recurse: RecurseFn,
        context: SerializeContext,
    ) -> JsonSerializable:
        """Try to iterate over the object and collect items."""
        try:
            items: list[JsonSerializable] = []
            for i, item in enumerate(obj):  # type: ignore[union-attr]
                if i >= context.max_items:
                    items.append(TRUNCATED_ITEMS_TEMPLATE.format(
                        remaining="?", total="?"
                    ))
                    break
                try:
                    items.append(recurse(item))
                except Exception:
                    items.append(safe_repr(item))
            return items
        except Exception:
            return safe_repr(obj)
