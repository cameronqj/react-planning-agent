from react_planning_agent.loop import ReActAgent, RunLimits
from react_planning_agent.schemas import TerminationReason

from .conftest import FailingModel, action, agent, content, reflection, registry


def test_malformed_decision_is_recovered_by_structured_output_runtime() -> None:
    runtime = agent(
        [
            content("not-json"),
            action(),
            reflection("done", outcome="terminate", success=True, answer="5"),
        ]
    )

    result = runtime.run("recover")

    assert result.success


def test_invalid_action_is_rejected_before_tool_execution() -> None:
    executed = []

    def handler(**kwargs):
        executed.append(kwargs)
        return {"total": 3}

    bad = content(
        {
            "kind": "act",
            "summary": "bad args",
            "action": {"tool_name": "add", "arguments": {"a": "bad", "b": 2}},
        }
    )
    result = agent([bad], tools=registry(handler)).run("invalid")

    assert result.termination.reason_code == TerminationReason.TOOL_FAILURE
    assert executed == []


def test_unknown_tool_is_rejected() -> None:
    result = agent([action(tool_name="missing")]).run("unknown")

    assert result.termination.reason_code == TerminationReason.TOOL_FAILURE


def test_model_failure_is_typed() -> None:
    result = ReActAgent(FailingModel(), limits=RunLimits(max_recovery_attempts=2)).run("model")

    assert result.termination.reason_code == TerminationReason.MODEL_FAILURE
    assert result.success is False


def test_tool_failure_degrades_to_typed_terminal_outcome() -> None:
    def failing_tool(**kwargs):
        raise RuntimeError("tool secret")

    result = agent([action(), reflection("unused")], tools=registry(failing_tool)).run("tool")

    assert result.termination.reason_code == TerminationReason.TOOL_FAILURE
