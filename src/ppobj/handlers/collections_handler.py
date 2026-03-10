"""Handler for collections module types: OrderedDict, defaultdict, Counter, deque, namedtuple."""

from __future__ import annotations

import collections
from collections import OrderedDict, defaultdict, deque
from itertools import islice

from ppobj._types import JsonSerializable, RecurseFn, SerializeContext
from ppobj.constants import TRUNCATED_ITEMS_TEMPLATE, TYPE_KEY
from ppobj.handlers import BaseHandler

_DICT_TYPES = (OrderedDict, defaultdict, collections.Counter)
_DEQUE_TYPE = deque


class CollectionsHandler(BaseHandler):
    """Serializes OrderedDict, defaultdict, Counter, deque, and namedtuple instances."""

    def can_handle(self, obj: object) -> bool:
        if isinstance(obj, (*_DICT_TYPES, _DEQUE_TYPE)):
            return True
        # namedtuple check: has _asdict and _fields (tuple subclass)
        return isinstance(obj, tuple) and hasattr(obj, "_asdict") and hasattr(obj, "_fields")

    def serialize(
        self,
        obj: object,
        *,
        recurse: RecurseFn,
        context: SerializeContext,
    ) -> JsonSerializable:
        if isinstance(obj, tuple) and hasattr(obj, "_asdict") and hasattr(obj, "_fields"):
            return self._serialize_namedtuple(obj, recurse=recurse, context=context)
        if isinstance(obj, _DEQUE_TYPE):
            return self._serialize_deque(obj, recurse=recurse, context=context)
        if isinstance(obj, _DICT_TYPES):
            return self._serialize_dict_subtype(obj, recurse=recurse, context=context)
        return str(obj)  # pragma: no cover

    def _serialize_namedtuple(
        self,
        obj: object,
        *,
        recurse: RecurseFn,
        context: SerializeContext,
    ) -> JsonSerializable:
        as_dict = obj._asdict()  # type: ignore[union-attr]
        return {k: recurse(v) for k, v in as_dict.items()}

    def _serialize_deque(
        self,
        obj: deque,  # type: ignore[type-arg]
        *,
        recurse: RecurseFn,
        context: SerializeContext,
    ) -> JsonSerializable:
        items = [recurse(item) for item in islice(obj, context.max_items)]
        total = len(obj)
        if total > context.max_items:
            remaining = total - context.max_items
            items.append(TRUNCATED_ITEMS_TEMPLATE.format(remaining=remaining, total=total))
        return {
            TYPE_KEY: "deque",
            "items": items,
            "maxlen": obj.maxlen,
        }

    def _serialize_dict_subtype(
        self,
        obj: dict,  # type: ignore[type-arg]
        *,
        recurse: RecurseFn,
        context: SerializeContext,
    ) -> JsonSerializable:
        items = {}
        for i, (k, v) in enumerate(obj.items()):
            if i >= context.max_items:
                remaining = len(obj) - context.max_items
                items["..."] = TRUNCATED_ITEMS_TEMPLATE.format(remaining=remaining, total=len(obj))
                break
            items[str(k)] = recurse(v)
        return items
