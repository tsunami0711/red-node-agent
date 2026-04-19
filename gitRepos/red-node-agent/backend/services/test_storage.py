import pytest
import os
import tempfile
from backend.services.storage import JSONStorage

def test_save_and_load():
    # Use a temp directory for testing
    with tempfile.TemporaryDirectory() as tmpdir:
        storage = JSONStorage(os.path.join(tmpdir, "test_data.json"))

        data = {"name": "test", "value": 123}
        storage.save(data)

        loaded = storage.load()
        assert loaded == data

def test_load_nonexistent_returns_default():
    with tempfile.TemporaryDirectory() as tmpdir:
        storage = JSONStorage(os.path.join(tmpdir, "nonexistent.json"))
        default = {"default": True}
        loaded = storage.load(default=default)
        assert loaded == default

def test_load_nonexistent_returns_empty_dict():
    with tempfile.TemporaryDirectory() as tmpdir:
        storage = JSONStorage(os.path.join(tmpdir, "nonexistent.json"))
        loaded = storage.load()
        assert loaded == {}