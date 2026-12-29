"""Set operation mixin with an explicit structural host contract."""

from __future__ import annotations

from collections.abc import Iterator
from collections.abc import Set as AbstractSet
from typing import Any, Protocol, TypeVar

_T = TypeVar("_T")


class _SetHost(Protocol[_T]):
    """Operations required from a set-like host class."""

    def add(self, element: _T) -> None: ...
    def discard(self, element: _T) -> None: ...
    def clear(self) -> None: ...
    def __or__(self, other: AbstractSet[_T]) -> set[_T]: ...
    def __and__(self, other: AbstractSet[Any]) -> set[_T]: ...
    def __sub__(self, other: AbstractSet[Any]) -> set[_T]: ...
    def __xor__(self, other: AbstractSet[_T]) -> set[_T]: ...
    def __contains__(self, element: object) -> bool: ...
    def __iter__(self) -> Iterator[_T]: ...


class SetOperation:
    """Extend a set-like class with convenience methods.

    Use as a mixin, for example: ``class Tags(SetOperation, set[str]): ...``.
    The mixin deliberately does not inherit from ``set``.
    """

    def add_element(self: _SetHost[_T], element: _T) -> None:
        """Add an element to the host set."""
        self.add(element)

    def remove_element(self: _SetHost[_T], element: _T) -> None:
        """Remove an element if present; do not raise when it is absent."""
        self.discard(element)

    def union(self: _SetHost[_T], other_set: AbstractSet[_T]) -> set[_T]:
        """Return the union with another set-like collection."""
        return self | other_set

    def intersection(
        self: _SetHost[_T],
        other_set: AbstractSet[Any],
    ) -> set[_T]:
        """Return the intersection with another set-like collection."""
        return self & other_set

    def difference(
        self: _SetHost[_T],
        other_set: AbstractSet[Any],
    ) -> set[_T]:
        """Return the difference with another set-like collection."""
        return self - other_set

    def symmetric_difference(
        self: _SetHost[_T],
        other_set: AbstractSet[_T],
    ) -> set[_T]:
        """Return the symmetric difference with another set-like collection."""
        return self ^ other_set

    def contains(self: _SetHost[_T], element: object) -> bool:
        """Return whether the host set contains an element."""
        return element in self

    def clear_set(self: _SetHost[_T]) -> None:
        """Remove all elements from the host set."""
        self.clear()

    def get_elements(self: _SetHost[_T]) -> _SetHost[_T]:
        """Return the host set itself."""
        return self
