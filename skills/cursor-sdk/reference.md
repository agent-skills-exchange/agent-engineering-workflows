# Cursor SDK — reference

Dispatcher: [SKILL.md](SKILL.md). This index points at the topical files
(already the progressive-disclosure split).

| Need | Read |
|------|------|
| Language, runtime, auth, models, MCP transport | [runtime-and-language.md](runtime-and-language.md) |
| TypeScript/Python patterns: prompt, create/send, resume | [patterns.md](patterns.md) |
| Failure handling, disposal, retries, observing runs | [ops-and-troubleshooting.md](ops-and-troubleshooting.md) |

## First decisions (detail)

### Language

1. User named `@cursor/sdk`, `cursor-sdk`, or `cursor_sdk`.
2. Codebase already points to TypeScript or Python.
3. If both plausible: one short question — `TypeScript or Python?`

### Runtime

- **Local** — caller checkout, env, credentials.
- **Cloud** — repo-clone, long jobs, CI / PR.

Always pass runtime config explicitly; do not rely on the local default.

### Invocation shape

- `Agent.prompt(...)` — one-shot
- `Agent.create(...)` + `agent.send(...)` — durable conversations
- `Agent.resume(...)` — continue later by ID

## Fast path

1. `runtime-and-language.md`
2. `patterns.md`
3. `ops-and-troubleshooting.md` if unattended / resumable / production
4. Implement the narrowest pattern

## Secrets

Resolve CURSOR_API_KEY through the existing qualified private secret owner.
No capture/resolver implementation is bundled; never enter a value in chat.

## Related

Use a separately qualified visualisation owner when explicitly needed.
No monitoring, dashboard deployment or optional skill activation is implied.
