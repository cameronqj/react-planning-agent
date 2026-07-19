# Project Constitution

## Purpose

`react-planning-agent` is an experimental runtime for making a small ReAct loop
inspectable: observe, decide, act, and reflect under explicit limits. Its strongest
claim is that these transitions and failure boundaries can be tested offline.

## Principles

1. **Explicit state transitions.** Every run MUST move through typed observe, decide,
   act, and reflect transitions. A transition that cannot be represented by a public
   contract is not part of the runtime.
2. **Contracts before execution.** Decisions, actions, tool arguments, tool results,
   reflections, and terminal outcomes MUST be validated before the next stage. The
   runtime MUST use only registered application-owned tools.
3. **Bounded autonomy.** Iterations, tool calls, and structured-output recovery
   attempts MUST have positive hard limits. No model response may create an
   unbounded retry or recursion path.
4. **Application-owned authority.** Models may request a named registered action but
   MUST NOT execute generated code, infer actions from prose, or bypass validation.
5. **No hidden chain-of-thought logging.** Traces MAY record concise decision and
   reflection summaries, selected tool names, safe field names, observations at a
   safe level, and stable reason codes. They MUST NOT persist raw prompts, secrets,
   full tool arguments, full model responses, or hidden reasoning by default.
6. **Graceful degradation.** Model, validation, tool, cycle, and budget failures
   MUST become typed terminal outcomes with a stable reason code and trace ID.
7. **Deterministic evidence.** Offline fake models and fake tools MUST prove runtime
   behavior without implying general model reliability.
8. **Small public surface.** Memory, RAG, multi-agent debate, arbitrary code
   execution, cost routing, and a general agent framework are out of scope.
9. **Honest documentation.** README claims MUST distinguish demonstrated behavior
   from live-provider integration and unproven model quality.

## Evidence levels

- **Demonstrated:** covered by deterministic tests in this repository.
- **Integration candidate:** behind an injected model adapter or registered tool,
  but not verified against every provider or deployment.
- **Unproven:** open-ended task completion, model reliability, production security,
  latency, and cost behavior.

## Change discipline

Boundary changes require an ADR. New runtime behavior requires an offline test.
Documentation MUST state what the test evidence does and does not establish.
