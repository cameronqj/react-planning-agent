import pytest
from pydantic import ValidationError

from react_planning_agent.schemas import Action, AgentTask, Decision, Reflection


def test_public_state_contracts_are_explicit() -> None:
    task = AgentTask(prompt="do the thing")
    action = Action(tool_name="lookup", arguments={"key": "value"})
    decision = Decision(kind="act", summary="lookup", action=action)
    reflection = Reflection(outcome="continue", summary="continue", state_key="s1")

    assert task.prompt == "do the thing"
    assert decision.action.tool_name == "lookup"
    assert reflection.state_key == "s1"


def test_invalid_decision_shape_is_rejected() -> None:
    with pytest.raises(ValidationError):
        Decision(kind="act", summary="missing action")


def test_empty_task_is_rejected() -> None:
    with pytest.raises(ValidationError):
        AgentTask(prompt="")
