"""Custom objects: pprint shows <object at 0x...>, ppobj shows attributes."""

import pprint

from ppobj import pp

# --- A typical application class ---
print("=" * 60)
print("1. Custom class with attributes")
print("=" * 60)


class DatabaseConfig:
    def __init__(self):
        self.host = "localhost"
        self.port = 5432
        self.database = "myapp"
        self.pool_size = 10
        self.ssl = True
        self.options = {"timeout": 30, "retry": 3}


config = DatabaseConfig()

print("\n--- pprint ---")
pprint.pprint(config)

print("\n--- ppobj ---")
pp(config)


# --- Nested custom objects ---
print("\n" + "=" * 60)
print("2. Nested custom objects")
print("=" * 60)


class Address:
    def __init__(self, street, city, country):
        self.street = street
        self.city = city
        self.country = country


class User:
    def __init__(self, name, email, address):
        self.name = name
        self.email = email
        self.address = address
        self.roles = ["admin", "editor"]


user = User("Alice", "alice@example.com", Address("123 Main St", "Springfield", "US"))

print("\n--- pprint ---")
pprint.pprint(user)

print("\n--- ppobj ---")
pp(user)


# --- Slotted class ---
print("\n" + "=" * 60)
print("3. __slots__ class")
print("=" * 60)


class Point3D:
    __slots__ = ("x", "y", "z")

    def __init__(self, x, y, z):
        self.x = x
        self.y = y
        self.z = z


point = Point3D(1.5, 2.7, 3.9)

print("\n--- pprint ---")
pprint.pprint(point)

print("\n--- ppobj ---")
pp(point)


# --- Class with mixed public/private attributes ---
print("\n" + "=" * 60)
print("4. Class with private attributes (ppobj filters by default)")
print("=" * 60)


class Session:
    def __init__(self, user_id, token):
        self.user_id = user_id
        self.active = True
        self._token = token
        self._internal_state = {"retries": 0}


session = Session(42, "secret-abc-123")

print("\n--- pprint ---")
pprint.pprint(session)

print("\n--- ppobj (public only, default) ---")
pp(session)
