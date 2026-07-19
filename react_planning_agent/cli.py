"""Functional live CLI plus an explicit deterministic offline mode."""

from __future__ import annotations

import argparse
import json
import os
import sys

from pydantic import BaseModel
from structured_output_agent.model import ModelRequest, ModelResponse
from structured_output_agent.schemas import ToolDefinition
from structured_output_agent.tools import ToolRegistry

from .live import LiveModel, LiveModelConfig, list_models
from .loop import ReActAgent, RunLimits
from .schemas import PlanningRunSummary


class AddArguments(BaseModel):
    a: int
    b: int


class AddResult(BaseModel):
    total: int


def build_registry() -> ToolRegistry:
    """Build the small application-owned tool set exposed by the CLI."""

    registry = ToolRegistry()
    registry.register(
        ToolDefinition("add", "Add two integers", AddArguments, AddResult),
        lambda **kwargs: {"total": kwargs["a"] + kwargs["b"]},
    )
    return registry


class OfflineModel:
    """Scripted model retained for deterministic tests and local smoke checks."""

    def __init__(self) -> None:
        self.responses = [
            ModelResponse(
                content=json.dumps(
                    {
                        "kind": "act",
                        "summary": "Use the registered addition tool.",
                        "action": {"tool_name": "add", "arguments": {"a": 2, "b": 3}},
                    }
                )
            ),
            ModelResponse(
                content=json.dumps(
                    {
                        "outcome": "terminate",
                        "summary": "The deterministic result is complete.",
                        "state_key": "sum-complete",
                        "success": True,
                        "answer": "5",
                    }
                )
            ),
        ]

    def complete(self, request: ModelRequest) -> ModelResponse:
        if not self.responses:
            raise AssertionError("offline mode requested more responses than expected")
        return self.responses.pop(0)


def _print_summary(summary: PlanningRunSummary, *, as_json: bool = False) -> None:
    if as_json:
        print(json.dumps(summary.model_dump(mode="json"), indent=2, sort_keys=True))
        return
    for event in summary.events:
        tool = f" tool={event.tool_name}" if event.tool_name else ""
        reason = f" reason={event.reason_code.value}" if event.reason_code else ""
        print(f"{event.sequence:02d} iteration={event.iteration} {event.phase}{tool}{reason}")
        print(f"   {event.summary}")
    print(
        f"terminal={summary.termination.reason_code.value} "
        f"success={summary.success} answer={summary.termination.answer!r}"
    )


def _config_from_args(args: argparse.Namespace) -> LiveModelConfig:
    base_url = args.base_url or os.getenv("REACT_PLANNING_BASE_URL") or os.getenv("OPENAI_BASE_URL")
    if not base_url:
        raise ValueError("Provide --base-url or set REACT_PLANNING_BASE_URL.")
    return LiveModelConfig(
        base_url=base_url,
        model=args.model or os.getenv("REACT_PLANNING_MODEL") or os.getenv("OPENAI_MODEL"),
        api_key=args.api_key or os.getenv("OPENAI_API_KEY", "local"),
        json_mode=not args.no_json_mode,
    )


def _run_live(args: argparse.Namespace) -> int:
    try:
        config = _config_from_args(args)
        live = LiveModel(config)
        summary = ReActAgent(
            live.adapter,
            tools=build_registry(),
            limits=RunLimits(
                max_iterations=args.max_iterations,
                max_tool_calls=args.max_tool_calls,
                max_recovery_attempts=args.max_recovery_attempts,
            ),
        ).run(args.task)
    except Exception as error:
        print(f"react-planning-agent: {type(error).__name__}: {error}", file=sys.stderr)
        return 2
    _print_summary(summary, as_json=args.json)
    return 0 if summary.success else 1


def _list_models(args: argparse.Namespace) -> int:
    try:
        models = list_models(_config_from_args(args))
    except Exception as error:
        print(f"react-planning-agent: {type(error).__name__}: {error}", file=sys.stderr)
        return 2
    for model in models:
        print(model)
    return 0


def _offline() -> int:
    summary = ReActAgent(OfflineModel(), tools=build_registry()).run("Calculate 2 + 3.")
    print("REACT OFFLINE CHECK")
    _print_summary(summary)
    return 0 if summary.success else 1


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run a bounded ReAct planning agent.")
    commands = parser.add_subparsers(dest="command", required=True)

    run = commands.add_parser("run", help="Run against an OpenAI-compatible model server.")
    run.add_argument("task")
    run.add_argument("--base-url", help="OpenAI-compatible /v1 base URL.")
    run.add_argument("--model", help="Model ID; defaults to the first model returned by /models.")
    run.add_argument("--api-key", help="API key, if the server requires one.")
    run.add_argument("--no-json-mode", action="store_true", help="Do not request JSON mode.")
    run.add_argument("--json", action="store_true", help="Print the sanitized summary as JSON.")
    run.add_argument("--max-iterations", type=int, default=4)
    run.add_argument("--max-tool-calls", type=int, default=4)
    run.add_argument("--max-recovery-attempts", type=int, default=2)

    models = commands.add_parser("models", help="List models from an OpenAI-compatible server.")
    models.add_argument("--base-url", help="OpenAI-compatible /v1 base URL.")
    models.add_argument("--model", help="Optional model ID.")
    models.add_argument("--api-key", help="API key, if the server requires one.")
    models.add_argument("--no-json-mode", action="store_true")

    commands.add_parser("offline", help="Run the deterministic offline check.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    if args.command == "run":
        return _run_live(args)
    if args.command == "models":
        return _list_models(args)
    return _offline()


if __name__ == "__main__":
    raise SystemExit(main())
