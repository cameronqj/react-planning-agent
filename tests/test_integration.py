import json

from .conftest import action, agent, content, reflection


def test_trace_shows_transitions_without_raw_prompt_or_secrets() -> None:
    result = agent(
        [action(), reflection("done", outcome="terminate", success=True, answer="5")]
    ).run("do this with secret-token")
    payload = json.dumps([event.model_dump(mode="json") for event in result.events])

    assert "observe" in payload
    assert "decide" in payload
    assert "act" in payload
    assert "reflect" in payload
    assert "secret-token" not in payload
    assert '"arguments"' not in payload
    assert '"reasoning"' not in payload


def test_validation_failure_is_typed_after_recovery_budget() -> None:
    result = agent([content("still not json"), content("also not json")]).run("invalid response")

    assert result.termination.reason_code.value == "validation_failure"
