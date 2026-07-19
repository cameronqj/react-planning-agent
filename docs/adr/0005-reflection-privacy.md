# ADR 0005: Keep reflection concise and trace-safe

- Status: accepted
- Date: 2026-07-18

## Decision

Reflection returns only a concise summary, a bounded outcome (`continue`, `revise`, or
`terminate`), a safe state key, and an optional success answer. Traces record the
summary only as a generic transition marker and never persist raw model payloads,
full observations, arguments, prompts, or hidden reasoning.

## Rationale

The loop needs a correction signal, not chain-of-thought storage. Keeping the model
context in process memory allows the next decision without turning traces into a
data-exfiltration surface.
