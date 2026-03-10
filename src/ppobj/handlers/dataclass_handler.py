"""Handler for dataclass instances."""

from __future__ import annotations

import dataclasses

from ppobj._safety import safe_getattr, safe_repr
from ppobj._types import JsonSerializable, RecurseFn, SerializeContext
from ppobj.handlers import BaseHandler


class DataclassHandler(BaseHandler):
    """Serializes dataclass instances by extracting their fields."""

    def can_handle(self, obj: object) -> bool:
        return dataclasses.is_dataclass(obj) and not isinstance(obj, type)

    def serialize(
        self,
        obj: object,
        *,
        recurse: RecurseFn,
        context: SerializeContext,
    ) -> JsonSerializable:
        result: dict[str, JsonSerializable] = {}
        for field in dataclasses.fields(obj):  # type: ignore[arg-type]
            value = safe_getattr(obj, field.name)
            try:
                result[field.name] = recurse(value)
            except Exception:
                result[field.name] = safe_repr(value)
        return result
