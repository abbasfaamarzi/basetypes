# Changelog

All notable changes to `basetypes` are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.2] - 2025-12-30

### Added

- **`py.typed` marker** (PEP 561). The package now ships type information to
  downstream consumers, so `mypy` and other type checkers no longer skip
  `basetypes` with `import-untyped` / `Class cannot subclass ... (has type "Any")`.
- **`Iter.loop` attribute** (`bool`, default `False`). When `True`, `next` and
  `previous` wrap around at the sequence boundaries instead of raising
  `StopIteration`.
- **`Indexing.set_current_index`** — alias for `set_index`, matching the
  `current_index` property name.
- **`Iter.set_current_index`** — same alias in the `Iter` mixin.
- **`Iter.set_index_by_value`** — move the cursor to the first occurrence of a
  given value (via `list.index`).
- **`Iter.last_value_index`** property — index of the last element, or `0` for
  an empty sequence.

### Changed

- **`Iter.next` and `Iter.previous` are now properties** (were methods in
  `0.1.1`). They also update `current_index` when called, and raise
  `StopIteration` on an empty sequence.
- **`Iter.move_element(element_index, insert_index)`** now takes **two**
  positional arguments and mutates the list in place (`pop` + `insert`),
  returning `None`. Previously it took a single `steps` argument and returned
  the element at the target offset.
- **`Iter.both_end_of_the_list` and `Iter.both_end_of_the_lis` are methods
  returning `bool`** (were properties returning a tuple). `True` only when the
  sequence has a single element and the cursor sits on it (index `0`).
- **`Indexing.set_index`** now also accepts negative indices (Python-style
  indexing), while still raising `IndexError` for out-of-range values.

### Deprecated

- `Iter.both_end_of_the_lis` (misspelled alias) — kept for backward
  compatibility, emits `DeprecationWarning`. Use `both_end_of_the_list`.
- `IterChain.both_end_of_the_lis` — same treatment.

### Fixed

- `MANIFEST.in` referenced the old `typesbase` path (`src\typesbase\*.py` and
  `src\typesbase\py.typed`), causing `python -m build` to emit warnings about
  missing files. Paths now point to `src\basetypes\...`.
- Repeated `from __future__ import annotations` left in the middle of
  `navigation.py` from an earlier merge — could trigger `SyntaxError` on some
  Python versions. There is now a single import at the top of the file.

### Removed

- Nothing in this release.

### Compatibility

- **Backward compatible** for callers that only used `Indexing` and the
  documented `Iter` API in `0.1.0`/`0.1.1`.
- **Breaking** for callers who used `Iter.next` / `Iter.previous` as methods
  (`items.next()`) — they are now properties (`items.next`).
- **Breaking** for callers who used `Iter.both_end_of_the_list` as a property
  returning a tuple — it is now a method returning `bool`.

---

## [0.1.1] - 2025-12-29

### Added

- `py.typed` marker.
- `set_current_index` alias on `Indexing` and `Iter`.
- `set_index_by_value` on `Iter`.
- `Iter.loop` flag and `StopIteration` semantics for `next` / `previous`.

### Changed

- `Iter.both_end_of_the_list` / `both_end_of_the_lis` changed from property
  returning a tuple to method returning `bool`.
- `Iter.next` / `previous` now mutate `current_index`.

### Fixed

- `Indexing.set_index` accepts negative indices.
- Removed duplicate `from __future__ import annotations` from
  `navigation.py`.

> **Note:** `0.1.1` was tagged but its tests still failed on
> `Iter.move_element` (wrong signature). Use `0.1.2` instead.

---

## [0.1.0] - 2025-12-29

### Added

- Initial release.
- `Hash`, `ObjectHash`
- `Indexing`, `Iter`, `IterChain`
- `DictAttr`, `DictObject`, `Vars`
- `SetOperation`
- `Bytes`, `Hex`, `SnakePascalName`
- `LedgerPagesChain`