# ADR 0004: Detect repeated actions and repeated state keys

- Status: accepted
- Date: 2026-07-18

## Decision

Canonicalized tool name plus sorted structured argument values form a repeated-action
key. Reflections provide a concise application-visible `state_key`; repeated keys
terminate the run with a cycle reason. The detector does not inspect hidden reasoning
or compare arbitrary prose.

## Rationale

Exact structured repetition is deterministic, explainable, and safe to test. It is a
conservative guard, not a claim that all semantic cycles can be recognized.
