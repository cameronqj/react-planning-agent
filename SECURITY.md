# Security policy

## Scope

This prototype validates model-produced planning data, but it is not a sandbox or
complete security boundary. Registered tool handlers run with the host process's
permissions.

## Reporting a vulnerability

Please do not open a public issue for a suspected security problem. Use GitHub's
[private vulnerability reporting form](https://github.com/cameronqj/react-planning-agent/security/advisories/new)
with a minimal reproduction. Do not include credentials, personal data, raw prompts,
or hidden reasoning.

## Operational guidance

- Register only narrowly scoped, trusted callables.
- Validate tool arguments and results with explicit schemas.
- Keep traces sanitized and treat tool outputs as untrusted input.
- Do not expose a live registry to an untrusted model without application-owned
  authorization.
