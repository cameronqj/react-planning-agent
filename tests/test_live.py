import pytest

from react_planning_agent.live import LiveModelConfig, _JSONModeCompletions


def test_live_config_requires_a_base_url() -> None:
    with pytest.raises(ValueError):
        LiveModelConfig(base_url="")


def test_json_mode_adapter_adds_conservative_defaults() -> None:
    class FakeCompletions:
        def __init__(self):
            self.kwargs = None

        def create(self, **kwargs):
            self.kwargs = kwargs
            return "response"

    completions = FakeCompletions()

    assert _JSONModeCompletions(completions).create(model="test") == "response"
    assert completions.kwargs["temperature"] == 0
    assert completions.kwargs["response_format"] == {"type": "json_object"}
