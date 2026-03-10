"""Examples with complex and unusual Python objects.

Shows that ppobj handles any object gracefully.
"""

import pathlib
import re
import uuid
from decimal import Decimal

from ppobj import pp

# --- Path ---
print("=== Path ===")
pp(pathlib.Path("/home/user/documents/report.pdf"))

# --- UUID ---
print("\n=== UUID ===")
pp(uuid.uuid4())

# --- Decimal ---
print("\n=== Decimal ===")
pp(Decimal("3.14159265358979"))

# --- Regex Pattern ---
print("\n=== Regex ===")
pp(re.compile(r"^\d{3}-\d{3}-\d{4}$", re.IGNORECASE | re.MULTILINE))

# --- Exceptions ---
print("\n=== Exceptions ===")
pp(ValueError("something went wrong"))

try:
    1 / 0
except ZeroDivisionError as exc:
    pp(exc)

try:
    open("/nonexistent/file.txt")
except FileNotFoundError as exc:
    pp(exc)

# --- Chained exception ---
print("\n=== Chained Exception ===")
try:
    try:
        int("not_a_number")
    except ValueError as e:
        raise RuntimeError("Processing failed") from e
except RuntimeError as exc:
    pp(exc)

# --- Generator ---
print("\n=== Generator (consumed on serialization) ===")
pp(x ** 2 for x in range(10))

# --- Custom class ---
print("\n=== Custom class ===")


class Config:
    def __init__(self):
        self.debug = True
        self.database_url = "postgresql://localhost/mydb"
        self.max_connections = 10
        self.allowed_hosts = ["localhost", "example.com"]
        self.features = {"dark_mode": True, "beta": False}


pp(Config())

# --- Custom class with __slots__ ---
print("\n=== Slotted class ===")


class Vector:
    __slots__ = ("x", "y", "z")

    def __init__(self, x, y, z):
        self.x = x
        self.y = y
        self.z = z


pp(Vector(1.0, 2.0, 3.0))

# --- Circular reference ---
print("\n=== Circular reference (handled gracefully) ===")
data = {"name": "root", "children": []}
data["children"].append(data)  # circular!
pp(data)

# --- Deeply nested ---
print("\n=== Deep nesting ===")
obj = {"value": "leaf"}
for i in range(25):
    obj = {"level": i, "child": obj}
pp(obj)
