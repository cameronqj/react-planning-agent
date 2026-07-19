"""Helpers for stable terminal outcomes."""

from __future__ import annotations

from .schemas import Termination, TerminationReason


def terminal(
    reason_code: TerminationReason,
    message: str,
    *,
    answer: str | None = None,
) -> Termination:
    return Termination(reason_code=reason_code, message=message, answer=answer)
