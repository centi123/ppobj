"""Safety and limits: pprint crashes on broken __repr__ and has no truncation.

ppobj never crashes (uses safe attribute access) and provides configurable
limits for collection size, string length, and nesting depth.
"""

import pprint
import re
import traceback
from pathlib import Path

from ppobj import pp

# --- Object with a broken __repr__ ---
print("=" * 60)
print("1. Object with broken __repr__")
print("=" * 60)


class Broken:
    def __init__(self):
        self.value = 42

    def __repr__(self):
        raise RuntimeError("repr is broken!")


broken = Broken()

print("\n--- pprint ---")
try:
    pprint.pprint(broken)
except Exception:
    traceback.print_exc()

print("\n--- ppobj (never crashes) ---")
pp(broken)


# --- Object with property that raises ---
print("\n" + "=" * 60)
print("2. Object with problematic property")
print("=" * 60)


class Tricky:
    def __init__(self):
        self.name = "safe"
        self.score = 100

    @property
    def dangerous(self):
        raise ValueError("can't access this!")


tricky = Tricky()

print("\n--- pprint ---")
pprint.pprint(tricky)

print("\n--- ppobj (skips the bad property, shows the rest) ---")
pp(tricky)


# --- Circular reference ---
print("\n" + "=" * 60)
print("3. Circular reference")
print("=" * 60)

a = {"name": "A", "link": None}
b = {"name": "B", "link": a}
a["link"] = b

print("\n--- pprint ---")
pprint.pprint(a)

print("\n--- ppobj ---")
pp(a)


# --- Deeply nested structure ---
print("\n" + "=" * 60)
print("4. Deeply nested (50 levels)")
print("=" * 60)

deep = {"value": "leaf"}
for i in range(50):
    deep = {"level": i, "child": deep}

print("\n--- pprint (depth=5, hides everything beyond) ---")
pprint.pprint(deep, depth=5)

print("\n--- ppobj (max_depth=5, descriptive placeholder at limit) ---")
from ppobj import PrettyPrinter
p = PrettyPrinter(max_depth=5)
p.pp(deep)


# --- Sets and bytes (non-JSON types) ---
print("\n" + "=" * 60)
print("5. Sets and bytes — pprint shows Python syntax, ppobj shows structured JSON")
print("=" * 60)

data = {
    "tags": {"python", "coding", "debug"},
    "payload": b"\x00\x01\x02\xff" * 8,
    "pattern": re.compile(r"\d+", re.IGNORECASE),
    "config_path": Path("/etc/myapp/config.yaml"),
}

print("\n--- pprint ---")
pprint.pprint(data)

print("\n--- ppobj ---")
pp(data)


# --- Large collection truncation ---
print("\n" + "=" * 60)
print("6. Large collection (1000+ items)")
print("=" * 60)

big_list = list(range(2000))

print("\n--- pprint (shows all 2000 items) ---")
output = pprint.pformat(big_list)
print(f"pprint output: {len(output)} chars, {output.count(chr(10))} lines")

print("\n--- ppobj (truncates at max_items with clear message) ---")
p = PrettyPrinter(max_items=10)
p.pp(big_list)


# --- String truncation ---
print("\n" + "=" * 60)
print("7. Very long string")
print("=" * 60)

long_string = "Hello, world! " * 1000  # ~14,000 chars

print("\n--- pprint (dumps the entire string) ---")
output = pprint.pformat(long_string)
print(f"pprint output: {len(output)} chars")

print("\n--- ppobj (truncates with descriptive message) ---")
p = PrettyPrinter(max_string_length=50)
p.pp(long_string)
