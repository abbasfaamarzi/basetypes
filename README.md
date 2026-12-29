

<p align="center">
  <img
    src="basetypes.png"
    alt="basetypes - Python utility library"
    width="100%"
  >
</p>
<p align="center">
  <a href="https://pypi.org/project/basetypes/">
    <img src="https://img.shields.io/pypi/v/basetypes?style=for-the-badge&color=3775A9" alt="PyPI">
  </a>
  &nbsp;
  <a href="https://github.com/abbasfaamarzi/basetypes/actions">
    <img src="https://img.shields.io/github/actions/workflow/status/abbasfaamarzi/basetypes/python-ci.yml?style=for-the-badge&color=3776AB" alt="Python CI">
  </a>
  &nbsp;
  <a href="https://opensource.org/licenses/MIT">
    <img src="https://img.shields.io/badge/License-MIT-F7D046?style=for-the-badge" alt="License: MIT">
  </a>
</p>
# basetypes
**A lightweight, typed Python utility library for everyday data structures and operations.**
  PyPI Python CI License: MIT
`basetypes` provides reusable utilities for data conversion, deterministic hashing, attribute-access dictionaries, class introspection, set operations, sequence navigation, and hash-linked page chains.

Designed for Python 3.10+ with no runtime dependencies.

[GitHub Repository](https://github.com/abbasfaamarzi/basetypes) · [Issue Tracker](https://github.com/abbasfaamarzi/basetypes/issues)

---

## Features

| Module | Public API | Description |
|---|---|---|
| Conversion | `Bytes`, `Hex` | Convert hexadecimal strings and bytes |
| Naming | `SnakePascalName` | Convert and detect identifier naming styles |
| Hashing | `Hash`, `ObjectHash` | Generate and verify deterministic SHA-256 hashes |
| Mapping | `DictObject`, `DictAttr` | Access dictionary values through attributes |
| Introspection | `Vars` | Inspect public class attributes |
| Navigation | `Indexing`, `Iter`, `IterChain` | Navigate sequences and integer-keyed mappings |
| Sets | `SetOperation` | Extended set manipulation |
| Chaining | `LedgerPagesChain` | Maintain linked pages with predecessor hashes |

## Installation

```bash
python -m pip install basetypes
```

## Quick Start

```python
from basetypes import (
    Hash,
    Iter,
    LedgerPagesChain,
    SetOperation,
    SnakePascalName,
)

# Sequence navigation
class Items(Iter, list):
    pass

items = Items(["first", "second", "third"])
assert items.next == "second"

# Set operations
class Tags(SetOperation, set):
    pass

tags = Tags({"python"})
tags.add_element("typing")

# Naming conversion
assert SnakePascalName.to_snake_case("APIEndpoint") == "api_endpoint"

# Deterministic hashing
digest = Hash.get_hash({"name": "basetypes", "version": 1})
assert len(digest) == 64

# Linked pages
pages = LedgerPagesChain()
pages.new_page({"message": "hello"})
assert pages.is_valid_chain
```

---

## Usage Guide

### 1. Bytes and Hex Conversion

Convert hexadecimal strings into bytes and bytes into hexadecimal strings.

```python
from basetypes import Bytes, Hex

raw_data = Bytes.hex_to_bytes("48656c6c6f")
assert raw_data == b"Hello"

hex_value = Hex.bytes_to_hex(raw_data)
assert hex_value == "48656c6c6f"
```

These helpers are useful when working with hexadecimal identifiers, binary payloads, and encoded data.

### 2. Naming Convention Conversion

`SnakePascalName` provides helpers for converting common identifier styles.

```python
from basetypes import SnakePascalName

name = "APIEndpoint"

assert SnakePascalName.to_snake_case(name) == "api_endpoint"
assert SnakePascalName.to_pascal_case("api_endpoint") == "APIEndpoint"
assert SnakePascalName.to_camel_case("api_endpoint") == "apiEndpoint"
assert SnakePascalName.to_kebab_case("api_endpoint") == "api-endpoint"

assert SnakePascalName.detect_case("api_endpoint") == "snake_case"
assert SnakePascalName.detect_case("api-endpoint") == "kebab-case"
```

By default, common acronyms such as API, HTTP, JSON, and URL can be preserved in PascalCase and camelCase conversions.

```python
assert SnakePascalName.to_pascal_case("http_response") == "HTTPResponse"
```

### 3. Deterministic Hashing

`Hash` generates SHA-256 digests for strings and JSON-compatible values.

```python
from basetypes import Hash

first = Hash.get_hash({"name": "Alice", "age": 30})
second = Hash.get_hash({"age": 30, "name": "Alice"})

# Dictionary key ordering does not affect canonical JSON hashing.
assert first == second

text_hash = Hash.get_hash("hello")
assert len(text_hash) == 64
```

You can also verify a value against an existing digest.

```python
hasher = Hash()

digest = hasher.hasher({"status": "active"})

assert hasher.is_valid(
    {"status": "active"},
    digest,
)

assert not hasher.is_valid(
    {"status": "inactive"},
    digest,
)
```

For custom objects that inherit from `ObjectHash`:

```python
from basetypes import ObjectHash

class Record(ObjectHash, dict):
    pass

record = Record(name="Alice", role="developer")

print(record.ihash)
assert record.ihash_eq_hash_of(dict(record))
```

**Note:** Structured values must be JSON-compatible. Deterministic hashing is useful for comparison and integrity checks, but a hash alone does not authenticate data or protect it against malicious modification.

### 4. Attribute-Access Dictionaries

`DictObject` and its alias `DictAttr` allow dictionary keys to be accessed as attributes.

```python
from basetypes import DictObject

user = DictObject({
    "name": "Alice",
    "role": "developer",
})

assert user.name == "Alice"
assert user["role"] == "developer"

user.active = True

assert user["active"] is True
```

The same functionality is available through `DictAttr`.

```python
from basetypes import DictAttr

settings = DictAttr({
    "theme": "dark",
    "language": "en",
})

assert settings.theme == "dark"
```

Missing attributes raise `AttributeError`, following normal Python attribute-access behavior.

### 5. Class Introspection

`Vars` provides access to public, non-callable class attributes.

```python
from basetypes import Vars

class AppConfig(Vars):
    application_name = "basetypes"
    debug = False
    max_connections = 100

    def initialize(self):
        pass

config = AppConfig()

assert config.api_name == "AppConfig"
assert config.api_vars["application_name"] == "basetypes"
assert config.api_vars["debug"] is False
assert "initialize" not in config.api_vars
```

This can be useful for lightweight configuration inspection and class metadata access.

### 6. Sequence Navigation

`Iter` is a mixin designed to extend list-like classes with navigation helpers.

```python
from basetypes import Iter

class Playlist(Iter, list):
    pass

playlist = Playlist([
    "Track One",
    "Track Two",
    "Track Three",
])

assert playlist.first_element == "Track One"
assert playlist.last_element == "Track Three"

playlist.set_index(1)
assert playlist.current_index_value == "Track Two"

playlist.set_index_by_value("Track Three")
assert playlist.current_index == 2

playlist.move_element(2, 0)
assert playlist == [
    "Track Three",
    "Track One",
    "Track Two",
]
```

Looping navigation:

```python
playlist = Playlist(["A", "B", "C"])

playlist.loop = True

assert playlist.next == "B"
assert playlist.next == "C"
assert playlist.next == "A"

assert playlist.previous == "C"
```

### 7. Integer-Keyed Mapping Navigation

`IterChain` provides navigation for integer-keyed mappings.

```python
from basetypes import IterChain

class PageCollection(IterChain, dict):
    pass

pages = PageCollection({
    2: "Introduction",
    5: "Installation",
    8: "Examples",
})

assert pages.length == 3
assert pages.first_element == "Introduction"
assert pages.last_element == "Examples"

assert pages.next == "Introduction"
assert pages.next == "Installation"
assert pages.next == "Examples"
assert pages.next is None
```

Enable looping to restart navigation at the boundary:

```python
pages.loop = True

assert pages.next == "Introduction"
```

Unlike ordinary sequence indexing, `IterChain` navigates the available integer keys, so sparse keys are supported.

### 8. Set Operations

`SetOperation` adds convenience methods to set-like classes.

```python
from basetypes import SetOperation

class Permissions(SetOperation, set):
    pass

permissions = Permissions({"read", "write"})

permissions.add_element("delete")

assert permissions.contains("read")

permissions.remove_element("delete")

assert permissions.union({"execute"}) == {
    "read",
    "write",
    "execute",
}

assert permissions.intersection({"read", "admin"}) == {
    "read",
}

assert permissions.difference({"write"}) == {
    "read",
}

assert permissions.symmetric_difference({"write", "admin"}) == {
    "read",
    "admin",
}
```

Additional helpers:

```python
permissions = Permissions({"read", "write"})

assert permissions.get_elements() is permissions

permissions.clear_set()

assert not permissions
```

### 9. Hash-Linked Page Chains

`LedgerPagesChain` combines page navigation and object hashing to maintain a sequence of linked pages.

Each page stores the hash of its predecessor.

```python
from basetypes import LedgerPagesChain

pages = LedgerPagesChain()

pages.new_page({"event": "created"})
pages.new_page({"event": "updated"})
pages.new_page({"event": "published"})

assert pages.is_valid_chain
assert len(pages) == 3
```

Access the current page:

```python
current = pages.current_page

if current is not None:
    print(current.event)
```

Update a page:

```python
pages.update_page(
    {"event": "updated"},
    page_index=2,
)

# Editing a page can invalidate subsequent links.
pages.generate_chain()

assert pages.is_valid_chain
```

Delete a page:

```python
pages.delete_page(page_index=3)
```

Validate the chain after modifications:

```python
assert pages.is_valid_chain
```

**Important:** `LedgerPagesChain` is an in-memory linked-page utility, not a complete blockchain or a tamper-proof audit system. Hash links can detect inconsistencies, but someone with write access can rewrite the pages and their hashes. For security-sensitive applications, use trusted checkpoints or digital signatures.

---

## Type Checking

`basetypes` supports Python 3.10 and newer and ships with a `py.typed` marker.

This allows static type checkers such as Mypy to inspect the library's public interfaces.

```bash
python -m mypy src/basetypes
```

## Development

Clone the repository:

```bash
git clone https://github.com/abbasfaamarzi/basetypes.git
cd basetypes
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows:

```cmd
.venv\Scripts\activate
```

Linux / macOS:

```bash
source .venv/bin/activate
```

Install development dependencies:

```bash
python -m pip install -e ".[dev]"
```

Run quality checks:

```bash
python -m ruff check .
python -m mypy src/basetypes
python -m pytest -v --cov=basetypes --cov-report=term-missing
```

Build and validate distributions:

```bash
python -m build
python -m twine check dist/*
```

## Project Structure

```text
basetypes/
├── src/
│   └── basetypes/
│       ├── __init__.py
│       ├── chain.py
│       ├── conversion.py
│       ├── hashing.py
│       ├── mapping.py
│       ├── navigation.py
│       ├── sets.py
│       └── py.typed
├── tests/
├── pyproject.toml
├── README.md
└── LICENSE
```

## Compatibility

- Python 3.10+
- No runtime dependencies
- Typed package (`py.typed`)
- Cross-platform

## License

This project is distributed under the MIT License. See [LICENSE](LICENSE) for details.

## Contributing

Issues, bug reports, and pull requests are welcome.

Please include tests for behavior changes and run the quality checks before submitting a pull request.

[Open an issue](https://github.com/abbasfaamarzi/basetypes/issues) · [View the repository](https://github.com/abbasfaamarzi/basetypes)
