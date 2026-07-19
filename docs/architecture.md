# Architecture

```text
AgentTask
   |
   v
observe -> decide -> [act -> observe -> reflect] -> typed termination
              |              |          |
              |              |          +-- cycle detector
              |              +-- registered ToolRegistry
              +-- structured-output-agent validation/recovery

all transitions -> sanitized TraceEvent -> PlanningRunSummary
```

## Responsibilities

- `schemas.py` defines the typed task, ReAct states, transitions, limits, and
  terminal outcomes. It intentionally has no hidden-reasoning field.
- `planner.py` builds model requests for decisions and reflections and delegates
  structured parsing, validation, and bounded recovery to the documented
  `structured-output-agent` package/runtime boundary.
- `loop.py` owns the observe/decide/act/reflect state machine, hard budgets, tool
  authority, and conversion of all failures into `PlanningRunSummary`.
- `cycle_detection.py` canonicalizes structured actions and state keys. It does not
  inspect prose or attempt semantic model reasoning.
- `traces.py` emits JSON-friendly, sanitized events. Tool argument values and model
  payloads remain in process memory only as needed for the current run.
- `termination.py` centralizes stable reason codes and failure construction.
- `live.py` builds the configured OpenAI-compatible client and reuses the sibling's
  adapter boundary with JSON-mode defaults.
- `cli.py` runs the live agent or an explicit deterministic offline check.

## Dependency boundary

The runtime consumes a pinned Git revision of `structured-output-agent`. It uses the
sibling's documented package and module APIs: `StructuredOutputAgent`, model adapter
request/response types, `ToolRegistry`, `ToolDefinition`, and typed error classes
from `structured_output_agent.errors`. This project owns the ReAct state machine and
does not copy or modify the sibling implementation.

The model adapter remains injected. `live.py` constructs an OpenAI client from
application-supplied configuration, adds conservative JSON-mode and temperature
defaults for local inference, and passes it through the sibling's
`OpenAICompatibleAdapter`. Credentials and provider behavior remain application
configuration rather than repository state.

## State-machine rules

1. A task creates an initial safe observation and a fresh trace ID.
2. Each iteration asks for exactly one typed `Decision`.
3. `terminate` returns a typed outcome immediately. `act` must contain an action.
4. An action is checked for repeated use and tool budget before registry invocation.
5. A registered tool validates arguments, runs application-owned code, and validates
   the result. Its result becomes the next typed `Observation`.
6. Each action is followed by one typed `Reflection`. Reflection may continue, ask
   for a revised plan, or explicitly terminate.
7. Iteration, tool, repeated-action, repeated-state, validation, model, and tool
   failures all return a `PlanningRunSummary`.

Every path has a finite number of model calls: each outer iteration is bounded, and
each decision/reflection parse is bounded by the dependency's configured recovery
attempts.
