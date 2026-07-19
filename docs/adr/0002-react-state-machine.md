# ADR 0002: Model ReAct as explicit typed transitions

- Status: accepted
- Date: 2026-07-18

## Decision

Represent the loop as `observe → decide → act → reflect`. A decision either requests
one explicit registered action or contains an explicit termination. A tool result
becomes an observation, and a reflection chooses continue, revise, or terminate.

## Rationale

Named transitions make tests and traces inspectable. They also keep prose separate
from authority: only a validated `Action` reaches the registry.
