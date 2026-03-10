"""Safety utilities that never raise exceptions."""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ppobj._types import SerializeContext

from ppobj.constants import (
    ATTR_VISIBILITY_ALL,
    ATTR_VISIBILITY_PROTECTED,
    ATTR_VISIBILITY_PUBLIC,
    DEFAULT_REPR_MAX_LENGTH,
    UNSERIALIZABLE_TEMPLATE,
)


def safe_getattr(obj: object, attr: str, *, default: Any = None) -> Any:
    """Get an attribute from an object, returning *default* on any error."""
    try:
        return getattr(obj, attr)
    except Exception:
        return default


def safe_getattr_str(obj: object, attr: str, *, default: str = "") -> str:
    """Get an attribute and convert to str. Returns *default* on any error."""
    try:
        return str(getattr(obj, attr))
    except Exception:
        return default


def safe_call(fn: Callable[..., Any], *args: Any, default: Any = None, **kwargs: Any) -> Any:
    """Call *fn* and return its result. Returns *default* on any error."""
    try:
        return fn(*args, **kwargs)
    except Exception:
        return default


def get_type_key(obj: object) -> str:
    """Return a stable string identifier for the type of *obj*.

    Format: ``module.qualname``, e.g. ``"requests.models.Response"``.
    """
    try:
        cls = type(obj)
        return f"{cls.__module__}.{cls.__qualname__}"
    except Exception:
        return "unknown"


def get_type_name(obj: object) -> str:
    """Return the short qualified name of *obj*'s type. Never raises."""
    try:
        return type(obj).__qualname__
    except Exception:
        return "unknown"


def safe_repr(obj: object) -> str:
    """Build a descriptive warning string for an unserializable object.

    Includes the type name, length (if available), and a short repr.
    Never raises.
    """
    type_name = get_type_name(obj)
    details_parts: list[str] = []

    try:
        length = len(obj)  # type: ignore[arg-type]
        details_parts.append(f"len={length}")
    except Exception:
        pass

    try:
        r = repr(obj)
        if len(r) <= DEFAULT_REPR_MAX_LENGTH:
            details_parts.append(f"repr={r}")
        else:
            details_parts.append(f"repr={r[:DEFAULT_REPR_MAX_LENGTH]}...")
    except Exception:
        pass

    details = f", {', '.join(details_parts)}" if details_parts else ""
    return UNSERIALIZABLE_TEMPLATE.format(type_name=type_name, details=details)


def should_include_attr(
    attr_name: str,
    attr_value: object,
    context: SerializeContext,
) -> bool:
    """Determine whether an attribute should be included in serialization.

    Checks visibility rules, callable filtering, and explicit include/exclude lists.
    The include list takes highest priority — if an attr is in include_attrs, it is
    always included regardless of other rules.
    """
    # Explicit include list — always include these
    if context.include_attrs and attr_name in context.include_attrs:
        return True

    # Explicit exclude list — always exclude these
    if context.exclude_attrs and attr_name in context.exclude_attrs:
        return False

    # Skip callables unless explicitly included
    if not context.include_callables and callable(attr_value):
        return False

    # Visibility filtering
    if context.attr_visibility == ATTR_VISIBILITY_PUBLIC:
        if attr_name.startswith("_"):
            return False
    elif context.attr_visibility == ATTR_VISIBILITY_PROTECTED:
        if attr_name.startswith("__") and attr_name.endswith("__"):
            return False
    # ATTR_VISIBILITY_ALL: no filtering

    return True
