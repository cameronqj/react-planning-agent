"""Deterministic repeated-action and repeated-state guards."""

from __future__ import annotations

import json

from .schemas import Action


def action_key(action: Action) -> str:
    """Return a stable key for an explicit structured action."""

    return json.dumps(
        {"tool_name": action.tool_name, "arguments": action.arguments},
        sort_keys=True,
        separators=(",", ":"),
        default=str,
    )


class CycleDetector:
    """Track exact structured repetitions, without interpreting prose."""

    def __init__(self) -> None:
        self._actions: set[str] = set()
        self._states: set[str] = set()

    def repeated_action(self, action: Action) -> bool:
        key = action_key(action)
        if key in self._actions:
            return True
        self._actions.add(key)
        return False

    def repeated_state(self, state_key: str) -> bool:
        if state_key in self._states:
            return True
        self._states.add(state_key)
        return False
