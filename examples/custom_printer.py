"""Examples of using PrettyPrinter with custom configuration."""

import io

from ppobj import PrettyPrinter
from ppobj.handlers import BaseHandler
from ppobj._types import JsonSerializable, RecurseFn, SerializeContext

# --- Custom indent and sorting ---
print("=== Custom indent + sort_keys ===")
printer = PrettyPrinter(indent=4, sort_keys=True)
printer.pp({"zebra": 1, "apple": 2, "mango": 3})

# --- Limiting depth for large objects ---
print("\n=== Limited depth ===")
deep = {"level": 0}
current = deep
for i in range(1, 15):
    child = {"level": i}
    current["child"] = child
    current = child

limited = PrettyPrinter(max_depth=5)
limited.pp(deep)

# --- Limiting items for large collections ---
print("\n=== Limited items ===")
PrettyPrinter(max_items=5).pp(list(range(100)))

# --- Writing to a file/buffer ---
print("\n=== Write to buffer ===")
buf = io.StringIO()
file_printer = PrettyPrinter(output=buf, indent=4)
file_printer.pp({"saved": "to buffer"})
print(f"Buffer contents ({len(buf.getvalue())} chars):")
print(buf.getvalue())

# --- Custom handler ---
print("\n=== Custom handler ===")


class MoneyAmount:
    def __init__(self, amount: float, currency: str):
        self.amount = amount
        self.currency = currency


class MoneyHandler(BaseHandler):
    def can_handle(self, obj: object) -> bool:
        return isinstance(obj, MoneyAmount)

    def serialize(
        self,
        obj: object,
        *,
        recurse: RecurseFn,
        context: SerializeContext,
    ) -> JsonSerializable:
        assert isinstance(obj, MoneyAmount)
        return f"{obj.currency} {obj.amount:.2f}"


# Without custom handler
print("Default (generic) serialization:")
PrettyPrinter().pp(MoneyAmount(99.99, "USD"))

# With custom handler
from ppobj.handlers import build_default_registry
registry = build_default_registry()
registry.register(MoneyHandler())
custom = PrettyPrinter(registry=registry)
print("\nWith custom handler:")
custom.pp(MoneyAmount(99.99, "USD"))
