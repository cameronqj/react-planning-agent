# react-planning-agent

[![CI](https://github.com/cameronqj/react-planning-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/cameronqj/react-planning-agent/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

**Experimental prototype.** A functional, auditable ReAct-style runtime that makes
`observe → decide → act → reflect` explicit, typed, bounded, and testable against an
OpenAI-compatible model server.

## What it does

- structured decisions, actions, observations, reflections, and terminal outcomes;
- registered-tool authority with validated arguments and results;
- hard iteration, tool-call, and structured-recovery budgets;
- repeated-action and repeated-state detection;
- concise sanitized trace events without hidden chain-of-thought logging; and
- graceful degradation into typed model, validation, tool, cycle, and budget failures.

The CLI exposes a small application-owned `add` tool. Library users can register
their own narrowly scoped tools through the public `ToolRegistry` boundary.

## Evidence and limits

This is not a general agent framework, production sandbox, memory/RAG system, or
proof of open-ended model reliability. The deterministic suite proves runtime
contracts with scripted responses and fake tools. The live path is an integration
surface: its behavior depends on the configured model and server.

## Quick start

```bash
python3 -m pip install -e ".[dev]"
```

Run against an OpenAI-compatible server by supplying its base URL and model, or
configure them through environment variables. The host address is intentionally not
stored in this repository.

```bash
export REACT_PLANNING_BASE_URL="http://<server>:<port>/v1"
export REACT_PLANNING_MODEL="<model-id>"
react-planning-agent models
react-planning-agent run "Use the add tool to calculate 2 plus 3."
```

`--model` is optional; when omitted, the first model returned by `/models` is used.
`--json` prints the sanitized typed summary. Limits can be adjusted with
`--max-iterations`, `--max-tool-calls`, and `--max-recovery-attempts`.

For deterministic local verification only:

```bash
make offline
```

Run tests and lint with:

```bash
make check
```

## Documentation

- [Project constitution](docs/constitution.md)
- [Architecture](docs/architecture.md)
- [Testing and evaluation](docs/testing.md)
- [Experiment log](docs/experiment-log.md)
- [ADRs](docs/adr/0001-project-scope-and-integration.md)

Future implementation work is tracked in [GitHub Issues](https://github.com/cameronqj/react-planning-agent/issues),
not in a committed task backlog.

## Related projects

- [`structured-output-agent`](https://github.com/cameronqj/structured-output-agent)
  is the pinned reliability layer for structured parsing/recovery and explicit tool
  validation; this project owns the ReAct loop around it.
- [`agent-cockpit`](https://github.com/cameronqj/agent-cockpit) is a repo-native
  control plane for deciding what work is ready; it does not run this loop.
- [`local-tool-proxy`](https://github.com/cameronqj/local-tool-proxy) repairs
  malformed local-model tool-call protocol shapes; it does not execute tools or
  replace an agent harness.

## License

MIT. See [LICENSE](LICENSE).
