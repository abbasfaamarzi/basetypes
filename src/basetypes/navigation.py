"""Navigation helpers for sequences and integer-keyed chains."""

from __future__ import annotations

import warnings
from collections.abc import Iterator
from typing import Any, Protocol


class _SequenceHost(Protocol):
    """Structural contract required by sequence navigation mixins."""

    current_index: int
    loop: bool

    def __len__(self) -> int: ...
    def __getitem__(self, index: int) -> Any: ...
    def __iter__(self) -> Iterator[Any]: ...
    def index(self, value: Any) -> int: ...
    def insert(self, index: int, value: Any) -> None: ...
    def pop(self, index: int = -1) -> Any: ...
    def move_element(self, element_index: int, insert_index: int) -> None: ...

    @property
    def next(self) -> Any: ...

    @property
    def first_element(self) -> Any | None: ...

    @property
    def last_element(self) -> Any | None: ...

    @property
    def current_index_value(self) -> Any | None: ...

    @property
    def last_value_index(self) -> int: ...

    @property
    def both_end_of_the_list(self) -> tuple[Any | None, Any | None]: ...


class _IntegerMappingHost(Protocol):
    """Structural contract required by integer-keyed mapping navigation."""

    current_index: int
    loop: bool

    def __len__(self) -> int: ...
    def __iter__(self) -> Iterator[int]: ...
    def __getitem__(self, key: int) -> Any: ...
    def get(self, key: int, default: Any = None) -> Any: ...

    @property
    def current_index_value(self) -> Any | None: ...

    @property
    def first_element(self) -> Any | None: ...

    @property
    def last_element(self) -> Any | None: ...

    @property
    def last_value_index(self) -> int: ...

    @property
    def both_end_of_the_list(self) -> tuple[Any | None, Any | None]: ...

    def _step(self, delta: int) -> Any | None: ...


class Indexing:
    """Cursor helpers for sequence-like host classes.

    The host class must provide the sequence operations described by
    ``_SequenceHost``. This mixin does not inherit from a concrete collection.
    """

    current_index: int = 0

    @property
    def first_element(self: _SequenceHost) -> Any | None:
        """Return the first element, or ``None`` when empty."""
        return self[0] if len(self) else None

    @property
    def last_element(self: _SequenceHost) -> Any | None:
        """Return the last element, or ``None`` when empty."""
        return self[-1] if len(self) else None

    def set_index(self: _SequenceHost, idx: int) -> None:
        """Set the cursor to a valid sequence index."""
        if not 0 <= idx < len(self):
            raise IndexError(
                f"index {idx} out of range for {type(self).__name__} "
                f"of length {len(self)}"
            )
        self.current_index = idx

    def set_index_by_value(self: _SequenceHost, value: Any) -> None:
        """Set the cursor to the position of *value*."""
        self.current_index = self.index(value)


class Iter(Indexing):
    """Bidirectional cursor navigation for mutable sequence-like classes."""

    loop: bool = False

    @property
    def current_index_value(self: _SequenceHost) -> Any | None:
        """Return the element at the cursor, or ``None`` when empty."""
        return self[self.current_index] if len(self) else None

    @property
    def last_value_index(self: _SequenceHost) -> int:
        """Return the index of the final element, or ``-1`` when empty."""
        return len(self) - 1

    @property
    def next(self: _SequenceHost) -> Any:
        """Advance and return the next element; raise at the end if not looping."""
        if len(self) == 0:
            raise StopIteration
        if self.current_index >= len(self) - 1:
            if not self.loop:
                raise StopIteration
            self.current_index = 0
        else:
            self.current_index += 1
        return self[self.current_index]

    @property
    def previous(self: _SequenceHost) -> Any:
        """Move backward and return the previous element; raise at the start."""
        if len(self) == 0:
            raise StopIteration
        if self.current_index <= 0:
            if not self.loop:
                raise StopIteration
            self.current_index = len(self) - 1
        else:
            self.current_index -= 1
        return self[self.current_index]

    def move_element(
        self: _SequenceHost,
        element_index: int,
        insert_index: int,
    ) -> None:
        """Move an element from one sequence index to another."""
        self.insert(insert_index, self.pop(element_index))

    def move_current_value_to_index(
        self: _SequenceHost,
        element_index: int,
    ) -> None:
        """Move the current element to *element_index*."""
        self.move_element(self.current_index, element_index)

    def nex_block(self: _SequenceHost) -> None:
        """Advance the cursor once, ignoring the returned value."""
        _ = self.next

    @property
    def first_and_last(
        self: _SequenceHost,
    ) -> tuple[Any | None, Any | None]:
        """Return the first and last sequence elements."""
        return self.first_element, self.last_element

    @property
    def both_end_of_the_list(
        self: _SequenceHost,
    ) -> tuple[Any | None, Any | None]:
        """Compatibility alias returning the first and last elements."""
        return self.first_element, self.last_element

    @property
    def both_end_of_the_lis(
        self: _SequenceHost,
    ) -> tuple[Any | None, Any | None]:
        """Deprecated misspelled alias; use ``both_end_of_the_list``."""
        warnings.warn(
            "both_end_of_the_lis is deprecated (typo); "
            "use both_end_of_the_list instead",
            DeprecationWarning,
            stacklevel=2,
        )
        return self.both_end_of_the_list


class IterChain:
    """Cursor navigation for mappings with integer keys.

    Unlike ``Iter``, this mixin navigates sorted mapping keys rather than
    sequence offsets. It does not inherit from ``dict`` or another mapping.
    """

    loop: bool = False
    current_index: int = 0

    @property
    def length(self: _IntegerMappingHost) -> int:
        """Return the number of entries in the chain."""
        return len(self)

    @property
    def current_index_value(self: _IntegerMappingHost) -> Any | None:
        """Return the value at the current key, or ``None`` if absent."""
        return self.get(self.current_index)

    @property
    def last_value_index(self: _IntegerMappingHost) -> int:
        """Return the largest key, or zero for an empty chain."""
        return max(self, default=0)

    @property
    def new_index(self: _IntegerMappingHost) -> int:
        """Return the next integer key after the largest existing key."""
        return self.last_value_index + 1

    @property
    def first_element(self: _IntegerMappingHost) -> Any | None:
        """Return the value at the smallest key, or ``None`` when empty."""
        return self[min(self)] if len(self) else None

    @property
    def last_element(self: _IntegerMappingHost) -> Any | None:
        """Return the value at the largest key, or ``None`` when empty."""
        return self[max(self)] if len(self) else None

    def _step(self: _IntegerMappingHost, delta: int) -> Any | None:
        """Move by *delta* positions in sorted-key order."""
        keys = sorted(self)
        if not keys:
            return None
        if self.current_index not in keys:
            if delta < 0:
                return None
            self.current_index = keys[0]
            return self.current_index_value
        position = keys.index(self.current_index) + delta
        if not 0 <= position < len(keys):
            if not self.loop:
                return None
            position %= len(keys)
        self.current_index = keys[position]
        return self.current_index_value

    @property
    def next(self: _IntegerMappingHost) -> Any | None:
        """Advance to the next key and return its value."""
        return self._step(1)

    @property
    def previous(self: _IntegerMappingHost) -> Any | None:
        """Move to the previous key and return its value."""
        return self._step(-1)

    @property
    def first_and_last(
        self: _IntegerMappingHost,
    ) -> tuple[Any | None, Any | None]:
        """Return the values at the smallest and largest keys."""
        return self.first_element, self.last_element

    @property
    def both_end_of_the_list(
        self: _IntegerMappingHost,
    ) -> tuple[Any | None, Any | None]:
        """Compatibility alias returning the first and last values."""
        return self.first_element, self.last_element

    @property
    def both_end_of_the_lis(
        self: _IntegerMappingHost,
    ) -> tuple[Any | None, Any | None]:
        """Deprecated misspelled alias; use ``both_end_of_the_list``."""
        warnings.warn(
            "both_end_of_the_lis is deprecated (typo); "
            "use both_end_of_the_list instead",
            DeprecationWarning,
            stacklevel=2,
        )
        return self.both_end_of_the_list