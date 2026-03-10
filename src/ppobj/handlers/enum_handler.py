"""Handler for Enum types."""

from __future__ import annotations

import enum

from ppobj._types import JsonSerializable, RecurseFn, SerializeContext
from ppobj.constants import TYPE_KEY
from ppobj.handlers import BaseHandler


class EnumHandler(BaseHandler):
    """Serializes Enum, IntEnum, StrEnum, Flag, etc."""

    def can_handle(self, obj: object) -> bool:
        return isinstance(obj, enum.Enum)

    def serialize(
        self,
        obj: object,
        *,
        recurse: RecurseFn,
        context: SerializeContext,
    ) -> JsonSerializable:
        assert isinstance(obj, enum.Enum)
        return {
            TYPE_KEY: type(obj).__qualname__,
            "name": obj.name,
            "value": recurse(obj.value),
        }
