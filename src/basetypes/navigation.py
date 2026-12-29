"""Navigation helpers for sequences and integer-keyed chains."""

from __future__ import annotations

import warnings
from collections.abc import Iterator
from typing import Any, Protocol


class _SequenceHost(Protocol):
    """Structural contract required by sequence navigation mixins."""

    current_index: int
    loop: bool

    def set_index (self , idx: int) -> None : ...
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
        """Set the cursor to a valid sequence index.

        Negative indices are interpreted as in Python's normal indexing.
        Raises :class:`IndexError` when *idx* is out of range.
        """
        length = len(self)
        if idx < 0:
            idx += length
        if idx < 0 or idx >= length:
            raise IndexError(
                f"index {idx} out of range for {type(self).__name__} "
                f"of length {length}"
            )
        self.current_index = idx

    def set_current_index(self: _SequenceHost, idx: int) -> None:
        """Alias for :meth:`set_index`; matches the ``current_index`` property."""
        self.set_index(idx)

    def set_index_by_value(self: _SequenceHost, value: Any) -> None:
        """Set the cursor to the position of *value*."""
        self.current_index = self.index(value)


class Iter:
    """Mixin for list-like iterable types with cursor-based navigation.

    The host class is expected to implement ``__getitem__`` and ``__len__``
    (for example by inheriting from ``list``).
    """

    current_index: int = 0
    loop: bool = False

    # ------------------------------------------------------------------
    # cursor state
    # ------------------------------------------------------------------
    @property
    def current_index_value(self) -> Any:
        """Element at the current cursor position."""
        return self[self.current_index]  # type: ignore[index]

    @property
    def last_value_index(self) -> int:
        """Index of the last element, or ``0`` for an empty sequence."""
        return max(len(self) - 1, 0)  # type: ignore[arg-type]

    # ------------------------------------------------------------------
    # endpoints
    # ------------------------------------------------------------------
    @property
    def first_element(self) -> Any:
        """First element of the sequence."""
        return self[0]  # type: ignore[index]

    @property
    def last_element(self) -> Any:
        """Last element of the sequence."""
        return self[-1]  # type: ignore[index]

    def both_end_of_the_list(self) -> bool:
        """Return ``True`` when the cursor is at both ends of the sequence.

        This is only possible for a single-element sequence with the cursor
        sitting on that element (index ``0``).
        """
        return len(self) == 1 and self.current_index == 0  # type: ignore[arg-type]

    def both_end_of_the_lis(self) -> bool:
        """Deprecated misspelled alias for :meth:`both_end_of_the_list`."""
        warnings.warn(
            "both_end_of_the_lis is deprecated (typo); "
            "use both_end_of_the_list instead",
            DeprecationWarning,
            stacklevel=2,
        )
        return self.both_end_of_the_list()

    # ------------------------------------------------------------------
    # movement
    # ------------------------------------------------------------------
    @property
    def next(self) -> Any:
        """Advance the cursor and return the new current value.

        Raises :class:`StopIteration` when moving past the end while
        ``loop`` is ``False``. When ``loop`` is ``True``, wraps around to
        the first element. Also raises :class:`StopIteration` on an empty
        sequence.
        """
        length = len(self)  # type: ignore[arg-type]
        if length == 0:
            raise StopIteration
        next_idx = self.current_index + 1
        if next_idx >= length:
            if not self.loop:
                raise StopIteration
            next_idx = 0
        self.current_index = next_idx
        return self[next_idx]  # type: ignore[index]

    @property
    def previous(self) -> Any:
        """Move the cursor backward and return the new current value.

        Raises :class:`StopIteration` when moving before the start while
        ``loop`` is ``False``. When ``loop`` is ``True``, wraps around to
        the last element. Also raises :class:`StopIteration` on an empty
        sequence.
        """
        length = len(self)  # type: ignore[arg-type]
        if length == 0:
            raise StopIteration
        prev_idx = self.current_index - 1
        if prev_idx < 0:
            if not self.loop:
                raise StopIteration
            prev_idx = length - 1
        self.current_index = prev_idx
        return self[prev_idx]  # type: ignore[index]

    def move_element(self, element_index: int, insert_index: int) -> None:
        """Move the element at *element_index* to *insert_index* in place.

        Both indices refer to positions in the list *before* the move.
        After the call, the moved element sits at ``insert_index`` in the
        resulting list. If the two indices are equal the call is a no-op.
        """
        if element_index == insert_index:
            return
        element = self.pop(element_index)  # type: ignore[attr-defined]
        self.insert(insert_index, element)  # type: ignore[attr-defined]

    # ------------------------------------------------------------------
    # index mutation
    # ------------------------------------------------------------------
    def set_index(self, idx: int) -> None:
        """Set the cursor to ``idx``.

        Negative indices are interpreted as in Python's normal indexing
        (``-1`` is the last element). Raises :class:`IndexError` when the
        index is out of range.
        """
        length = len(self)  # type: ignore[arg-type]
        if idx < 0:
            idx += length
        if idx < 0 or idx >= length:
            raise IndexError(
                f"index {idx} out of range for length {length}"
            )
        self.current_index = idx

    def set_current_index(self, idx: int) -> None:
        """Alias for :meth:`set_index`; matches the ``current_index`` property."""
        self.set_index(idx)

    def set_index_by_value(self, value: Any) -> None:
        """Set the cursor to the position of *value*."""
        self.current_index = self.index(value)  # type: ignore[attr-defined]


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
