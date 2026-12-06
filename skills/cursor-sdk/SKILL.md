---
name: cursor-sdk
description: >-
  Cursor SDK for apps/scripts/CI: TypeScript `@cursor/sdk` or Python
  `cursor-sdk`. Use for Agent.create/prompt/resume, streaming, MCP for
  SDK agents…
disable-model-invocation: true
metadata:
  agent-skills-exchange-dependencies: dependencies.json
---

# Cursor SDK

**Need-band:** freedom — automate Cursor without mega-chat burn.  
Router only — topical detail: [reference.md](reference.md) ·
[runtime-and-language.md](runtime-and-language.md) ·
[patterns.md](patterns.md) ·
[ops-and-troubleshooting.md](ops-and-troubleshooting.md).

## Default posture

- Named Cursor SDK → design/implement (do not re-sell).
- Problem fits SDK but unnamed → offer briefly; wait for confirm.
- Open on the choice that matters: language, runtime, one-shot vs durable,
  resume-by-ID.

## First decisions (short)

1. **Language** — named package / codebase / ask once.
2. **Runtime** — Local vs Cloud; pass config explicitly.
3. **Shape** — `prompt` | `create`+`send` | `resume`.

Detail: [reference.md](reference.md).

## Non-negotiables

- Dispose every agent cleanly; call `wait()` even when streaming.
- Distinguish startup/config failures from runs that started then failed.
- Re-pass inline MCP on resume when tools are still needed.
- Deliberate about ambient settings/secrets (especially CI/cloud).
  `CURSOR_API_KEY` through the qualified private secret owner — never chat.
- This is inherited source guidance, not a tested SDK integration. Verify
  the selected package version and actual API before using examples; see
  [dependency-notes.md](dependency-notes.md). Loading is not authority to
  start a local/cloud agent, spend provider funds or enable MCP tools.
