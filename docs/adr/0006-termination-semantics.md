# ADR 0006: Return one typed summary for every terminal path

- Status: accepted
- Date: 2026-07-18

## Decision

Every run returns `PlanningRunSummary` with a stable trace ID, success flag, counts,
sanitized events, and a `Termination`. Success may be explicit model termination or
successful reflection termination. Failures distinguish model, validation, tool,
cycle, repeated action, iteration-limit, and tool-budget causes.

## Rationale

Callers can handle all outcomes without parsing exceptions or logs. Stable reason
codes keep offline evaluation and future integrations comparable.
