# Testing and evaluation

The core suite is hermetic: it uses scripted model responses, deterministic fake
tools, no credentials, no network calls, and no wall-clock assertions. Live server
checks are separate integration evidence and are never required by CI.

## Required evidence

- schema and state-transition tests cover the public contracts;
- budget tests prove iteration and tool hard stops;
- cycle tests prove repeated action and repeated state termination;
- reflection tests prove continue, revise, and explicit termination behavior;
- degradation tests prove model validation/provider failures and tool failures are
  typed rather than raised into callers;
- integration tests prove an offline one-tool and multi-step run;
- trace tests prove state transitions are visible without hidden reasoning, raw
  prompts, or secret tool arguments.

Run:

```bash
python3 -m pytest
python3 -m ruff check .
```

For a configured OpenAI-compatible server, use `react-planning-agent models` and
`react-planning-agent run "..."`. The CLI discovers a model when `--model` is not
provided and returns a nonzero status for a typed unsuccessful run.

These tests establish runtime behavior, not model quality. A future evaluation
should use frozen provider responses and report completion, failure reason, cycle,
budget, and redaction metrics separately. Live-provider runs remain integration
evidence and must not be described as deterministic proof.
