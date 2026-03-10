"""ppobj — Pretty-print any Python object as formatted JSON."""

from __future__ import annotations

from ppobj._types import JsonSerializable
from ppobj.constants import DEFAULT_INDENT
from ppobj.handlers import BaseHandler, HandlerRegistry
from ppobj.printer import PrettyPrinter

__version__ = "0.1.0"
__all__ = [
    "pp",
    "to_json",
    "to_dict",
    "PrettyPrinter",
    "BaseHandler",
    "HandlerRegistry",
    "JsonSerializable",
]

_default_printer = PrettyPrinter()


def pp(obj: object, /, *, indent: int | None = None, sort_keys: bool | None = None) -> None:
    """Pretty-print any Python object as formatted JSON to stdout."""
    _default_printer.pp(obj, indent=indent, sort_keys=sort_keys)


def to_json(obj: object, /, *, indent: int | None = None, sort_keys: bool | None = None) -> str:
    """Convert any Python object to a formatted JSON string."""
    return _default_printer.to_json(obj, indent=indent, sort_keys=sort_keys)


def to_dict(obj: object, /) -> JsonSerializable:
    """Convert any Python object to a JSON-serializable dict/list/primitive."""
    return _default_printer.to_dict(obj)
