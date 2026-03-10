"""Handler for Exception types."""

from __future__ import annotations

from ppobj._safety import safe_getattr, safe_repr, should_include_attr
from ppobj._types import JsonSerializable, RecurseFn, SerializeContext
from ppobj.constants import TYPE_KEY
from ppobj.handlers import BaseHandler


class ExceptionHandler(BaseHandler):
    """Serializes Exception instances with type, args, and chaining info."""

    def can_handle(self, obj: object) -> bool:
        return isinstance(obj, BaseException)

    def serialize(
        self,
        obj: object,
        *,
        recurse: RecurseFn,
        context: SerializeContext,
    ) -> JsonSerializable:
        assert isinstance(obj, BaseException)
        result: dict[str, JsonSerializable] = {
            TYPE_KEY: type(obj).__qualname__,
            "args": [recurse(a) for a in obj.args],
        }

        # Include errno for OSError and subclasses
        errno_val = safe_getattr(obj, "errno")
        if errno_val is not None:
            result["errno"] = recurse(errno_val)

        # Include any extra attributes added by subclasses (respecting context filters)
        extra_attrs = self._get_extra_attrs(obj, context=context)
        if extra_attrs:
            result["attributes"] = {}
            for attr_name, attr_val in extra_attrs.items():
                try:
                    result["attributes"][attr_name] = recurse(attr_val)  # type: ignore[index]
                except Exception:
                    result["attributes"][attr_name] = safe_repr(attr_val)  # type: ignore[index]

        # Chained exceptions
        cause = safe_getattr(obj, "__cause__")
        if cause is not None:
            try:
                result["__cause__"] = recurse(cause)
            except Exception:
                result["__cause__"] = safe_repr(cause)

        ctx = safe_getattr(obj, "__context__")
        if ctx is not None and ctx is not cause:
            try:
                result["__context__"] = recurse(ctx)
            except Exception:
                result["__context__"] = safe_repr(ctx)

        return result

    def _get_extra_attrs(
        self, exc: BaseException, *, context: SerializeContext
    ) -> dict[str, object]:
        """Return attributes not part of the standard BaseException, filtered by context."""
        standard_attrs = {
            "args", "__cause__", "__context__", "__traceback__",
            "__suppress_context__", "__notes__",
        }
        extra: dict[str, object] = {}
        obj_dict = safe_getattr(exc, "__dict__")
        if isinstance(obj_dict, dict):
            for key, val in obj_dict.items():
                if key in standard_attrs:
                    continue
                if not should_include_attr(key, val, context):
                    continue
                extra[key] = val
        return extra
