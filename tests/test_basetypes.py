import pytest

import basetypes as tb
from basetypes import (
    Bytes,
    DictObject,
    Hash,
    Hex,
    Iter,
    IterChain,
    LedgerPagesChain,
    SetOperation,
    SnakePascalName,
)


def test_conversion():
    assert Bytes.hex_to_bytes("6869") == b"hi"
    assert Hex.bytes_to_hex(b"hi") == "6869"
    with pytest.raises(ValueError):
        Bytes.hex_to_bytes("zz")
    assert SnakePascalName.to_snake_case("APIEndpoint") == "api_endpoint"
    assert SnakePascalName.to_camel_case("hello_world") == "helloWorld"
    assert SnakePascalName.to_kebab_case("HelloWorld") == "hello-world"


def test_hash():
    assert Hash.get_hash({"a": 1, "b": 2}) == Hash.get_hash({"b": 2, "a": 1})
    assert Hash().is_valid("hi", Hash.get_hash("hi"))


def test_chain():
    chain = LedgerPagesChain()
    assert chain.is_valid_chain
    chain.new_page({"value": 1})
    chain.new_page({"value": 2})
    assert chain.is_valid_chain
    chain[1]["value"] = 3
    assert not chain.is_valid_chain
    chain.generate_chain()
    assert chain.is_valid_chain
    chain.delete_page(1)
    chain.generate_chain()
    chain.new_page({"value": 4})
    assert chain.is_valid_chain


def test_mapping():
    obj = DictObject(a=1)
    obj.b = 2
    assert obj["b"] == 2
    with pytest.raises(AttributeError):
        _ = obj.missing


def test_navigation():
    class Items(Iter, list):
        pass
    items = Items(["a", "b"])
    assert items.next == "b"
    with pytest.raises(StopIteration):
        _ = items.next
    assert items.previous == "a"


def test_sets():
    class Items(SetOperation, set):
        pass
    items = Items([1, 2])
    items.add_element(3)
    assert items.intersection({2, 4}) == {2}

def test_objecthash_ihash_eq_hash_of_data():
    class HashableDict(tb.ObjectHash, dict):
        pass

    hd = HashableDict({"x": 1, "y": "two"})

    # هش خود شیء
    assert hd.ihash == tb.ObjectHash.get_hash({"x": 1, "y": "two"})

    # مقایسه با هشِ داده‌ی معادل → True
    assert hd.ihash_eq_hash_of({"x": 1, "y": "two"}) is True

    # مقایسه با داده‌ی متفاوت → False
    assert hd.ihash_eq_hash_of({"x": 2, "y": "two"}) is False

    # مقایسه با هشِ خود (رشته hex) → False چون دوباره هش می‌شود
    assert hd.ihash_eq_hash_of(hd.ihash) is False


def test_navigation_helpers_and_looping():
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


def test_vars_introspection():
    from basetypes import Vars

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


def test_chain_current_page_and_empty_navigation():
    chain = LedgerPagesChain()
    assert chain.current_page is None
    assert chain.next is None
    chain.new_page({"value": "one"})
    assert chain.current_page is not None
    assert chain.current_page.value == "one"
    assert chain.current_page["previous_hash"] == "0"
    chain.generate_previous_hash()
    assert chain.is_valid_chain
