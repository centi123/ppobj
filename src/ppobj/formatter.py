"""Width-aware JSON formatter.

Produces compact output when structures fit within the configured line width,
and falls back to indented multi-line output when they don't.  Ensures that
the ``__type__`` metadata key always appears first in objects, regardless of
``sort_keys``.
"""

from __future__ import annotations

from typing import Any

from ppobj._types import JsonSerializable
from ppobj.constants import DEFAULT_INDENT, DEFAULT_WIDTH, TYPE_KEY


def format_json(
    data: JsonSerializable,
    *,
    indent: int = DEFAULT_INDENT,
    width: int = DEFAULT_WIDTH,
    sort_keys: bool = False,
    compact: bool = False,
) -> str:
    """Format *data* as a JSON string.

    When *compact* is ``True`` (or *width* is explicitly set), structures that
    fit on a single line within *width* characters are rendered inline.
    Otherwise, all structures are expanded with *indent* spaces per level.
    """
    use_compact = compact or width != DEFAULT_WIDTH
    return _format_value(data, indent=indent, width=width, sort_keys=sort_keys,
                         compact=use_compact, current_indent=0)


def _format_value(
    value: JsonSerializable,
    *,
    indent: int,
    width: int,
    sort_keys: bool,
    compact: bool,
    current_indent: int,
) -> str:
    """Recursively format a JSON-serializable value."""
    if isinstance(value, dict):
        return _format_dict(value, indent=indent, width=width, sort_keys=sort_keys,
                            compact=compact, current_indent=current_indent)
    if isinstance(value, list):
        return _format_list(value, indent=indent, width=width, sort_keys=sort_keys,
                            compact=compact, current_indent=current_indent)
    return _format_scalar(value)


def _format_scalar(value: JsonSerializable) -> str:
    """Format a scalar (non-container) value."""
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        if value != value:  # NaN
            return "NaN"
        if value == float("inf"):
            return "Infinity"
        if value == float("-inf"):
            return "-Infinity"
        return repr(value)
    if isinstance(value, str):
        return _encode_string(value)
    return _encode_string(str(value))


def _encode_string(s: str) -> str:
    """Encode a string as a JSON string with proper escaping."""
    result = ['"']
    for ch in s:
        if ch == '"':
            result.append('\\"')
        elif ch == '\\':
            result.append('\\\\')
        elif ch == '\n':
            result.append('\\n')
        elif ch == '\r':
            result.append('\\r')
        elif ch == '\t':
            result.append('\\t')
        elif ch == '\b':
            result.append('\\b')
        elif ch == '\f':
            result.append('\\f')
        elif ord(ch) < 0x20:
            result.append(f'\\u{ord(ch):04x}')
        else:
            result.append(ch)
    result.append('"')
    return "".join(result)


def _sorted_keys(d: dict[str, Any], *, sort_keys: bool) -> list[str]:
    """Return dict keys in the desired order, with ``__type__`` always first."""
    keys = list(d.keys())
    if TYPE_KEY in d:
        keys.remove(TYPE_KEY)
        if sort_keys:
            keys.sort()
        keys.insert(0, TYPE_KEY)
    elif sort_keys:
        keys.sort()
    return keys


def _format_dict(
    d: dict[str, JsonSerializable],
    *,
    indent: int,
    width: int,
    sort_keys: bool,
    compact: bool,
    current_indent: int,
) -> str:
    if not d:
        return "{}"

    keys = _sorted_keys(d, sort_keys=sort_keys)

    # Try single-line if compact mode is enabled
    if compact:
        single = _try_single_line_dict(d, keys, sort_keys=sort_keys)
        if single is not None and current_indent + len(single) <= width:
            return single

    # Multi-line expansion
    child_indent = current_indent + indent
    pad = " " * child_indent
    lines: list[str] = ["{"]
    for i, key in enumerate(keys):
        val_str = _format_value(d[key], indent=indent, width=width, sort_keys=sort_keys,
                                compact=compact, current_indent=child_indent)
        comma = "," if i < len(keys) - 1 else ""
        lines.append(f"{pad}{_encode_string(key)}: {val_str}{comma}")
    lines.append(" " * current_indent + "}")
    return "\n".join(lines)


def _try_single_line_dict(
    d: dict[str, JsonSerializable],
    keys: list[str],
    *,
    sort_keys: bool,
) -> str | None:
    """Attempt to render a dict on a single line.

    Returns ``None`` if the dict contains values too complex to inline.
    """
    parts: list[str] = []
    for key in keys:
        val_str = _try_inline(d[key], sort_keys=sort_keys)
        if val_str is None:
            return None
        parts.append(f"{_encode_string(key)}: {val_str}")
    return "{" + ", ".join(parts) + "}"


def _format_list(
    lst: list[JsonSerializable],
    *,
    indent: int,
    width: int,
    sort_keys: bool,
    compact: bool,
    current_indent: int,
) -> str:
    if not lst:
        return "[]"

    # Try single-line if compact mode is enabled
    if compact:
        single = _try_single_line_list(lst, sort_keys=sort_keys)
        if single is not None and current_indent + len(single) <= width:
            return single

    # Multi-line expansion
    child_indent = current_indent + indent
    pad = " " * child_indent
    lines: list[str] = ["["]
    for i, item in enumerate(lst):
        val_str = _format_value(item, indent=indent, width=width, sort_keys=sort_keys,
                                compact=compact, current_indent=child_indent)
        comma = "," if i < len(lst) - 1 else ""
        lines.append(f"{pad}{val_str}{comma}")
    lines.append(" " * current_indent + "]")
    return "\n".join(lines)


def _try_single_line_list(
    lst: list[JsonSerializable],
    *,
    sort_keys: bool,
) -> str | None:
    """Attempt to render a list on a single line.

    Returns ``None`` if the list contains values too complex to inline.
    """
    parts: list[str] = []
    for item in lst:
        val_str = _try_inline(item, sort_keys=sort_keys)
        if val_str is None:
            return None
        parts.append(val_str)
    return "[" + ", ".join(parts) + "]"


def _try_inline(value: JsonSerializable, *, sort_keys: bool) -> str | None:
    """Try to render *value* as a short inline string.

    Returns ``None`` if the value is too complex to inline (nested containers
    with containers inside, etc.).
    """
    if isinstance(value, dict):
        if not value:
            return "{}"
        # Only inline dicts whose values are all scalars
        keys = _sorted_keys(value, sort_keys=sort_keys)
        parts: list[str] = []
        for key in keys:
            v = value[key]
            if isinstance(v, (dict, list)):
                return None
            parts.append(f"{_encode_string(key)}: {_format_scalar(v)}")
        return "{" + ", ".join(parts) + "}"

    if isinstance(value, list):
        if not value:
            return "[]"
        parts_l: list[str] = []
        for item in value:
            if isinstance(item, (dict, list)):
                return None
            parts_l.append(_format_scalar(item))
        return "[" + ", ".join(parts_l) + "]"

    return _format_scalar(value)
