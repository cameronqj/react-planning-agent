"""Public contracts for the bounded ReAct state machine."""

from __future__ import annotations

from enum import Enum
from typing import Any, Literal, Optional
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field, model_validator


class AgentTask(BaseModel):
    """The user-owned task that starts a planning run."""

    model_config = ConfigDict(extra="forbid")

    task_id: str = Field(default_factory=lambda: str(uuid4()))
    prompt: str = Field(min_length=1)
    metadata: dict[str, str] = Field(default_factory=dict)


class Observation(BaseModel):
    """A typed fact available to the next decision or reflection."""

    model_config = ConfigDict(extra="forbid")

    kind: Literal["task", "tool_result", "note"]
    source: str = Field(min_length=1)
    summary: str = Field(min_length=1, max_length=240)
    data: Any = None


class Action(BaseModel):
    """An explicit request to invoke one registered tool."""

    model_config = ConfigDict(extra="forbid")

    tool_name: str = Field(min_length=1)
    arguments: dict[str, Any] = Field(default_factory=dict)


class Decision(BaseModel):
    """A model decision: request one action or terminate explicitly."""

    model_config = ConfigDict(extra="forbid")

    kind: Literal["act", "terminate"]
    summary: str = Field(min_length=1, max_length=240)
    action: Optional[Action] = None
    termination: Optional[Termination] = None

    @model_validator(mode="after")
    def validate_shape(self) -> Decision:
        if self.kind == "act" and self.action is None:
            raise ValueError("an act decision requires an action")
        if self.kind == "terminate" and self.termination is None:
            raise ValueError("a terminate decision requires a termination")
        if self.kind == "act" and self.termination is not None:
            raise ValueError("an act decision cannot contain a termination")
        if self.kind == "terminate" and self.action is not None:
            raise ValueError("a terminate decision cannot contain an action")
        return self


class ActionResult(BaseModel):
    """A registered tool result converted into an observation."""

    model_config = ConfigDict(extra="forbid")

    tool_name: str = Field(min_length=1)
    success: bool
    value: Any = None
    error_code: Optional[str] = None


class Reflection(BaseModel):
    """A concise post-action control signal, without hidden reasoning."""

    model_config = ConfigDict(extra="forbid")

    outcome: Literal["continue", "revise", "terminate"]
    summary: str = Field(min_length=1, max_length=240)
    state_key: str = Field(min_length=1, max_length=160)
    success: bool = False
    answer: Optional[str] = None

    @model_validator(mode="after")
    def validate_success(self) -> Reflection:
        if self.success and self.outcome != "terminate":
            raise ValueError("successful reflection must terminate")
        return self


class TerminationReason(str, Enum):
    SUCCESS = "success"
    EXPLICIT_TERMINATION = "explicit_termination"
    MODEL_FAILURE = "model_failure"
    VALIDATION_FAILURE = "validation_failure"
    TOOL_FAILURE = "tool_failure"
    CYCLE_DETECTED = "cycle_detected"
    REPEATED_ACTION = "repeated_action"
    ITERATION_LIMIT = "iteration_limit"
    TOOL_BUDGET_EXHAUSTED = "tool_budget_exhausted"


class Termination(BaseModel):
    """Stable terminal reason returned for every run."""

    model_config = ConfigDict(extra="forbid")

    reason_code: TerminationReason
    message: str = Field(min_length=1, max_length=240)
    answer: Optional[str] = None


class LoopState(BaseModel):
    """Inspectable mutable state accumulated by one run."""

    model_config = ConfigDict(extra="forbid")

    iteration: int = Field(default=0, ge=0)
    tool_calls: int = Field(default=0, ge=0)
    observations: tuple[Observation, ...] = ()
    decisions: tuple[Decision, ...] = ()
    action_results: tuple[ActionResult, ...] = ()
    reflections: tuple[Reflection, ...] = ()


class TraceEvent(BaseModel):
    """Sanitized event; it deliberately has no raw payload fields."""

    model_config = ConfigDict(extra="forbid")

    trace_id: str
    sequence: int = Field(ge=1)
    iteration: int = Field(ge=0)
    phase: Literal["observe", "decide", "act", "reflect", "terminate"]
    summary: str = Field(min_length=1, max_length=240)
    tool_name: Optional[str] = None
    argument_keys: tuple[str, ...] = ()
    reason_code: Optional[TerminationReason] = None


class PlanningRunSummary(BaseModel):
    """Typed result returned for success and every terminal failure."""

    model_config = ConfigDict(extra="forbid")

    trace_id: str
    success: bool
    iterations: int = Field(ge=0)
    tool_calls: int = Field(ge=0)
    termination: Termination
    events: tuple[TraceEvent, ...] = ()
