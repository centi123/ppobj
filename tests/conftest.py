"""Shared test fixtures."""

from __future__ import annotations

import dataclasses

import pytest

from ppobj import PrettyPrinter


@dataclasses.dataclass
class SimpleUser:
    name: str
    email: str
    age: int


@dataclasses.dataclass
class Address:
    street: str
    city: str
    zip_code: str


@dataclasses.dataclass
class UserWithAddress:
    user: SimpleUser
    address: Address


class SlottedPoint:
    __slots__ = ("x", "y", "label")

    def __init__(self, x: float, y: float, label: str = "") -> None:
        self.x = x
        self.y = y
        self.label = label


class PlainObject:
    def __init__(self, name: str, value: int) -> None:
        self.name = name
        self.value = value


class Node:
    def __init__(self, name: str) -> None:
        self.name = name
        self.children: list[Node] = []


@pytest.fixture
def printer() -> PrettyPrinter:
    return PrettyPrinter()


@pytest.fixture
def simple_user() -> SimpleUser:
    return SimpleUser(name="Alice", email="alice@example.com", age=30)


@pytest.fixture
def nested_user() -> UserWithAddress:
    return UserWithAddress(
        user=SimpleUser(name="Bob", email="bob@test.com", age=25),
        address=Address(street="123 Main St", city="Springfield", zip_code="12345"),
    )


@pytest.fixture
def circular_dict() -> dict:
    d: dict = {"key": "value"}
    d["self"] = d
    return d


@pytest.fixture
def circular_list() -> list:
    lst: list = [1, 2, 3]
    lst.append(lst)
    return lst


@pytest.fixture
def mutual_ref_nodes() -> tuple[Node, Node]:
    a = Node("A")
    b = Node("B")
    a.children.append(b)
    b.children.append(a)
    return a, b
