import pytest
import shutil
from pathlib import Path
from backend.agent.memory import Memory, UserPreferences

@pytest.fixture(autouse=True)
def cleanup():
    data_dir = Path(__file__).parent.parent.parent / "data/memory"
    shutil.rmtree(data_dir, ignore_errors=True)
    yield
    shutil.rmtree(data_dir, ignore_errors=True)

def test_save_and_load_preferences():
    memory = Memory()
    prefs = UserPreferences(
        writing_style="技术详细",
        preferred_length="2000-3000字",
        topics_of_interest=["AI", "LLM"]
    )

    memory.save_preferences(prefs)
    loaded = memory.load_preferences()

    assert loaded.writing_style == "技术详细"
    assert loaded.topics_of_interest == ["AI", "LLM"]

def test_load_preferences_defaults():
    memory = Memory()
    loaded = memory.load_preferences()

    assert loaded.writing_style == ""
    assert loaded.preferred_length == ""
    assert loaded.topics_of_interest == []
    assert loaded.feedback_history == []

def test_add_to_history():
    memory = Memory()
    memory.add_to_history("user", "帮我分析AI")
    memory.add_to_history("assistant", "好的")

    history = memory.get_history()
    assert len(history) == 2
    assert history[0]["role"] == "user"
    assert history[0]["content"] == "帮我分析AI"