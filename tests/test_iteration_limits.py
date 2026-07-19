from react_planning_agent.loop import RunLimits
from react_planning_agent.schemas import TerminationReason

from .conftest import action, agent, reflection


def test_iteration_limit_is_enforced_after_bounded_reflections() -> None:
    result = agent(
        [
            action(a=1, b=2),
            reflection("s1"),
            action(a=2, b=3),
            reflection("s2"),
        ],
        limits=RunLimits(max_iterations=2, max_tool_calls=4, max_recovery_attempts=1),
    ).run("keep going")

    assert not result.success
    assert result.termination.reason_code == TerminationReason.ITERATION_LIMIT
    assert result.iterations == 2
