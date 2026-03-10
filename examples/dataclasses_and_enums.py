"""Examples with dataclasses, enums, and other Python types."""

import datetime
import enum
from collections import Counter, OrderedDict, defaultdict, deque, namedtuple
from dataclasses import dataclass, field

from ppobj import pp

# --- Dataclass ---
print("=== Dataclass ===")


@dataclass
class User:
    name: str
    email: str
    age: int
    roles: list[str] = field(default_factory=list)


user = User("Alice", "alice@example.com", 30, roles=["admin", "editor"])
pp(user)

# --- Nested Dataclass ---
print("\n=== Nested Dataclass ===")


@dataclass
class Address:
    street: str
    city: str
    country: str


@dataclass
class Company:
    name: str
    address: Address
    employees: list[User]


company = Company(
    name="Acme Corp",
    address=Address("456 Oak Ave", "Portland", "US"),
    employees=[
        User("Bob", "bob@acme.com", 28),
        User("Charlie", "charlie@acme.com", 35, roles=["dev"]),
    ],
)
pp(company)

# --- Enum ---
print("\n=== Enum ===")


class Status(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"


class Priority(enum.IntEnum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3


pp(Status.ACTIVE)
pp(Priority.HIGH)

# --- Datetime ---
print("\n=== Datetime ===")
pp(datetime.datetime.now())
pp(datetime.timedelta(days=3, hours=5, minutes=30))

# --- Collections ---
print("\n=== Collections ===")
pp(OrderedDict([("first", 1), ("second", 2), ("third", 3)]))

dd = defaultdict(list)
dd["fruits"].extend(["apple", "banana"])
dd["vegs"].append("carrot")
pp(dd)

pp(Counter("mississippi"))
pp(deque([1, 2, 3, 4, 5], maxlen=10))

Point = namedtuple("Point", ["x", "y", "z"])
pp(Point(1.0, 2.5, -0.3))

# --- Sets and special types ---
print("\n=== Special Types ===")
pp({1, 2, 3, 4, 5})
pp(range(0, 100, 5))
pp(complex(3, 4))
pp(b"hello bytes")
