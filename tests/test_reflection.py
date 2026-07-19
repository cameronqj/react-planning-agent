from .conftest import action, agent, reflection


def test_reflection_can_request_a_corrected_plan() -> None:
    result = agent(
        [
            action(a=1, b=1),
            reflection("needs-revision", outcome="revise"),
            action(a=2, b=2),
            reflection("done", outcome="terminate", success=True, answer="4"),
        ]
    ).run("revise")

    assert result.success
    assert result.iterations == 2
