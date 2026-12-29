"""Byte and naming conversions."""

import re


class Bytes:
    """Hexadecimal decoding helper."""

    @staticmethod
    def hex_to_bytes(hex_string: str) -> bytes:
        """Decode a hexadecimal string into bytes."""
        if not isinstance(hex_string, str):
            raise TypeError("hex_string must be a string")
        return bytes.fromhex(hex_string)


class Hex:
    """Byte encoding helper."""

    @staticmethod
    def bytes_to_hex(data_bytes: bytes) -> str:
        """Encode bytes as a lowercase hexadecimal string."""
        if not isinstance(data_bytes, bytes):
            raise TypeError("data_bytes must be bytes")
        return data_bytes.hex()


class SnakePascalName:
    """Convert identifiers between common naming conventions."""

    COMMON_ACRONYMS = (
        "API", "XML", "JSON", "HTTP", "HTTPS", "URL", "URI", "SQL", "CSS", "HTML"
    )

    @classmethod
    def to_snake_case(cls, original_name: str) -> str:
        """Convert a name to snake_case."""
        text = re.sub(r"(.)([A-Z][a-z]+)", r"\1_\2", original_name)
        text = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", text)
        return re.sub(r"[-\s]+", "_", text).lower()

    @classmethod
    def to_pascal_case(cls, original_name: str, preserve_acronyms: bool = True) -> str:
        """Convert a name to PascalCase, optionally preserving known acronyms."""
        parts = cls.to_snake_case(original_name).split("_")
        return "".join(
            part.upper() if preserve_acronyms and part.upper() in cls.COMMON_ACRONYMS
            else part.capitalize()
            for part in parts
        )

    @classmethod
    def to_camel_case(cls, original_name: str, preserve_acronyms: bool = True) -> str:
        """Convert a name to camelCase."""
        parts = cls.to_snake_case(original_name).split("_")
        return parts[0] + cls.to_pascal_case("_".join(parts[1:]), preserve_acronyms)

    @classmethod
    def to_kebab_case(cls, original_name: str) -> str:
        """Convert a name to kebab-case."""
        return cls.to_snake_case(original_name).replace("_", "-")

    @classmethod
    def detect_case(cls, text: str) -> str:
        """Return the naming convention inferred from a string."""
        if "_" in text:
            return "snake_case"
        if "-" in text:
            return "kebab-case"
        if text and text[0].isupper():
            return "PascalCase"
        if any(character.isupper() for character in text[1:]):
            return "camelCase"
        return "unknown"
