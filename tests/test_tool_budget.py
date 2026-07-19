from react_planning_agent.loop import RunLimits
from react_planning_agent.schemas import TerminationReason

from .conftest import action, agent, reflection


def test_tool_budget_is_checked_before_execution() -> None:
    result = agent(
        [action(a=1, b=2), reflection("s1"), action(a=3, b=4)],
        limits=RunLimits(max_iterations=3, max_tool_calls=1, max_recovery_attempts=1),
    ).run("budget")

    assert result.termination.reason_code == TerminationReason.TOOL_BUDGET_EXHAUSTED
    assert result.tool_calls == 1
