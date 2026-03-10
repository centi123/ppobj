"""Tests for Exception serialization."""

from __future__ import annotations

from ppobj import to_dict


class TestExceptions:
    def test_value_error(self):
        result = to_dict(ValueError("bad value"))
        assert result["__type__"] == "ValueError"
        assert result["args"] == ["bad value"]

    def test_type_error(self):
        result = to_dict(TypeError("wrong type"))
        assert result["__type__"] == "TypeError"

    def test_os_error_with_errno(self):
        err = OSError(2, "No such file or directory")
        result = to_dict(err)
        # Python maps errno 2 to FileNotFoundError (subclass of OSError)
        assert result["__type__"] in ("OSError", "FileNotFoundError")
        assert result["errno"] == 2

    def test_key_error(self):
        result = to_dict(KeyError("missing"))
        assert result["__type__"] == "KeyError"
        assert result["args"] == ["missing"]

    def test_runtime_error_no_args(self):
        result = to_dict(RuntimeError())
        assert result["args"] == []

    def test_custom_exception_with_attrs(self):
        class ApiError(Exception):
            def __init__(self, message, status_code, detail=None):
                super().__init__(message)
                self.status_code = status_code
                self.detail = detail

        err = ApiError("not found", 404, detail="resource missing")
        result = to_dict(err)
        assert "ApiError" in result["__type__"]
        assert result["args"] == ["not found"]
        assert result["attributes"]["status_code"] == 404
        assert result["attributes"]["detail"] == "resource missing"

    def test_chained_exception_cause(self):
        try:
            try:
                raise ValueError("original")
            except ValueError as e:
                raise RuntimeError("wrapper") from e
        except RuntimeError as exc:
            result = to_dict(exc)

        assert result["__type__"] == "RuntimeError"
        assert result["__cause__"]["__type__"] == "ValueError"
        assert result["__cause__"]["args"] == ["original"]

    def test_chained_exception_context(self):
        try:
            try:
                raise ValueError("first")
            except ValueError:
                raise TypeError("second")  # noqa: B904
        except TypeError as exc:
            result = to_dict(exc)

        assert result["__type__"] == "TypeError"
        assert result["__context__"]["__type__"] == "ValueError"

    def test_exception_with_multiple_args(self):
        result = to_dict(Exception("msg", 42, {"extra": True}))
        assert result["args"] == ["msg", 42, {"extra": True}]
