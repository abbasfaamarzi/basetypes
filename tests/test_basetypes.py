"""Complete tests for the basetypes library."""

import pytest

import basetypes as tb
from basetypes import (
    Bytes,
    DictAttr,
    DictObject,
    Hash,
    Hex,
    Iter,
    IterChain,
    LedgerPagesChain,
    ObjectHash,
    SetOperation,
    SnakePascalName,
    Vars,
)

# ============================================================
# Conversion
# ============================================================

def test_bytes_hex_roundtrip():
    assert Bytes.hex_to_bytes("6869") == b"hi"
    assert Hex.bytes_to_hex(b"hi") == "6869"
    assert Hex.bytes_to_hex(Bytes.hex_to_bytes("48656c6c6f")) == "48656c6c6f"


def test_bytes_hex_invalid_input():
    with pytest.raises(ValueError):
        Bytes.hex_to_bytes("zz")


def test_snake_pascal_name_conversions():
    assert SnakePascalName.to_snake_case("APIEndpoint") == "api_endpoint"
    assert SnakePascalName.to_camel_case("hello_world") == "helloWorld"
    assert SnakePascalName.to_kebab_case("HelloWorld") == "hello-world"
    assert SnakePascalName.to_pascal_case("api_endpoint") == "APIEndpoint"


def test_snake_pascal_name_detect_case():
    assert SnakePascalName.detect_case("api_endpoint") == "snake_case"
    assert SnakePascalName.detect_case("api-endpoint") == "kebab-case"


# ============================================================
# Hashing
# ============================================================

def test_hash_deterministic_key_order_independent():
    assert Hash.get_hash({"a": 1, "b": 2}) == Hash.get_hash({"b": 2, "a": 1})


def test_hash_is_valid():
    digest = Hash.get_hash("hi")
    assert Hash().is_valid("hi", digest)
    assert not Hash().is_valid("bye", digest)


def test_hash_deterministic_edge_cases():
    """Hash must be independent of key order, but list order matters."""
    assert Hash.get_hash({}) == Hash.get_hash({})
    assert Hash.get_hash({"a": {"b": 1, "c": 2}}) == Hash.get_hash(
        {"a": {"c": 2, "b": 1}}
    )
    assert Hash.get_hash([1, 2, 3]) != Hash.get_hash([3, 2, 1])
    assert len(Hash.get_hash("hello")) == 64


def test_objecthash_ihash_equals_hash_of_data():
    class HashableDict(ObjectHash, dict):
        pass

    hd = HashableDict({"x": 1, "y": "two"})

    assert hd.ihash == ObjectHash.get_hash({"x": 1, "y": "two"})
    assert hd.ihash_eq_hash_of({"x": 1, "y": "two"}) is True
    assert hd.ihash_eq_hash_of({"x": 2, "y": "two"}) is False
    # The hex string gets hashed again, so it must be False
    assert hd.ihash_eq_hash_of(hd.ihash) is False


def test_objecthash_ihash_changes_after_mutation():
    class Rec(ObjectHash, dict):
        pass

    rec = Rec(x=1)
    h1 = rec.ihash
    rec["x"] = 2
    h2 = rec.ihash
    assert h1 != h2


# ============================================================
# Mapping
# ============================================================

def test_dictobject_attribute_access():
    obj = DictObject(a=1)
    obj.b = 2
    assert obj.a == 1
    assert obj["b"] == 2
    with pytest.raises(AttributeError):
        _ = obj.missing


def test_dictattr_is_alias_for_dictobject():
    settings = DictAttr({"theme": "dark"})
    assert isinstance(settings, DictObject)
    assert settings.theme == "dark"


def test_dictobject_delete_key_raises_attributeerror():
    """After deleting a key from the underlying dict, attribute access raises.

    DictObject inherits directly from ``dict`` (there is no ``_data``
    attribute), so deletion must go through the mapping interface.
    """
    obj = DictAttr({"a": 1})
    assert obj.a == 1
    del obj["a"]
    with pytest.raises(AttributeError):
        _ = obj.a


# ============================================================
# Navigation: Iter (list-like)
# ============================================================

def test_iter_basic_navigation():
    class Items(Iter, list):
        pass

    items = Items(["a", "b"])
    assert items.first_element == "a"
    assert items.last_element == "b"
    assert items.next == "b"
    with pytest.raises(StopIteration):
        _ = items.next
    assert items.previous == "a"


def test_iter_helpers_and_looping():
    class Items(Iter, list):
        pass

    items = Items(["a", "b", "c"])
    assert items.first_element == "a"
    assert items.last_element == "c"

    items.set_index(1)
    assert items.current_index_value == "b"

    items.set_index_by_value("c")
    assert items.current_index == 2

    items.loop = True
    assert items.next == "a"
    assert items.previous == "c"

    items.move_element(2, 0)
    assert items == ["c", "a", "b"]


def test_iter_empty():
    """On an empty Iter sequence, navigation raises StopIteration.

    This is consistent with the rest of the ``next``/``previous`` protocol:
    an empty sequence has nothing to navigate to, so it raises instead of
    returning ``None``.
    """
    class Items(Iter, list):
        pass

    items = Items()
    with pytest.raises(StopIteration):
        _ = items.next
    with pytest.raises(StopIteration):
        _ = items.previous


# ============================================================
# Navigation: IterChain (integer-keyed mapping)
# ============================================================

def test_iter_chain_sparse_keys_and_looping():
    class Chain(IterChain, dict):
        pass

    chain = Chain({2: "two", 5: "five"})
    assert chain.length == 2
    assert chain.first_element == "two"
    assert chain.last_element == "five"

    assert chain.next == "two"
    assert chain.next == "five"
    assert chain.next is None

    chain.loop = True
    assert chain.next == "two"
    assert chain.previous == "five"


def test_iter_chain_empty():
    """On an empty IterChain, navigation returns None (unlike Iter).

    IterChain is designed for mapping-style navigation where ``None``
    naturally signals "no value"; Iter (list-like) uses StopIteration.
    """
    class Chain(IterChain, dict):
        pass

    chain = Chain()
    assert chain.length == 0
    assert chain.next is None
    assert chain.previous is None


# ============================================================
# Sets
# ============================================================

def test_set_operation_basic():
    class Items(SetOperation, set):
        pass

    items = Items([1, 2])
    items.add_element(3)
    assert items.intersection({2, 4}) == {2}


def test_set_operation_complete_api():
    class Items(SetOperation, set):
        pass

    items = Items({1, 2})
    items.add_element(3)

    assert items.union({3, 4}) == {1, 2, 3, 4}
    assert items.intersection({2, 4}) == {2}
    assert items.difference({2}) == {1, 3}
    assert items.symmetric_difference({2, 4}) == {1, 3, 4}

    assert items.contains(1)
    items.remove_element(1)
    assert 1 not in items

    assert items.get_elements() is items
    items.clear_set()
    assert not items


# ============================================================
# Introspection: Vars
# ============================================================

def test_vars_introspection():
    class Example(Vars):
        constant = 42
        ignored_property = property(lambda self: 10)

        def method(self) -> None:
            return None

    instance = Example()
    assert instance.api_name == "Example"
    assert instance.api_type == "Example"
    assert instance.api_vars["constant"] == 42
    assert "method" not in instance.api_vars
    assert "ignored_property" not in instance.api_vars


# ============================================================
# LedgerPagesChain
# ============================================================

def test_chain_empty_state():
    chain = LedgerPagesChain()
    assert chain.is_valid_chain
    assert chain.current_page is None
    assert chain.next is None


def test_chain_new_page_and_navigation():
    chain = LedgerPagesChain()
    chain.new_page({"value": "one"})

    assert chain.current_page is not None
    assert chain.current_page.value == "one"
    assert chain.current_page["previous_hash"] == "0"
    assert chain.is_valid_chain

    chain.new_page({"value": "two"})
    assert len(chain) == 2
    assert chain.is_valid_chain


def test_chain_update_invalidates_and_regenerates():
    chain = LedgerPagesChain()
    chain.new_page({"value": 1})
    chain.new_page({"value": 2})
    assert chain.is_valid_chain

    chain[1]["value"] = 3
    assert not chain.is_valid_chain

    chain.generate_chain()
    assert chain.is_valid_chain


def test_chain_delete_and_regenerate():
    chain = LedgerPagesChain()
    chain.new_page({"value": 1})
    chain.new_page({"value": 2})
    chain.new_page({"value": 3})

    chain.delete_page(2)
    assert sorted(chain) == [1, 3]
    assert not chain.is_valid_chain

    chain.generate_chain()
    assert chain.is_valid_chain
    # Page 3 must be linked to page 1 (not the deleted page)
    assert chain[3]["previous_hash"] == chain.hasher(chain[1])

    chain.new_page({"value": 4})
    assert chain.is_valid_chain


def test_chain_new_page_after_delete_reuses_max_plus_one():
    """After deletion, new_page uses ``max(existing keys) + 1`` as the new index.

    Note: because ``new_page`` computes ``index = max(self, default=0) + 1``,
    a deleted index can be **reused** by the next ``new_page`` call. This is
    a known behavior of the current implementation — for a real ledger it
    could create ambiguity (the same index refers to a different page than
    before). It is documented here so the behavior is pinned by the test
    suite and any future change is intentional.
    """
    chain = LedgerPagesChain()
    chain.new_page({"v": 1})  # index=1
    chain.new_page({"v": 2})  # index=2
    chain.delete_page(2)      # delete index=2 → max key is now 1
    chain.new_page({"v": 3})  # index=max(1)+1=2 (reuses deleted index)

    assert 2 in chain
    assert chain[2]["previous_hash"] == chain.hasher(chain[1])
    assert chain.is_valid_chain


def test_chain_sparse_keys_after_delete():
    """Deleting a middle page must not break key sort order."""
    chain = LedgerPagesChain()
    chain.new_page({"v": 1})  # index=1
    chain.new_page({"v": 2})  # index=2
    chain.new_page({"v": 3})  # index=3
    chain.delete_page(2)
    chain.generate_chain()

    assert sorted(chain) == [1, 3]
    assert chain.is_valid_chain
    assert chain[1]["previous_hash"] == "0"
    assert chain[3]["previous_hash"] == chain.hasher(chain[1])


def test_chain_update_page_invalid_index():
    chain = LedgerPagesChain()
    chain.new_page({"value": 1})
    with pytest.raises(KeyError):
        chain.update_page({"value": 2}, page_index=99)


def test_chain_delete_page_invalid_index():
    chain = LedgerPagesChain()
    chain.new_page({"value": 1})
    with pytest.raises(KeyError):
        chain.delete_page(page_index=99)


def test_chain_generate_previous_hash_first_page():
    """The first page must have previous_hash = '0'."""
    chain = LedgerPagesChain()
    chain.new_page({"value": 1})
    chain.generate_previous_hash()
    assert chain[1]["previous_hash"] == "0"
    assert chain.is_valid_chain


def test_chain_generate_previous_hash_missing_current_index():
    """After deleting the current page, current_index is no longer in the dict.

    Expected behavior: ``KeyError``.
    """
    chain = LedgerPagesChain()
    chain.new_page({"value": 1})
    chain.new_page({"value": 2})
    chain.delete_page()  # delete current page (index=2)

    with pytest.raises(KeyError):
        chain.generate_previous_hash()


def test_chain_current_page_attribute_and_index_access():
    chain = LedgerPagesChain()
    chain.new_page({"title": "first", "content": "hello"})

    page = chain.current_page
    assert page is not None
    assert page.title == "first"
    assert page.content == "hello"
    assert page["title"] == "first"


def test_chain_multiple_regenerations_are_stable():
    """generate_chain must be idempotent."""
    chain = LedgerPagesChain()
    for i in range(5):
        chain.new_page({"v": i})

    chain.generate_chain()
    first_hashes = [chain[i]["previous_hash"] for i in sorted(chain)]

    chain.generate_chain()
    second_hashes = [chain[i]["previous_hash"] for i in sorted(chain)]

    assert first_hashes == second_hashes
    assert chain.is_valid_chain


# ============================================================
# Cross-module smoke test
# ============================================================

def test_module_public_api_exports():
    """Ensure all public symbols are exported in __init__."""
    for name in [
        "Bytes",
        "DictAttr",
        "DictObject",
        "Hash",
        "Hex",
        "Iter",
        "IterChain",
        "LedgerPagesChain",
        "ObjectHash",
        "SetOperation",
        "SnakePascalName",
        "Vars",
    ]:
        assert hasattr(tb, name), f"missing export: {name}"
