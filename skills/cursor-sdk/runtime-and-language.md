# Cursor SDK: Runtime, Language, and MCP

## Choose The Language First

Use this order:

1. **The user named it.** If they said `@cursor/sdk`, `cursor-sdk`, `cursor_sdk`, `npm install`, `pip install`, or showed imports, follow that.
2. **The codebase signals it.** `package.json`, `tsconfig.json`, or `.ts` files point to TypeScript. `pyproject.toml`, `requirements.txt`, `uv.lock`, or `.py` files point to Python.
3. **No signal either way.** Ask one short question and wait: `TypeScript or Python?`

Do not pick a language for them when the integration is new and both are plausible.

## Runtime In One Sentence Each

- **Local**: runs on the caller's machine against `cwd`, reusing their checkout, env, and credentials.
- **Cloud**: runs on a Cursor-hosted VM against a freshly cloned repo, which is better for long jobs and real PR workflows.

Always pass either local or cloud config explicitly. Do not rely on the local default.

## TypeScript vs Python

The concepts are the same across both SDKs; the differences that matter operationally are:

- **TypeScript** uses camelCase and is async-first.
- **Python** uses snake_case and the main `Agent` API is sync by default.
- **Python async work** belongs on `AsyncClient.launch_bridge(...)` and `AsyncAgent`. Do not mix sync and async SDK clients in the same code path.

Pick Python async only when the surrounding application is already async or needs concurrent orchestration.

## Auth, Minimum Viable

Have the qualified secret owner supply CURSOR_API_KEY to the approved
process without putting a value in shell history or command arguments.

Both SDKs can read `CURSOR_API_KEY` when no key is passed explicitly.

- User keys: [Cursor Dashboard → Integrations](https://cursor.com/dashboard/integrations)
- Team service-account keys: Team Settings → Service accounts

Team Admin API keys are not supported here.

In shared infrastructure, pass `apiKey` / `api_key` explicitly rather than relying on ambient env.

Common 401 causes:

- surrounding whitespace in the key
- a key minted against the wrong environment
- a key that lacks repo access for a cloud run

## Model Selection

Do not hardcode unusual model IDs without confirming the caller has access.

List available models first when the choice matters:

```typescript
import { Cursor } from "@cursor/sdk";

const models = await Cursor.models.list({ apiKey: process.env.CURSOR_API_KEY! });
```

```python
from cursor_sdk import Cursor

models = Cursor.models.list()
```

Practical defaults:

- `composer-2.5` appears in the inherited examples; it is not a current
  availability, price or default-model claim. Resolve the approved model.
- `{ id: "auto" }` in TypeScript or `model="auto"` in Python lets the server pick.
- Pass a model regardless of runtime to keep behavior predictable.

## MCP Servers

Both SDKs support the same conceptual MCP transports:

- **HTTP** with static `headers` or OAuth `auth`
- **stdio** with `command`, `args`, and `env`

Key rules:

- **Local agents** can use stdio or HTTP servers available on the caller's machine.
- **Cloud agents** can use HTTP or stdio inside the VM.
- HTTP auth and headers for cloud are handled by Cursor's backend before the VM sees them.
- Stdio `env` for cloud is passed into the VM, so treat it as runtime secret material.

Two sharp edges:

1. **Per-send inline MCP servers replace creation-time servers instead of merging.**
2. **Inline MCP servers are not persisted across `Agent.resume(...)`.** Pass them again on resume when the agent still needs those tools.

For full MCP schema and auth options, see [Cursor MCP](https://cursor.com/docs/mcp) and the language-specific SDK docs.
