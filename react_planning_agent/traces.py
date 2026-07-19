"""Sanitized trace collection for visible state transitions."""

from __future__ import annotations

from .schemas import TerminationReason, TraceEvent


class TraceRecorder:
    """Collect events with only safe, application-selected fields."""

    def __init__(self, trace_id: str) -> None:
        self.trace_id = trace_id
        self.events: list[TraceEvent] = []

    def record(
        self,
        phase: str,
        *,
        iteration: int,
        summary: str,
        tool_name: str | None = None,
        argument_keys: tuple[str, ...] = (),
        reason_code: TerminationReason | None = None,
    ) -> TraceEvent:
        event = TraceEvent(
            trace_id=self.trace_id,
            sequence=len(self.events) + 1,
            iteration=iteration,
            phase=phase,  # type: ignore[arg-type]
            summary=summary,
            tool_name=tool_name,
            argument_keys=argument_keys,
            reason_code=reason_code,
        )
        self.events.append(event)
        return event
