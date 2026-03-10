"""ppobj — A modern pprint alternative that outputs clean JSON."""

from __future__ import annotations

from ppobj._types import JsonSerializable
from ppobj.handlers import BaseHandler, HandlerRegistry
from ppobj.printer import PrettyPrinter

__version__ = "1.0.0"
__all__ = [
    "pp",
    "pformat",
    "to_json",
    "to_dict",
    "PrettyPrinter",
    "BaseHandler",
    "HandlerRegistry",
    "JsonSerializable",
]

_default_printer = PrettyPrinter()


def pp(
    obj: object,
    /,
    *,
    indent: int | None = None,
    sort_keys: bool | None = None,
    width: int | None = None,
    compact: bool | None = None,
) -> object:
    """Pretty-print any Python object as formatted JSON to stdout.

    Returns the original *obj* unchanged, enabling inline debugging::

        result = process(pp(data))
    """
    _default_printer.pp(obj, indent=indent, sort_keys=sort_keys,
                        width=width, compact=compact)
    return obj


def to_json(
    obj: object,
    /,
    *,
    indent: int | None = None,
    sort_keys: bool | None = None,
    width: int | None = None,
    compact: bool | None = None,
) -> str:
    """Convert any Python object to a formatted JSON string."""
    return _default_printer.to_json(obj, indent=indent, sort_keys=sort_keys,
                                    width=width, compact=compact)


# Alias for pprint users migrating to ppobj
pformat = to_json


def to_dict(obj: object, /) -> JsonSerializable:
    """Convert any Python object to a JSON-serializable dict/list/primitive."""
    return _default_printer.to_dict(obj)
