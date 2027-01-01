"""In-memory linked page ledger; hashes detect changes, not malicious rewriting."""

import logging
from collections.abc import Mapping
from typing import Any

from .hashing import ObjectHash
from .mapping import DictObject
from .navigation import IterChain

logger = logging.getLogger(__name__)


class LedgerPagesChain(ObjectHash, IterChain, dict[int, dict[str, Any]]):
    """Pages keyed by positive integer indices."""

    def new_page(self, data: Mapping[str, Any]) -> None:
        """Append a page and link it to the previous page's digest."""
        index = max(self, default=0) + 1
        page = dict(data)
        page["previous_hash"] = self.hasher(self[max(self)]) if self else "0"
        self[index] = page
        self.current_index = index
        logger.debug("Added page %s", index)

    def update_page(self, data: Mapping[str, Any], page_index: int | None = None) -> None:
        """Replace a page; downstream hashes must be regenerated explicitly."""
        index = self.current_index if page_index is None else page_index
        if index not in self:
            raise KeyError(index)
        self[index] = dict(data)

    def delete_page(self, page_index: int | None = None) -> None:
        """Delete a page by key, defaulting to the current cursor key."""
        index = self.current_index if page_index is None else page_index
        del self[index]

    @property
    def current_page(self) -> DictObject | None:
        """Return the current page as an attribute-access mapping."""
        value = self.current_index_value
        return DictObject(value) if value is not None else None

    def generate_chain(self) -> None:
        """Recompute links in sorted key order without moving the cursor."""
        previous: int | None = None
        for index in sorted(self):
            self[index]["previous_hash"] = (
                "0" if previous is None else self.hasher(self[previous])
            )
            previous = index
        logger.debug("Regenerated %d page links", len(self))

    @property
    def is_valid_chain(self) -> bool:
        """Return whether every page links to the preceding page digest."""
        previous: int | None = None
        for index in sorted(self):
            expected = "0" if previous is None else self.hasher(self[previous])
            if self[index].get("previous_hash") != expected:
                return False
            previous = index
        return True

    def generate_previous_hash(self) -> None:
        keys = sorted(self)
        if self.current_index not in keys:
            raise KeyError(self.current_index)
        position = keys.index(self.current_index)
        self[self.current_index]["previous_hash"] = (
            self.hasher(self[keys[position - 1]]) if position else "0"
        )
