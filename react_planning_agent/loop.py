"""The bounded observe → decide → act → reflect runtime."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any
from uuid import uuid4

from structured_output_agent.errors import ToolInvocationError
from structured_output_agent.model import ModelAdapter
from structured_output_agent.schemas import ToolCall
from structured_output_agent.tools import ToolRegistry

from .cycle_detection import CycleDetector
from .planner import DecisionPlanner, PlannerConfig, PlannerFailure
from .schemas import (
    ActionResult,
    AgentTask,
    LoopState,
    Observation,
    PlanningRunSummary,
    TerminationReason,
)
from .termination import terminal
from .traces import TraceRecorder


@dataclass(frozen=True)
class RunLimits:
    """Hard limits for one run."""

    max_iterations: int = 4
    max_tool_calls: int = 4
    max_recovery_attempts: int = 2

    def __post_init__(self) -> None:
        if self.max_iterations < 1:
            raise ValueError("max_iterations must be at least 1")
        if self.max_tool_calls < 1:
            raise ValueError("max_tool_calls must be at least 1")
        if self.max_recovery_attempts < 1:
            raise ValueError("max_recovery_attempts must be at least 1")


class ReActAgent:
    """Small ReAct loop with explicit authority and typed terminal semantics."""

    def __init__(
        self,
        model: ModelAdapter,
        *,
        tools: ToolRegistry | None = None,
        limits: RunLimits | None = None,
        planner: DecisionPlanner | None = None,
    ) -> None:
        self.tools = tools or ToolRegistry()
        self.limits = limits or RunLimits()
        self.planner = planner or DecisionPlanner(
            model,
            PlannerConfig(max_recovery_attempts=self.limits.max_recovery_attempts),
        )

    def _summary(
        self,
        trace: TraceRecorder,
        state: LoopState,
        reason: TerminationReason,
        message: str,
        *,
        answer: str | None = None,
    ) -> PlanningRunSummary:
        outcome = terminal(reason, message, answer=answer)
        return PlanningRunSummary(
            trace_id=trace.trace_id,
            success=reason in (TerminationReason.SUCCESS, TerminationReason.EXPLICIT_TERMINATION)
            and answer is not None,
            iterations=state.iteration,
            tool_calls=state.tool_calls,
            termination=outcome,
            events=tuple(trace.events),
        )

    def run(self, task: AgentTask | str) -> PlanningRunSummary:
        task = task if isinstance(task, AgentTask) else AgentTask(prompt=task)
        trace = TraceRecorder(str(uuid4()))
        state = LoopState()
        detector = CycleDetector()
        state.observations = (
            Observation(
                kind="task",
                source="application",
                summary="Task accepted for bounded planning.",
                data={"task_id": task.task_id, "metadata": task.metadata},
            ),
        )
        trace.record("observe", iteration=0, summary="Task observation accepted.")

        for iteration in range(1, self.limits.max_iterations + 1):
            state.iteration = iteration
            try:
                decision = self.planner.decide(task, state)
            except PlannerFailure as failure:
                reason = (
                    TerminationReason.MODEL_FAILURE
                    if failure.kind == "model_failure"
                    else TerminationReason.VALIDATION_FAILURE
                )
                trace.record(
                    "decide",
                    iteration=iteration,
                    summary="Decision request failed at the structured boundary.",
                    reason_code=reason,
                )
                return self._summary(trace, state, reason, "The decision stage could not continue.")

            state.decisions = (*state.decisions, decision)
            if decision.kind == "terminate":
                assert decision.termination is not None
                answer = decision.termination.answer
                reason = (
                    TerminationReason.SUCCESS
                    if decision.termination.reason_code == TerminationReason.SUCCESS
                    else TerminationReason.EXPLICIT_TERMINATION
                )
                trace.record(
                    "decide",
                    iteration=iteration,
                    summary="Explicit termination decision accepted.",
                    reason_code=reason,
                )
                return self._summary(
                    trace,
                    state,
                    reason,
                    decision.termination.message,
                    answer=answer,
                )

            assert decision.action is not None
            action = decision.action
            trace.record(
                "decide",
                iteration=iteration,
                summary="Action decision accepted.",
                tool_name=action.tool_name,
                argument_keys=tuple(sorted(action.arguments)),
            )
            if detector.repeated_action(action):
                trace.record(
                    "act",
                    iteration=iteration,
                    summary="Repeated structured action detected before execution.",
                    tool_name=action.tool_name,
                    argument_keys=tuple(sorted(action.arguments)),
                    reason_code=TerminationReason.REPEATED_ACTION,
                )
                return self._summary(
                    trace,
                    state,
                    TerminationReason.REPEATED_ACTION,
                    "The same action was requested more than once.",
                )
            if state.tool_calls >= self.limits.max_tool_calls:
                trace.record(
                    "act",
                    iteration=iteration,
                    summary="Tool budget exhausted before execution.",
                    tool_name=action.tool_name,
                    reason_code=TerminationReason.TOOL_BUDGET_EXHAUSTED,
                )
                return self._summary(
                    trace,
                    state,
                    TerminationReason.TOOL_BUDGET_EXHAUSTED,
                    "The tool-call budget was exhausted.",
                )

            try:
                result = self.tools.invoke(
                    ToolCall(name=action.tool_name, arguments=action.arguments),
                    attempt=iteration,
                )
            except ToolInvocationError:
                trace.record(
                    "act",
                    iteration=iteration,
                    summary="Registered tool execution failed safely.",
                    tool_name=action.tool_name,
                    argument_keys=tuple(sorted(action.arguments)),
                    reason_code=TerminationReason.TOOL_FAILURE,
                )
                return self._summary(
                    trace,
                    state,
                    TerminationReason.TOOL_FAILURE,
                    "The registered tool could not complete safely.",
                )

            state.tool_calls += 1
            value: Any = result.value
            if hasattr(value, "model_dump"):
                value = value.model_dump(mode="json")
            action_result = ActionResult(tool_name=action.tool_name, success=True, value=value)
            state.action_results = (*state.action_results, action_result)
            trace.record(
                "act",
                iteration=iteration,
                summary="Registered tool executed and result validated.",
                tool_name=action.tool_name,
                argument_keys=tuple(sorted(action.arguments)),
            )
            observation = Observation(
                kind="tool_result",
                source=action.tool_name,
                summary="Registered tool result is available to reflection.",
                data=value,
            )
            state.observations = (*state.observations, observation)
            trace.record(
                "observe",
                iteration=iteration,
                summary="Tool result converted into an observation.",
                tool_name=action.tool_name,
            )

            try:
                reflection = self.planner.reflect(
                    task, state, action_result.model_dump(mode="json")
                )
            except PlannerFailure as failure:
                reason = (
                    TerminationReason.MODEL_FAILURE
                    if failure.kind == "model_failure"
                    else TerminationReason.VALIDATION_FAILURE
                )
                trace.record(
                    "reflect",
                    iteration=iteration,
                    summary="Reflection request failed at the structured boundary.",
                    reason_code=reason,
                )
                return self._summary(
                    trace, state, reason, "The reflection stage could not continue."
                )

            state.reflections = (*state.reflections, reflection)
            trace.record(
                "reflect",
                iteration=iteration,
                summary="Reflection accepted; next control signal is bounded.",
                reason_code=(
                    TerminationReason.EXPLICIT_TERMINATION
                    if reflection.outcome == "terminate"
                    else None
                ),
            )
            if detector.repeated_state(reflection.state_key):
                trace.record(
                    "terminate",
                    iteration=iteration,
                    summary="Repeated state key detected.",
                    reason_code=TerminationReason.CYCLE_DETECTED,
                )
                return self._summary(
                    trace,
                    state,
                    TerminationReason.CYCLE_DETECTED,
                    "The same structured state key was observed again.",
                )
            if reflection.outcome == "terminate":
                reason = (
                    TerminationReason.SUCCESS
                    if reflection.success
                    else TerminationReason.EXPLICIT_TERMINATION
                )
                answer = reflection.answer
                trace.record(
                    "terminate",
                    iteration=iteration,
                    summary="Reflection selected terminal outcome.",
                    reason_code=reason,
                )
                return self._summary(trace, state, reason, reflection.summary, answer=answer)

        trace.record(
            "terminate",
            iteration=state.iteration,
            summary="Iteration budget exhausted.",
            reason_code=TerminationReason.ITERATION_LIMIT,
        )
        return self._summary(
            trace,
            state,
            TerminationReason.ITERATION_LIMIT,
            "The iteration budget was exhausted.",
        )
