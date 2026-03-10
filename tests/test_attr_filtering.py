"""Tests for attribute visibility filtering and callable exclusion."""

from __future__ import annotations

from ppobj import PrettyPrinter


class ObjWithMixedAttrs:
    """Test object with public, protected, and private attributes."""

    def __init__(self) -> None:
        self.public = "visible"
        self._protected = "semi-visible"
        self.__private = "hidden"

    def method(self) -> str:
        return "callable"


class ObjWithCallableAttr:
    """Test object with a callable stored as an attribute."""

    def __init__(self) -> None:
        self.name = "test"
        self.callback = lambda: None
        self.count = 42


class ObjWithSlots:
    __slots__ = ("public_slot", "_protected_slot", "__private_slot")

    def __init__(self) -> None:
        self.public_slot = "pub"
        self._protected_slot = "prot"
        self.__private_slot = "priv"


class TestVisibilityPublic:
    """Default mode: only public (no _ prefix) attributes."""

    def test_default_excludes_underscore_attrs(self):
        printer = PrettyPrinter()
        result = printer.to_dict(ObjWithMixedAttrs())
        assert "public" in result
        assert "_protected" not in result
        # __private gets name-mangled to _ObjWithMixedAttrs__private
        assert "_ObjWithMixedAttrs__private" not in result

    def test_explicit_public_mode(self):
        printer = PrettyPrinter(attr_visibility="public")
        result = printer.to_dict(ObjWithMixedAttrs())
        assert "public" in result
        assert "_protected" not in result

    def test_slots_public_only(self):
        printer = PrettyPrinter(attr_visibility="public")
        result = printer.to_dict(ObjWithSlots())
        assert "public_slot" in result
        assert "_protected_slot" not in result


class TestVisibilityProtected:
    """Protected mode: include single-underscore, exclude dunder."""

    def test_protected_includes_single_underscore(self):
        printer = PrettyPrinter(attr_visibility="protected")
        result = printer.to_dict(ObjWithMixedAttrs())
        assert "public" in result
        assert "_protected" in result

    def test_protected_excludes_dunder(self):
        printer = PrettyPrinter(attr_visibility="protected")
        obj = ObjWithMixedAttrs()
        # Manually add a dunder-style attr to __dict__
        obj.__dict__["__special__"] = "nope"
        result = printer.to_dict(obj)
        assert "__special__" not in result

    def test_slots_protected(self):
        printer = PrettyPrinter(attr_visibility="protected")
        result = printer.to_dict(ObjWithSlots())
        assert "public_slot" in result
        assert "_protected_slot" in result


class TestVisibilityAll:
    """All mode: include everything."""

    def test_all_includes_underscore(self):
        printer = PrettyPrinter(attr_visibility="all")
        result = printer.to_dict(ObjWithMixedAttrs())
        assert "public" in result
        assert "_protected" in result

    def test_all_includes_dunder(self):
        printer = PrettyPrinter(attr_visibility="all")
        obj = ObjWithMixedAttrs()
        obj.__dict__["__special__"] = "yes"
        result = printer.to_dict(obj)
        assert "__special__" in result


class TestCallableFiltering:
    """Callable attributes are excluded by default."""

    def test_default_excludes_callables(self):
        printer = PrettyPrinter()
        result = printer.to_dict(ObjWithCallableAttr())
        assert "name" in result
        assert "count" in result
        assert "callback" not in result

    def test_include_callables(self):
        printer = PrettyPrinter(include_callables=True)
        result = printer.to_dict(ObjWithCallableAttr())
        assert "name" in result
        assert "callback" in result

    def test_methods_excluded_by_default(self):
        printer = PrettyPrinter(attr_visibility="all", include_callables=False)
        result = printer.to_dict(ObjWithMixedAttrs())
        # Methods come from the class, not __dict__, so they won't appear
        # in __dict__ extraction. But callable attrs in __dict__ should be filtered.
        assert "method" not in result


class TestExcludeAttrs:
    """Explicit exclude list removes specific attributes."""

    def test_exclude_specific_attr(self):
        printer = PrettyPrinter(exclude_attrs=frozenset({"public"}))
        result = printer.to_dict(ObjWithMixedAttrs())
        assert "public" not in result

    def test_exclude_multiple_attrs(self):
        printer = PrettyPrinter(
            attr_visibility="protected",
            exclude_attrs=frozenset({"public", "_protected"}),
        )
        result = printer.to_dict(ObjWithMixedAttrs())
        assert "public" not in result
        assert "_protected" not in result

    def test_exclude_slots_attr(self):
        printer = PrettyPrinter(exclude_attrs=frozenset({"public_slot"}))
        result = printer.to_dict(ObjWithSlots())
        assert "public_slot" not in result


class TestIncludeAttrs:
    """Explicit include list overrides visibility and exclude rules."""

    def test_include_overrides_visibility(self):
        printer = PrettyPrinter(
            attr_visibility="public",
            include_attrs=frozenset({"_protected"}),
        )
        result = printer.to_dict(ObjWithMixedAttrs())
        assert "public" in result
        assert "_protected" in result

    def test_include_overrides_exclude(self):
        printer = PrettyPrinter(
            exclude_attrs=frozenset({"public"}),
            include_attrs=frozenset({"public"}),
        )
        result = printer.to_dict(ObjWithMixedAttrs())
        # include_attrs takes priority over exclude_attrs
        assert "public" in result

    def test_include_overrides_callable_filter(self):
        printer = PrettyPrinter(
            include_callables=False,
            include_attrs=frozenset({"callback"}),
        )
        result = printer.to_dict(ObjWithCallableAttr())
        assert "callback" in result


class TestExceptionAttrFiltering:
    """Exception handler respects attribute filtering."""

    def test_exception_custom_attrs_visible(self):
        class DetailedError(Exception):
            def __init__(self, msg: str, code: int) -> None:
                super().__init__(msg)
                self.code = code
                self._internal = "hidden"

        printer = PrettyPrinter()
        result = printer.to_dict(DetailedError("fail", 500))
        assert result["attributes"]["code"] == 500
        assert "_internal" not in result.get("attributes", {})

    def test_exception_protected_visibility(self):
        class DetailedError(Exception):
            def __init__(self, msg: str) -> None:
                super().__init__(msg)
                self._detail = "internal info"

        printer = PrettyPrinter(attr_visibility="protected")
        result = printer.to_dict(DetailedError("fail"))
        assert "_detail" in result.get("attributes", {})

    def test_exception_exclude_attr(self):
        class DetailedError(Exception):
            def __init__(self, msg: str) -> None:
                super().__init__(msg)
                self.code = 500
                self.detail = "sensitive"

        printer = PrettyPrinter(exclude_attrs=frozenset({"detail"}))
        result = printer.to_dict(DetailedError("fail"))
        assert result["attributes"]["code"] == 500
        assert "detail" not in result.get("attributes", {})


class TestCombinedFiltering:
    """Test combinations of visibility + exclude + include + callables."""

    def test_protected_with_exclude_and_include_callables(self):
        printer = PrettyPrinter(
            attr_visibility="protected",
            include_callables=True,
            exclude_attrs=frozenset({"_protected"}),
        )
        result = printer.to_dict(ObjWithMixedAttrs())
        assert "public" in result
        assert "_protected" not in result

    def test_all_visibility_with_callable_exclusion(self):
        printer = PrettyPrinter(
            attr_visibility="all",
            include_callables=False,
        )
        result = printer.to_dict(ObjWithCallableAttr())
        assert "name" in result
        assert "count" in result
        assert "callback" not in result

    def test_public_with_include_overrides_everything(self):
        printer = PrettyPrinter(
            attr_visibility="public",
            include_callables=False,
            exclude_attrs=frozenset({"_protected"}),
            include_attrs=frozenset({"_protected", "callback"}),
        )
        obj = ObjWithMixedAttrs()
        obj.callback = lambda: None  # type: ignore[attr-defined]
        result = printer.to_dict(obj)
        # include_attrs overrides both visibility and exclude
        assert "_protected" in result
        assert "callback" in result
