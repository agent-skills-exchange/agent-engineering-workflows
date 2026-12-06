# Example contract

Resolve approvedModelId (TypeScript) or approved_model_id (Python),
credentials, exact SDK version and runtime under the private project first.
These are source examples, not executable fixtures or provider acceptance.
Do not print private results/stream text to public logs.

# Cursor SDK: Core Invocation Patterns

Almost every SDK integration fits one of these three shapes. Pick one deliberately; do not mix them casually.

## 1. `Agent.prompt(...)` for one-shots

Use for fire-and-forget scripts, single CI steps, or anything that should send one prompt, wait for a result, and exit.

### TypeScript

```typescript
import { Agent } from "@cursor/sdk";

const result = await Agent.prompt("Refactor src/utils.ts for readability", {
  apiKey: process.env.CURSOR_API_KEY!,
  model: { id: approvedModelId },
  local: { cwd: process.cwd() },
});

console.log(result.status, result.result);
```

### Python

```python
import os
from cursor_sdk import Agent, AgentOptions, LocalAgentOptions

result = Agent.prompt(
    "Refactor src/utils.py for readability",
    AgentOptions(
        api_key=os.environ["CURSOR_API_KEY"],
        model=approved_model_id,
        local=LocalAgentOptions(cwd=os.getcwd()),
    ),
)

print(result.status, result.result)
```

Prefer this shape for true one-shots because it disposes for you.

## 2. `Agent.create(...)` plus `agent.send(...)` for durable conversations

Use when you need streaming, follow-up turns, or lifecycle operations such as cancellation or status observation.

### TypeScript

```typescript
import { Agent } from "@cursor/sdk";

await using agent = await Agent.create({
  apiKey: process.env.CURSOR_API_KEY!,
  model: { id: approvedModelId },
  local: { cwd: process.cwd() },
});

const run = await agent.send("Find the bug in src/auth.ts");
for await (const event of run.stream()) {
  if (event.type === "assistant") {
    for (const block of event.message.content) {
      if (block.type === "text") process.stdout.write(block.text);
    }
  }
}
await run.wait();

const run2 = await agent.send("Now write a regression test for it");
await run2.wait();
```

### Python

```python
import os
from cursor_sdk import Agent, LocalAgentOptions

with Agent.create(
    model=approved_model_id,
    api_key=os.environ["CURSOR_API_KEY"],
    local=LocalAgentOptions(cwd=os.getcwd()),
) as agent:
    run = agent.send("Find the bug in src/auth.py")
    for message in run.messages():
        if message.type == "assistant":
            for block in message.message.content:
                if block.type == "text":
                    print(block.text, end="")
    run.wait()

    run2 = agent.send("Now write a regression test for it")
    run2.wait()
```

Python note: the default `Agent` path is sync. For servers and concurrent orchestration, use `AsyncClient.launch_bridge(...)` and `AsyncAgent`.

## 3. `Agent.resume(...)` for continuing an agent later

Use across process boundaries: cron jobs, webhook follow-ups, resumed CLI workflows, or long-lived multi-step automations.

Runtime is auto-detected from the ID prefix: `bc-` means cloud; anything else is local.

### TypeScript

```typescript
await using agent = await Agent.resume(previousAgentId, {
  apiKey: process.env.CURSOR_API_KEY!,
});

const run = await agent.send("Also update the changelog");
await run.wait();
```

### Python

```python
import os
from cursor_sdk import Agent, AgentOptions

with Agent.resume(
    previous_agent_id,
    AgentOptions(api_key=os.environ["CURSOR_API_KEY"]),
) as agent:
    run = agent.send("Also update the changelog")
    run.wait()
```

If resumed work still needs MCP tools, pass inline MCP server config again on the resume call.

## Pattern Selection Cheat Sheet

- **One prompt, one result, exit**: `Agent.prompt(...)`
- **Need streaming or follow-ups**: `Agent.create(...)` + `agent.send(...)`
- **Need to continue later by ID**: `Agent.resume(...)`

If you reach for `Agent.prompt(...)` and then immediately wish you had context for a second turn, you wanted the durable pattern instead.
