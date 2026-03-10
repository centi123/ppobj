"""Handler for pydantic BaseModel instances.

Uses type-string matching so pydantic does not need to be installed.
"""

from __future__ import annotations

from ppobj._safety import get_type_key, safe_call, safe_repr
from ppobj._types import JsonSerializable, RecurseFn, SerializeContext
from ppobj.constants import PYDANTIC_BASE_MODEL_MODULE_PREFIX
from ppobj.handlers import BaseHandler


class PydanticHandler(BaseHandler):
    """Serializes pydantic BaseModel instances via model_dump() or dict()."""

    def can_handle(self, obj: object) -> bool:
        type_key = get_type_key(obj)
        if not type_key.startswith(PYDANTIC_BASE_MODEL_MODULE_PREFIX):
            # Check if any base class is from pydantic
            try:
                for cls in type(obj).__mro__:
                    mod = getattr(cls, "__module__", "")
                    name = getattr(cls, "__qualname__", "")
                    if mod.startswith("pydantic") and name == "BaseModel":
                        return True
            except Exception:
                pass
            return False
        return hasattr(obj, "model_dump") or hasattr(obj, "dict")

    def serialize(
        self,
        obj: object,
        *,
        recurse: RecurseFn,
        context: SerializeContext,
    ) -> JsonSerializable:
        # Pydantic v2: model_dump()
        data = safe_call(getattr(obj, "model_dump", None))
        if data is None:
            # Pydantic v1 fallback: dict()
            data = safe_call(getattr(obj, "dict", None))
        if data is None:
            return safe_repr(obj)
        return recurse(data)
