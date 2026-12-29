"""Deterministic hashing for JSON-compatible values and text."""

import hashlib
import hmac
import json


class Hash:
    """Hash values using SHA-256."""

    @staticmethod
    def get_hash(data: object) -> str:
        """Hash UTF-8 text or canonical JSON for structured values."""
        serialized = data if isinstance(data, str) else json.dumps(
            data,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
            allow_nan=False,
        )
        return hashlib.sha256(serialized.encode("utf-8")).hexdigest()

    def hasher(self, text: object | None = None) -> str:
        """Hash the supplied value, or the instance when omitted."""
        return self.get_hash(self if text is None else text)

    def is_valid(self, text: object, text_hash: str) -> bool:
        """Compare a digest with the computed digest."""
        return hmac.compare_digest(self.hasher(text), text_hash)


class ObjectHash(Hash):
    """Provide a digest of a JSON-compatible instance."""

    @property
    def ihash(self) -> str:
        """Return the hash of this instance's canonical JSON representation."""
        return self.hasher(self)

    def ihash_eq_hash_of(self, data: object) -> bool:
        """Return whether this instance hash equals the hash of *data*."""
        return hmac.compare_digest(self.ihash, self.hasher(data))
