from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any

from pydantic import BaseModel
from structured_output_agent.errors import ModelProviderError
from structured_output_agent.model import ModelRequest, ModelResponse
from structured_output_agent.schemas import ToolDefinition
from structured_output_agent.tools import ToolRegistry

from react_planning_agent.loop import ReActAgent, RunLimits


class AddArguments(BaseModel):
    a: int
    b: int


class AddResult(BaseModel):
    total: int


@dataclass
class ScriptedModel:
    responses: list[ModelResponse]
    requests: list[ModelRequest] = field(default_factory=list)

    def complete(self, request: ModelRequest) -> ModelResponse:
        self.requests.append(request)
        if not self.responses:
            raise AssertionError("ScriptedModel received more requests than expected")
        response = self.responses.pop(0)
        if isinstance(response, Exception):
            raise response
        return response


class FailingModel:
    def complete(self, request: ModelRequest) -> ModelResponse:
        raise ModelProviderError("provider unavailable", debug_detail="provider secret")


def content(value: Any) -> ModelResponse:
    return ModelResponse(content=value if isinstance(value, str) else json.dumps(value))


def action(tool_name: str = "add", a: int = 2, b: int = 3) -> ModelResponse:
    return content(
        {
            "kind": "act",
            "summary": "Use the registered tool.",
            "action": {"tool_name": tool_name, "arguments": {"a": a, "b": b}},
        }
    )


def reflection(
    state_key: str = "state-1",
    *,
    outcome: str = "continue",
    success: bool = False,
    answer: str | None = None,
) -> ModelResponse:
    return content(
        {
            "outcome": outcome,
            "summary": "The result was checked.",
            "state_key": state_key,
            "success": success,
            "answer": answer,
        }
    )


def terminate(answer: str = "done") -> ModelResponse:
    return content(
        {
            "kind": "terminate",
            "summary": "The task is complete.",
            "termination": {
                "reason_code": "success",
                "message": "Completed explicitly.",
                "answer": answer,
            },
        }
    )


def registry(handler=None) -> ToolRegistry:
    tools = ToolRegistry()
    tools.register(
        ToolDefinition("add", "Add two integers", AddArguments, AddResult),
        handler or (lambda **kwargs: {"total": kwargs["a"] + kwargs["b"]}),
    )
    return tools


def agent(responses, *, limits: RunLimits | None = None, tools=None) -> ReActAgent:
    return ReActAgent(
        ScriptedModel(list(responses)),
        tools=tools or registry(),
        limits=limits,
    )
