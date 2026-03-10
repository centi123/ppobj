"""Handler for JSON-native primitive types (passthrough)."""

from __future__ import annotations

from ppobj._types import JsonSerializable, RecurseFn, SerializeContext
from ppobj.constants import TRUNCATED_STRING_TEMPLATE
from ppobj.handlers import BaseHandler

# Types that are already JSON-serializable and need no conversion
_PRIMITIVE_TYPES = (str, int, float, bool, type(None))


class PrimitiveHandler(BaseHandler):
    """Passes through str, int, float, bool, and None unchanged.

    Long strings are truncated according to ``context.max_string_length``.
    """

    def can_handle(self, obj: object) -> bool:
        return isinstance(obj, _PRIMITIVE_TYPES)

    def serialize(
        self,
        obj: object,
        *,
        recurse: RecurseFn,
        context: SerializeContext,
    ) -> JsonSerializable:
        if isinstance(obj, str) and len(obj) > context.max_string_length:
            truncated = obj[: context.max_string_length] + "..."
            return truncated + "\n" + TRUNCATED_STRING_TEMPLATE.format(length=len(obj))
        return obj  # type: ignore[return-value]
