# ADR 0003: Bound iterations, tools, and structured recovery

- Status: accepted
- Date: 2026-07-18

## Decision

`RunLimits` requires positive `max_iterations`, `max_tool_calls`, and
`max_recovery_attempts`. The loop checks iteration and tool budgets before work.
Decision/reflection validation uses the dependency's bounded structured-output
runtime with `max_recovery_attempts` model calls per phase.

## Rationale

Separate counters make resource use inspectable. No model response can extend the
outer loop or bypass the inner validation bound.
