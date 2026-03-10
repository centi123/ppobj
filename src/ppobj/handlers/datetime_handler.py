"""Handler for datetime family types."""

from __future__ import annotations

import datetime

from ppobj._types import JsonSerializable, RecurseFn, SerializeContext
from ppobj.constants import TYPE_KEY
from ppobj.handlers import BaseHandler

_HANDLED_TYPES = (datetime.datetime, datetime.date, datetime.time, datetime.timedelta)


class DatetimeHandler(BaseHandler):
    """Serializes datetime, date, time, and timedelta objects."""

    def can_handle(self, obj: object) -> bool:
        return isinstance(obj, _HANDLED_TYPES)

    def serialize(
        self,
        obj: object,
        *,
        recurse: RecurseFn,
        context: SerializeContext,
    ) -> JsonSerializable:
        if isinstance(obj, datetime.timedelta):
            return self._serialize_timedelta(obj)
        if isinstance(obj, (datetime.datetime, datetime.date, datetime.time)):
            return obj.isoformat()
        return str(obj)  # pragma: no cover

    def _serialize_timedelta(self, obj: datetime.timedelta) -> JsonSerializable:
        return {
            TYPE_KEY: "timedelta",
            "total_seconds": obj.total_seconds(),
            "str": str(obj),
        }
