# Contributing

This is an experimental project. Keep changes small, inspectable, and
evidence-based.

Before opening a pull request:

1. add deterministic tests for behavior changes;
2. run `make check`;
3. update the relevant documentation or ADR when a boundary changes; and
4. state what the tests do and do not establish.

Do not add live credentials, raw prompt fixtures, hidden reasoning, or arbitrary
code execution to tests. Prefer injected scripted models and deterministic tools.
