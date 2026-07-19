from react_planning_agent.cycle_detection import CycleDetector, action_key
from react_planning_agent.schemas import Action, TerminationReason

from .conftest import action, agent, reflection


def test_repeated_action_is_detected_before_second_execution() -> None:
    result = agent([action(a=1, b=2), reflection("s1"), action(a=1, b=2)]).run("repeat")

    assert result.termination.reason_code == TerminationReason.REPEATED_ACTION
    assert result.tool_calls == 1


def test_repeated_state_is_detected_after_reflection() -> None:
    result = agent(
        [
            action(a=1, b=2),
            reflection("same"),
            action(a=2, b=3),
            reflection("same"),
        ]
    ).run("cycle")

    assert result.termination.reason_code == TerminationReason.CYCLE_DETECTED


def test_cycle_keys_are_stable_for_sorted_arguments() -> None:
    left = Action(tool_name="add", arguments={"a": 1, "b": 2})
    right = Action(tool_name="add", arguments={"b": 2, "a": 1})
    detector = CycleDetector()

    assert action_key(left) == action_key(right)
    assert not detector.repeated_action(left)
    assert detector.repeated_action(right)
