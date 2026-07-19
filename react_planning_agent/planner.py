"""Structured decision and reflection boundary."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from structured_output_agent import AgentTask as StructuredTask
from structured_output_agent import AuditRecorder, RetryPolicy, StructuredOutputAgent
from structured_output_agent.model import ModelAdapter

from .schemas import AgentTask, Decision, LoopState, Reflection


class PlannerFailure(Exception):
    """Safe classification of a failed decision or reflection request."""

    def __init__(self, phase: str, kind: str, attempts: int) -> None:
        super().__init__(f"{phase} planning failed: {kind}")
        self.phase = phase
        self.kind = kind
        self.attempts = attempts


@dataclass(frozen=True)
class PlannerConfig:
    max_recovery_attempts: int = 2

    def __post_init__(self) -> None:
        if self.max_recovery_attempts < 1:
            raise ValueError("max_recovery_attempts must be at least 1")


def _context(state: LoopState) -> list[dict[str, Any]]:
    return [
        {"kind": observation.kind, "source": observation.source, "data": observation.data}
        for observation in state.observations
    ]


class DecisionPlanner:
    """Ask one injected adapter for validated decisions and reflections."""

    def __init__(self, model: ModelAdapter, config: PlannerConfig | None = None) -> None:
        self.model = model
        self.config = config or PlannerConfig()

    def _run(self, phase: str, prompt: str, schema: type[Any]) -> Any:
        audit = AuditRecorder()
        result = StructuredOutputAgent(
            self.model,
            retry_policy=RetryPolicy(max_attempts=self.config.max_recovery_attempts),
            audit=audit,
        ).run(StructuredTask(prompt=prompt), schema)
        if result.success:
            return result.result
        source_reason = result.failures[-1].reason_code.value if result.failures else "unknown"
        kind = "model_failure" if source_reason == "model_provider_error" else "validation_failure"
        raise PlannerFailure(phase, kind, result.attempts)

    def decide(self, task: AgentTask, state: LoopState) -> Decision:
        prompt = json.dumps(
            {
                "phase": "decide",
                "task": task.prompt,
                "observations": _context(state),
                "previous_reflection": state.reflections[-1].model_dump(mode="json")
                if state.reflections
                else None,
                "instruction": (
                    "Return one JSON decision. Use kind=act with one registered tool action, "
                    "or kind=terminate with an explicit termination. Do not include reasoning."
                ),
            },
            sort_keys=True,
        )
        return self._run("decision", prompt, Decision)

    def reflect(
        self,
        task: AgentTask,
        state: LoopState,
        action_result: dict[str, Any],
    ) -> Reflection:
        prompt = json.dumps(
            {
                "phase": "reflect",
                "task": task.prompt,
                "observations": _context(state),
                "latest_action_result": action_result,
                "instruction": (
                    "Return one JSON reflection with outcome=continue, revise, or terminate. "
                    "Use a concise summary and a stable state_key. Do not include reasoning."
                ),
            },
            sort_keys=True,
        )
        return self._run("reflection", prompt, Reflection)
