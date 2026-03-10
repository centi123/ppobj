"""Handler base class, registry, and handler registration."""

from __future__ import annotations

from abc import ABC, abstractmethod

from ppobj._types import JsonSerializable, RecurseFn, SerializeContext


class BaseHandler(ABC):
    """Abstract base for type-specific serialization handlers.

    Each handler is responsible for one category of types.
    Handlers are registered with a :class:`HandlerRegistry` and queried
    in priority order.
    """

    @abstractmethod
    def can_handle(self, obj: object) -> bool:
        """Return ``True`` if this handler can serialize *obj*."""

    @abstractmethod
    def serialize(
        self,
        obj: object,
        *,
        recurse: RecurseFn,
        context: SerializeContext,
    ) -> JsonSerializable:
        """Convert *obj* to a JSON-serializable structure.

        Use *recurse* to serialize nested values.
        Use *context* to access limits (max_items, etc.).
        """


class HandlerRegistry:
    """Ordered collection of handlers. First matching handler wins.

    Supports the Open/Closed principle: add new type support by
    registering a new handler, without modifying existing code.
    """

    def __init__(self) -> None:
        self._handlers: list[BaseHandler] = []

    def register(self, handler: BaseHandler) -> None:
        """Append *handler* to the end of the handler list."""
        self._handlers.append(handler)

    def prepend(self, handler: BaseHandler) -> None:
        """Insert *handler* at the beginning of the handler list (highest priority)."""
        self._handlers.insert(0, handler)

    def insert_before(self, existing_type: type[BaseHandler], handler: BaseHandler) -> None:
        """Insert *handler* immediately before the first handler of *existing_type*.

        Raises :class:`ValueError` if no handler of *existing_type* is registered.
        """
        for i, h in enumerate(self._handlers):
            if isinstance(h, existing_type):
                self._handlers.insert(i, handler)
                return
        msg = f"No handler of type {existing_type.__name__!r} found in registry"
        raise ValueError(msg)

    def unregister(self, handler_type: type[BaseHandler]) -> None:
        """Remove the first handler of *handler_type*.

        Raises :class:`ValueError` if no handler of that type is registered.
        """
        for i, h in enumerate(self._handlers):
            if isinstance(h, handler_type):
                self._handlers.pop(i)
                return
        msg = f"No handler of type {handler_type.__name__!r} found in registry"
        raise ValueError(msg)

    def get_handler(self, obj: object) -> BaseHandler | None:
        """Return the first handler that can handle *obj*, or ``None``."""
        for handler in self._handlers:
            try:
                if handler.can_handle(obj):
                    return handler
            except Exception:
                continue
        return None


def build_default_registry() -> HandlerRegistry:
    """Create a registry populated with all built-in handlers in priority order."""
    from ppobj.handlers.builtins import BuiltinsHandler
    from ppobj.handlers.collections_handler import CollectionsHandler
    from ppobj.handlers.dataclass_handler import DataclassHandler
    from ppobj.handlers.datetime_handler import DatetimeHandler
    from ppobj.handlers.enum_handler import EnumHandler
    from ppobj.handlers.exception_handler import ExceptionHandler

    # Import fallback last — it always matches
    from ppobj.handlers.fallback_handler import FallbackHandler
    from ppobj.handlers.generator_handler import GeneratorHandler
    from ppobj.handlers.http_handler import HttpHandler
    from ppobj.handlers.primitives import PrimitiveHandler
    from ppobj.handlers.pydantic_handler import PydanticHandler
    from ppobj.handlers.stdlib_handler import StdlibHandler

    registry = HandlerRegistry()

    # Order matters: more specific handlers first, fallback last
    # EnumHandler before PrimitiveHandler because IntEnum/StrEnum are also int/str
    registry.register(EnumHandler())
    registry.register(DatetimeHandler())
    registry.register(PrimitiveHandler())
    registry.register(StdlibHandler())
    registry.register(BuiltinsHandler())
    registry.register(CollectionsHandler())
    registry.register(ExceptionHandler())
    registry.register(HttpHandler())
    registry.register(PydanticHandler())
    registry.register(DataclassHandler())
    registry.register(GeneratorHandler())
    registry.register(FallbackHandler())

    return registry
