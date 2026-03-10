"""Tests for pydantic BaseModel serialization."""

from __future__ import annotations

from pydantic import BaseModel

from ppobj import to_dict


class SimpleModel(BaseModel):
    name: str
    age: int


class Address(BaseModel):
    street: str
    city: str
    zip_code: str


class UserWithAddress(BaseModel):
    user: SimpleModel
    address: Address


class OptionalFields(BaseModel):
    required: str
    optional: str | None = None
    with_default: int = 42


class TestPydanticSimple:
    def test_simple_model(self):
        result = to_dict(SimpleModel(name="Alice", age=30))
        assert result == {"name": "Alice", "age": 30}

    def test_empty_optional(self):
        result = to_dict(OptionalFields(required="yes"))
        assert result["required"] == "yes"
        assert result["optional"] is None
        assert result["with_default"] == 42

    def test_optional_filled(self):
        result = to_dict(OptionalFields(required="yes", optional="also yes"))
        assert result["optional"] == "also yes"


class TestPydanticNested:
    def test_nested_models(self):
        obj = UserWithAddress(
            user=SimpleModel(name="Bob", age=25),
            address=Address(street="123 Main", city="NYC", zip_code="10001"),
        )
        result = to_dict(obj)
        assert result["user"]["name"] == "Bob"
        assert result["address"]["city"] == "NYC"


class TestPydanticWithValidation:
    def test_model_with_list(self):
        class Team(BaseModel):
            name: str
            members: list[str]

        result = to_dict(Team(name="dev", members=["Alice", "Bob"]))
        assert result == {"name": "dev", "members": ["Alice", "Bob"]}

    def test_model_with_dict(self):
        class Config(BaseModel):
            settings: dict[str, int]

        result = to_dict(Config(settings={"timeout": 30, "retries": 3}))
        assert result == {"settings": {"timeout": 30, "retries": 3}}
