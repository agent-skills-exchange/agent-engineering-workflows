# Cursor SDK: Operations and Troubleshooting

## Top Five Traps

### 1. Picking the wrong runtime by accident

If local or cloud is omitted, the caller can accidentally get a local agent when they meant cloud. Always pass runtime config explicitly.

### 2. Treating all failures as the same kind

- A thrown `CursorAgentError` means the run never really started: auth, config, or network.
- A returned `result.status == "error"` means the run did start and failed mid-flight.

Use different handling, logging, and exit codes for those two cases.

### 3. Forgetting to dispose

Leaked agents can leave behind child processes, open databases, and HTTP clients.

- TypeScript: prefer `await using`
- Python sync: prefer `with Agent.create(...) as agent:`
- Python async: prefer nested async context managers

### 4. Streaming without `wait()`

Streaming is only observation. `wait()` is what gives you the terminal result and closes out the run cleanly. You can skip streaming, but you should almost never skip `wait()`.

### 5. Assuming every `run` operation is always supported

Detached or rehydrated runs may not support all methods. Guard with `supports(...)`, then inspect `unsupportedReason(...)` / `unsupported_reason(...)` when needed.

## Failure Handling Pattern

### TypeScript

```typescript
import { Agent, CursorAgentError } from "@cursor/sdk";

try {
  const run = await agent.send(prompt);
  const result = await run.wait();

  if (result.status === "error") {
    console.error("run failed: " + result.id);
    process.exit(2);
  }
} catch (err) {
  if (err instanceof CursorAgentError) {
    console.error("startup failed: " + err.message + ", retryable=" + err.isRetryable);
    process.exit(1);
  }
  throw err;
}
```

### Python

```python
import sys
from cursor_sdk import CursorAgentError

try:
    run = agent.send(prompt)
    result = run.wait()

    if result.status == "error":
        print("run failed: " + result.id, file=sys.stderr)
        sys.exit(2)
except CursorAgentError as err:
    print(
        "startup failed: " + err.message + ", retryable=" + str(err.is_retryable),
        file=sys.stderr,
    )
    sys.exit(1)
```

## Production Defaults For Unattended Integrations

1. **Dispose every agent.**
2. **Log `run.id` and the agent ID immediately after `send()`.**
3. **Respect retryability signals** rather than blind retries.
4. **Pass the API key explicitly** in shared infrastructure.
5. **Prefer one-shot `Agent.prompt(...)`** when the workflow truly is one-shot.
6. **Preserve required independent review.** Do not set reviewer-suppression
   options as a convenience default or treat this guide as a review waiver.
7. **Be deliberate about ambient settings.** Resolve approved configuration
   explicitly; never drop mandatory project, user, team or MDM controls to
   make an unattended integration work. Changes need their actual authority.

## Observing A Run You Did Not Launch

Use only for an explicitly authorised bounded observation of the exact owned run.
An ID is not authority. Prefer event-driven completion; no autonomous polling.

### TypeScript

```typescript
const info = await Agent.get("bc-abc123", { apiKey });
const run = await Agent.getRun(runId, {
  runtime: "cloud",
  agentId: "bc-abc123",
  apiKey,
});

const localList = await Agent.list({ runtime: "local", cwd: process.cwd() });
```

### Python

```python
from cursor_sdk import CursorClient

with CursorClient.launch_bridge(workspace=".") as client:
    info = client.agents.get("bc-abc123")
    run = client.agents.get_run(run_id)
    local_list = client.agents.list(runtime="local", cwd=".")
```

A cloud `bc-...` agent ID is not the same thing as a run ID. Do not conflate them.

## Canvas Trigger

Use a separately qualified visualisation owner only for an approved rendering need.
Do not activate a dashboard or monitoring service merely because run IDs exist.

SDK error strings, stream text and results may contain private data or secrets.
The inherited snippets illustrate control flow, not safe production logging.
Redact/bound logs and keep output private before applying them.
