"""Handler for common stdlib types: Path, UUID, Decimal, re.Pattern."""

from __future__ import annotations

import pathlib
import re
import uuid
from decimal import Decimal

from ppobj._types import JsonSerializable, RecurseFn, SerializeContext
from ppobj.constants import TYPE_KEY
from ppobj.handlers import BaseHandler

_HANDLED_TYPES = (pathlib.PurePath, uuid.UUID, Decimal, re.Pattern)


class StdlibHandler(BaseHandler):
    """Serializes Path, UUID, Decimal, and compiled regex patterns."""

    def can_handle(self, obj: object) -> bool:
        return isinstance(obj, _HANDLED_TYPES)

    def serialize(
        self,
        obj: object,
        *,
        recurse: RecurseFn,
        context: SerializeContext,
    ) -> JsonSerializable:
        if isinstance(obj, pathlib.PurePath):
            return str(obj)
        if isinstance(obj, uuid.UUID):
            return str(obj)
        if isinstance(obj, Decimal):
            return self._serialize_decimal(obj)
        if isinstance(obj, re.Pattern):
            return self._serialize_pattern(obj)
        return str(obj)  # pragma: no cover

    def _serialize_decimal(self, obj: Decimal) -> JsonSerializable:
        if obj.is_finite():
            return float(obj)
        return str(obj)

    def _serialize_pattern(self, obj: re.Pattern) -> JsonSerializable:  # type: ignore[type-arg]
        return {
            TYPE_KEY: "re.Pattern",
            "pattern": obj.pattern,
            "flags": obj.flags,
        }
