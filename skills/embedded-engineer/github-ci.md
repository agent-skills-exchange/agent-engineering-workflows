# Embedded engineer — GitHub Actions CI

Read this when adding or editing `.github/workflows/*`, or when a doc-only commit
unexpectedly burns Android/iOS/firmware CI minutes.

## Default policy

- **Verify action runtimes and runner compatibility.** Check the
  chosen release's actual metadata, release notes and GitHub's
  supported runtimes. Pin an immutable release SHA with a version
  comment and verify its required runner version. Historical
  major/version claims are not current compatibility evidence.
- **Containerize self-hosted PR gates.** Run project checks inside a pinned or
  upstream-published Docker image on the organization runner; keep compilers
  and build dependencies off the host. Pattern:
  `containerized-self-hosted-ci`.
- Prefer the upstream project's own CI image (for NuttX:
  `ghcr.io/apache/nuttx/apache-nuttx-ci-linux`), then pin its digest after a
  proven run. Document any matrix or host-OS gaps.
- Provision the runner host with Docker and transport only. Do not fall back to
  ad-hoc host package installation merely because a first container run finds
  Docker missing.
- **Optimise repeat-run latency.** Measure job and step timings before changing
  the workflow, then cache the measured expensive immutable inputs: pinned
  toolchains, package downloads, dependency stores, SDKs, and export templates.
  On persistent self-hosted runners, prefer a durable disk/tool-cache path over
  downloading the same release every job; use the Actions cache when runners
  are ephemeral or the cache must move between machines.
- Cache keys must include every compatibility boundary that can change the
  result: tool/version, architecture, lockfile or dependency hash, and upstream
  checksum where available. Validate a marker/checksum before reuse and only
  mark a cache complete after population succeeds. Do not trade reproducibility
  for speed or silently reuse mutable `latest` content.
- Keep caches bounded and separate from source worktrees and build artefacts.
  Record both cold and warm timings after the change; the warm run is the proof
  that the optimisation actually removed the bottleneck.
- Avoid expensive compilation for genuine documentation-only
  changes only when the actual required checks remain satisfied.
  Keep a cheap genuine required aggregate; skipped workflows must
  not strand required branch statuses. Docs can be build inputs.
- Match path filters to actual dependencies. Source, tests, build
  helpers, lockfiles, recipes, DTS/Kconfig, submodule pointers and
  workflow changes must retain relevant checks. Artifact-fetch
  helpers may be excluded only if not used by the build. Never
  ignore a whole backend/layer because some files are only docs.
- Do not define both `paths` and `paths-ignore` for the same
  event. Use Actions-aware validation. With `paths-ignore`,
  every changed path must match to skip the workflow.
- Keep explicit full-build dispatch when the project requires it.
  Store uploads require the separately authorised publication
  contract, branch/version checks and protected credentials; a
  push is not publication authority. Workflow/run deletion and
  retention changes need explicit reviewed scope, not automatic
  cleanup for speed.

## Self-hosted runner registration and lifecycle

- Match the runner registration scope to the repository that owns the gate.
  A runner registered to another organization, or to one repository in the
  correct organization, cannot service sibling repositories even when its host
  and labels look suitable.
- Before relying on a label such as `yocto`, prove all of: registration scope,
  runner online/idle state, exact job labels, Docker availability, and runner
  version. A systemd unit reported as `active` is not sufficient evidence.
- Run one listener per registration. Systemd units that launch `run.sh` must
  stop the entire runner process tree (normally `KillMode=control-group`), not
  only the shell process. `KillMode=process` can leave old `Runner.Listener`
  children alive across restarts and cause a repeating `A session for this
  runner already exists` conflict while the service misleadingly stays active.
- Diagnose a queued self-hosted job from both sides: inspect the job's requested
  labels in the GitHub API, then inspect the intended host's `.runner`, process
  tree, and latest `_diag/Runner_*.log`. Do not relabel, re-register, kill, or
  restart an unknown or busy runner merely to clear the queue.
- Organization runner discovery or registration remains an administrator gate;
  preserve interactive hardware-backed authentication when that is the local
  security policy.

## Agent watch hygiene (chat bloat)

Long CI jobs should not generate repeated model wakeups or
busy waits. Use actual completion events or a user-authorised
heartbeat, with one bounded observation per scheduled run.

**Do:**

1. Before `workflow_dispatch`, snapshot the workflow's current run IDs. After
   dispatch, identify the new run by set difference plus exact workflow, ref,
   head SHA and actor. Never use a handwritten, rounded or guessed timestamp as
   the correlation boundary. If no baseline was captured, inspect GitHub's
   returned `created_at` values before concluding the run is absent.
2. An accepted dispatch can take time to appear. An empty immediate run-list
   read is inconclusive and must not by itself trigger another dispatch. Record
   the GitHub request ID, make only the authorised bounded follow-up read, and
   stop or ask before retrying the external action.
3. Record the correlated run URL and hand observation to the
   supported event/authorised heartbeat mechanism. No autonomous
   polling loop, repeated quick checks or duplicate dispatch.
4. Creating another chat requires the principal's explicit request.
5. On failure: one `--log-failed` (or job logs API) **redirected to a file** or
   piped through `rg`/`head -40` — **never into chat** (the principal 2026-08-27). Model
   reply = run URL + failed job name + ≤5 root-cause lines, not the log body.
6. Keep the repair scope separate from unrelated bench work;
   do not create or message another chat without authorisation.

**Do not:** `gh run watch` in Cursor; spawn explore/generalPurpose workers
to “wait on CI”; **paste CI logs into chat** — never dump `gh run view
--log-failed`, job logs, or build spew into the model thread.

Host guard configuration and private CI recipes belong to the
qualified private profile. Guidance alone does not prove a
runtime guard is installed or enforces every command.

## When editing workflows

1. Audit every `uses:` line against the action's release notes; reject majors
   that still declare a deprecated Node runtime.
2. On self-hosted Linux, verify the selected action's runner compatibility, then verify Docker
   availability and use a container job or
   explicit `docker run`; record runner labels and image.
3. Inspect the previous run's per-step durations. Preserve or add correctly
   keyed caches for repeated downloads/tool setup and prove a warm run; do not
   add caching speculatively to steps that are already cheap.
4. Check what the last doc-only commit actually changed — that is the failure
   mode you are fixing.
5. Validate dependency-aware filters and genuine required checks.
6. Confirm `workflow_dispatch` remains available for manual full builds.
7. Verify an authorised relevant change skips only unnecessary
   expensive jobs while actual required checks still complete.

## Proof class reminder

GitHub CI is for code/build/test proof. Foundries/factory CI is a separate,
slower class — see [foundries-ci.md](foundries-ci.md). Doc edits should not
consume either without reason.
