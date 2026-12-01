import io
import pickle

import pytest

import hypothesis.strategies as st
from hypothesis import given

import marisa_trie

from .utils import text, records


@given(st.sets(st.tuples(text, records)))
def test_dumps_loads(data):
    trie = marisa_trie.RecordTrie("<H?", data)

    buf = io.BytesIO()
    pickle.dump(trie, buf)
    buf.seek(0)

    assert trie == pickle.load(buf)


@pytest.mark.parametrize(
    "data",
    [
        [],
        [("foo", (1, 2))],
        [("foo", (1, 2)), ("foo", (3, 4)), ("bar", (0, 65535))],
    ],
)
def test_save_load(tmp_path, data):
    fmt = "<HH"
    trie = marisa_trie.RecordTrie(fmt, data)
    path = str(tmp_path / "records.marisa")
    trie.save(path)

    restored = marisa_trie.RecordTrie(fmt)
    assert restored.load(path) is restored
    assert sorted(restored.items()) == sorted(data)
    for key in {key for key, _ in data}:
        assert sorted(restored[key]) == sorted(value for k, value in data if k == key)
