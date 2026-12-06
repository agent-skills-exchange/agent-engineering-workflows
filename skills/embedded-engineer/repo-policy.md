# Embedded engineer — repo policy

Read this when deciding where a change belongs or how narrowly it should be
scoped.

## Factory scope

Resolve the exact factory and repository boundary from the private
project profile and live grant. Account access or a development label
does not authorise another factory. Customer-handed-off private
repositories remain read-only unless explicitly authorised.

## Layer decision tree

```text
Need a change?
├─ Upstream recipe or layer
│  └─ Use a bbappend in your BSP/distro layer; do not edit upstream directly
├─ Board/kernel/firmware/machine tuning
│  └─ BSP layer
├─ Distro/image/feature policy
│  └─ Distro layer
├─ Factory-only private behavior
│  └─ Subscriber/factory repo
└─ Customer-handed-off private repo
   └─ Stop unless explicitly authorized
```

## MACHINE scoping

Most sessions target one active `MACHINE`. Do not break others.

Use:

- machine-suffixed overrides
- machine-specific files under the right recipe path
- board-specific WKS or config only when required

Avoid:

- broad unsuffixed `:append` for board-specific changes
- changing shared parent machine includes for a one-board fix
- widening factory `machines:` or shared refs "while we're here"

## Public vs private

Public repos must not contain:

- secrets, tokens, credentials, customer data
- unpublished schematics or confidential artifacts
- local lab evidence that does not belong in source control

## Review checklist before commit / CI

1. Are the hunks scoped to the active `MACHINE`?
2. Are shared recipe appends justified?
3. Does the manifest / factory config avoid pulling unrelated boards into CI?
4. If a change must be global, did we say so explicitly and note what else to
   smoke-test?

## Repo roles

| Repo type | Typical role |
|-----------|--------------|
| BSP layer | board, kernel, OP-TEE, machine tuning |
| Distro layer | image / distro policy |
| Subscriber/factory repo | private factory behavior |
| App/container repos | application delivery path |

Use the narrowest repo/layer that correctly owns the change.

## Build-host workspace layout

Use the actual private project layout: west manifest/app and shared
Zephyr/modules, external SDK, KAS superproject/submodules and managed
layers. Do not duplicate shared SDK/source trees or invent another
west workspace for a board-only build. Resolve aliases/symlinks before
treating two paths as separate source. Keep per-board/per-MACHINE
build directories when branch isolation is unnecessary.

No dated backup sprawl or unneeded parallel layer clones. Build
output being regenerable does not authorise deletion; preserve
active work, source/pin identity, recovery and cache ownership.

## Parallel agents / multiple devices: worktrees (with caveats)

When more than one agent works the same repo, or you need **different branches
for different devices at the same time**, give each lane its own `git worktree`
instead of sharing one checkout — see
[the qualified collaboration/worktree owner](dependency-notes.md#task-scoped-external-guidance)
"Multiple agents / parallel lanes". Keep each lane's actual checkout, branch/device and ownership explicit.
Use the approved host worktree mechanism; no site-specific helper is
bundled or implicitly invoked here. Embedded trees need care:

- **Plain git repos** (BSP layer, distro layer, app/container repos): worktrees
  are straightforward — one dir per branch/device/agent.
- **Zephyr west workspace** (actual project root): a worktree of the manifest/
  app repo (actual manifest/app owner) is fine, but do **not** create a second west
  workspace or duplicate the shared `zephyr/` + `modules/` trees. If you
  only need a different board, prefer separate build dirs (`build/<board>`) over a
  new worktree.
- **kas superproject** (the actual project, submodules + kas-managed
  `build/layers/`): a fresh worktree does **not** auto-populate submodules — run
  the submodule/kas checkout in the new worktree, and remember `build/` is
  per-worktree and regenerable. When the only difference is `MACHINE`, prefer a
  per-`MACHINE` build dir in one checkout; use a worktree only when you genuinely
  need a different **branch** concurrently.
- Record which dir → which branch/device in the repo's integration/contract doc
  and shared coordination memory so lanes don't collide.
