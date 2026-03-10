"""Dataclasses, enums, and datetime: pprint uses Python repr, ppobj uses JSON.

Note: pprint handles dataclasses well since Python 3.10.
The difference here is output format — Python repr syntax vs structured JSON.
"""

import pprint
from collections import OrderedDict, deque, namedtuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum, IntEnum

from ppobj import pp

# --- Dataclass ---
print("=" * 60)
print("1. Dataclass")
print("=" * 60)


@dataclass
class Task:
    title: str
    priority: int
    tags: list[str] = field(default_factory=list)
    done: bool = False


task = Task("Fix login bug", priority=1, tags=["backend", "urgent"])

print("\n--- pprint ---")
pprint.pprint(task)

print("\n--- ppobj ---")
pp(task)


# --- Nested dataclasses ---
print("\n" + "=" * 60)
print("2. Nested dataclasses")
print("=" * 60)


@dataclass
class Team:
    name: str
    members: list[str]


@dataclass
class Project:
    title: str
    team: Team
    deadline: datetime
    tasks: list[Task]


project = Project(
    title="App Redesign",
    team=Team("Frontend", ["Alice", "Bob"]),
    deadline=datetime(2026, 6, 15, 9, 0),
    tasks=[
        Task("Design mockups", 1, ["design"]),
        Task("Implement components", 2, ["dev"], done=True),
    ],
)

print("\n--- pprint ---")
pprint.pprint(project)

print("\n--- ppobj ---")
pp(project)


# --- Enum ---
print("\n" + "=" * 60)
print("3. Enums")
print("=" * 60)


class Color(Enum):
    RED = "red"
    GREEN = "green"
    BLUE = "blue"


class Priority(IntEnum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3


print("\n--- pprint ---")
pprint.pprint(Color.RED)
pprint.pprint(Priority.HIGH)
pprint.pprint([Color.RED, Color.GREEN, Priority.MEDIUM])

print("\n--- ppobj ---")
pp(Color.RED)
pp(Priority.HIGH)
pp([Color.RED, Color.GREEN, Priority.MEDIUM])


# --- Datetime ---
print("\n" + "=" * 60)
print("4. Datetime and timedelta")
print("=" * 60)

now = datetime(2026, 3, 10, 14, 30, 0)
delta = timedelta(days=7, hours=3, minutes=15)

print("\n--- pprint ---")
pprint.pprint(now)
pprint.pprint(delta)

print("\n--- ppobj ---")
pp(now)
pp(delta)


# --- Collections ---
print("\n" + "=" * 60)
print("5. Named tuples and deques")
print("=" * 60)

Coordinate = namedtuple("Coordinate", ["lat", "lng", "label"])
coords = [
    Coordinate(40.7128, -74.0060, "New York"),
    Coordinate(51.5074, -0.1278, "London"),
]

history = deque(["page1", "page2", "page3"], maxlen=5)

print("\n--- pprint ---")
pprint.pprint(coords)
pprint.pprint(history)

print("\n--- ppobj ---")
pp(coords)
pp(history)
