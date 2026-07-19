from .conftest import action, agent, reflection, terminate


def test_successful_one_tool_task_traverses_react_states() -> None:
    result = agent([action(), reflection(outcome="terminate", success=True, answer="5")]).run(
        "calculate"
    )

    assert result.success
    assert result.termination.answer == "5"
    assert [event.phase for event in result.events] == [
        "observe",
        "decide",
        "act",
        "observe",
        "reflect",
        "terminate",
    ]


def test_multi_step_task_uses_observations_and_reflection_revision() -> None:
    result = agent(
        [
            action(a=2, b=3),
            reflection("partial", outcome="revise"),
            action(a=4, b=5),
            reflection("complete", outcome="terminate", success=True, answer="9"),
        ]
    ).run("calculate in two passes")

    assert result.success
    assert result.tool_calls == 2
    assert result.iterations == 2


def test_explicit_successful_termination_is_typed() -> None:
    result = agent([terminate("already done")]).run("stop")

    assert result.success
    assert result.termination.reason_code.value == "success"
    assert result.termination.answer == "already done"
