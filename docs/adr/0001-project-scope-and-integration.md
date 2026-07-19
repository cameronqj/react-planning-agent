# ADR 0001: Keep the ReAct loop small and consume the reliability sibling

- Status: accepted
- Date: 2026-07-18

## Context

`structured-output-agent` already provides Pydantic parsing, bounded structured
response recovery, explicit tool contracts, and an injected model adapter.
`react-planning-agent` needs a ReAct state machine, not a second general agent
framework. Copying the sibling would create two implementations of the same
reliability boundary and make evidence harder to interpret.

## Decision

Depend on a pinned Git revision of `structured-output-agent` and consume its
documented package/module APIs: `StructuredOutputAgent`, model adapter contracts,
`ToolRegistry`, `ToolDefinition`, and typed error classes from
`structured_output_agent.errors`. This repository owns only the ReAct orchestration,
state contracts, reflection, cycle detection, traces, and terminal semantics.

## Consequences

The new loop benefits from the sibling's tested validation and recovery behavior,
while the dependency remains visible and upgradeable in `pyproject.toml`. Installs
need network access unless the dependency is already cached. A future stable release
may replace the Git pin with a package release after compatibility evidence exists.
