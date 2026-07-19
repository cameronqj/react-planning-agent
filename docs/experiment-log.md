# Experiment log

## 2026-07-18 — foundation vertical slice

Status: implemented and checked offline.

The first slice demonstrates a typed observe → decide → act → reflect loop with a
registered deterministic tool, bounded iteration and tool budgets, structured
decision/reflection recovery, repeated-action and repeated-state detection, typed
terminal failures, and sanitized trace events. It does not demonstrate general
model reliability, provider compatibility, production security, or open-ended task
completion. The next evidence step is a frozen response corpus that exercises model
and tool failure categories across more scenarios.

## 2026-07-18 — live adapter validation

Status: integration path exercised against a configured local OpenAI-compatible
server; the server address is intentionally not recorded here.

The live client discovered an available model, requested JSON mode, completed a
registered addition tool call, and returned a successful typed summary. This is
provider/model-specific integration evidence, not deterministic proof of general
task completion. The live CLI still exposes hard iteration, tool, and recovery
limits, and the offline suite remains the CI evidence.
