# Embedded engineer — Foundries CI

Read this when deciding whether to trigger Foundries CI, how to batch changes,
or what ETA to quote.

## Default policy

- Obtain actual runner/working/build/download/sstate/scratch paths and
  ownership from the private build-host profile. Preflight space and
  inodes on that filesystem; never transpose another host's mount.
- Do not trigger Foundries CI casually.
- Confirm with the user before manifest pins, subscriber pushes, or force-builds
  unless they explicitly asked for a build in this session.
- Prefer one logical batch per CI run.
- Run Yocto/KAS/BitBake only on the approved remote build host; never
  fall back to the operator workstation or its local containers.
  Verify the execution host and live coverage before launch.
- Prefer moving to CI after the source version of the fix exists and the user
  wants factory/OTA proof.
- During active board development, follow
  [development-speed-ladder.md](development-speed-ladder.md): prove at the
  lowest affected layer and batch factory CI at a deliberate integration
  checkpoint. A 30–45 minute image build is an integration sensor, not the
  edit/compile/test loop.

## GitHub CI vs Foundries CI

Treat these as different proof classes:

- **GitHub CI required** when the repo has meaningful code/build/test checks.
- **GitHub CI advisory** for docs-only or light lint/report workflows — and
  configure workflows so doc-only pushes do not start compile jobs; see
  [github-ci.md](github-ci.md).
- **Foundries CI** is for release-image / OTA / deployed-image questions, not as
  the default answer to ordinary code or bench questions.

Do not skip a faster GitHub CI or bench proof path just because Foundries exists.

## the project owner product-readiness and release boundary

Use [ci-release-proof-ladder.md](ci-release-proof-ladder.md) for the full
contract. In summary:

- development CI builds one labelled tuple on the internal focused runner;
- the GitHub merge queue builds every active+maintained tuple internally;
- Foundries then builds only tuples actually included in the release;
- the exact release artifact must pass HIL before customer deployment;
- the project owner OTA runs as a non-blocking lab shadow until an explicit parity decision
  promotes it to a release gate.

Do not use Foundries to duplicate the whole internal compatibility matrix. It
is the current production build/OTA proof. Prefer build-once promotion; when
Foundries and the project owner must produce different artifact representations, record both
hashes, prove input/pin equivalence and require deployment/HIL evidence for each.

## Pre-flight before CI

Check what you can without a full build:

- bbappend paths and machine overrides
- manifest syntax / target SHA correctness
- patch format / known failure patterns
- whether the change can be validated with existing artifacts or a lab flash
- whether the bench-only fix has been captured in tracked source

Treat a recipe or bbappend rename and every source-gate reference to it as one
atomic change. In particular, changing an exact append such as
`recipe_1.2.bbappend` to `recipe_1.%.bbappend` can build correctly while a
hard-coded validation path fails later. After the final filename is chosen,
run the repository's source invariants at the committed head. A standalone
partner layer should carry a fast GitHub-hosted source gate of its own; this
complements, and never replaces, the product repository's full existing-build
layer-adoption gate.

If the manifest adds or enables a Yocto layer, the separate
[layer-adoption gate](layer-adoption-gate.md) is mandatory. A successful build
of the new feature does not waive product-readiness proof for supported images.
Do not push the production/release manifest until the gate artifact exists and
passes. Repository CI must expose this as a required, non-bypassable status
check; an advisory report is not sufficient.

For a customer release, also confirm that `cra-controlled-build-binary-evidence`
is wired into the release job: artifact-derived SBOM, image/package manifest,
binary-register diff, licences and hashes must be retained. An unknown or
changed prebuilt blocks release review even when the image builds successfully.

## Exact-component preflight before remote CI

Foundries and the project owner image builds are too slow to be the first compiler. Before
dispatching either, run the cheapest BitBake task that consumes the changed
source using the **same manifest pins, MACHINE, DISTRO, kernel include tree and
overrides** as the remote build.

| Change | Required preflight |
|--------|--------------------|
| Board DTS / overlays | `bitbake lmp-device-tree -c compile` |
| Kernel DTS or patches | `bitbake virtual/kernel -c compile` or the narrower available kernel task |
| Kernel config fragments | `bitbake virtual/kernel -c kernel_configcheck` plus compile when practical |
| Recipe / bbappend / overrides | `bitbake -e <recipe>` and `bitbake <recipe> -c parse`/the smallest real task supported by that stack |
| Image package policy | `bitbake -e <image>` then the narrow owning recipe before the image |
| U-Boot / mfgtool | build the exact bootloader or mfgtool recipe before packaging the full image |

For DTS, `rg`, visual review, comparing duplicate copies, and compiling against
a convenient local kernel checkout are only preliminary checks. The gate must
invoke DTC through the actual Yocto recipe so preprocessing uses the release's
real include tree and catches missing labels, deleted endpoints, duplicate
nodes, and dangling phandles. When a repo carries production and standalone
copies of a board DTS, compile every shipped path or establish one generated
source of truth.

Make this gate part of CI before the full-image command, not an optional human
check. Stop on failure; do not start or continue the expensive build. Record
the manifest SHA, layer SHAs, MACHINE, DISTRO, command and result. After a
failure that this gate would have caught, add or tighten the gate before the
next full run.

When starting an asynchronous preflight, perform one immediate bounded startup
validation in the launch turn. Confirm BitBake has passed the wrapper,
environment, authentication and parse stages and entered the intended task.
Treat an early unit exit as a launch failure: inspect it once, correct it and
validate the corrected launch once. Hand observation to a scheduled heartbeat
only after the real compile is running; this startup gate is not a polling loop.

## Build scoping

Prefer the smallest build that answers the question:

- BSP / kernel / U-Boot / machine -> BSP pin only if possible
- Distro/image policy -> distro pin
- Container/app change -> container path, not a platform bump "for convenience"
- If GitHub CI or bench proof already answers the question, stop there unless
  the remaining uncertainty is specifically about the shipped image.

Ask before triggering CI:

1. Can existing artifacts prove this?
2. Is one layer pin enough?
3. Will this accidentally trigger container and platform builds together?
4. Can related fixes be batched into one run?
5. Did we measure the faster local/bench rung, and what uncertainty remains?

## Monitoring choice

Ask whether to:

- babysit and iterate, or
- stop and report on completion/failure

Use the actual project's provider terms and time constraints, not
private historic pricing assumptions. Ask about available time or
rounds only when it affects the next decision and is not already
specified. State slow-run expectations and consider a faster proof
route that genuinely answers the same unresolved question.

### fioctl authentication for monitors

- Let `fioctl` own authenticated session renewal. Before a direct Foundries API
  status read, run `fioctl login --refresh-access-token`, then use the renewed
  session without logging or exposing its contents. Do not bypass fioctl by
  replaying stale configuration values.
- An API `401` followed by fioctl `invalid_grant` means the saved session can no
  longer be renewed and requires a fresh interactive `fioctl login`. Merely
  having saved authentication state is not proof that it remains valid.
- A scheduled monitor gets one bounded status observation per heartbeat. An
  authentication refresh is preparation, not permission for multiple status
  reads. On refresh failure, make no status request, notify once, and stop that
  heartbeat.
- Prefer a small checked one-shot helper shared by the heartbeat and manual
  verification. It must suppress secrets, use a request timeout, identify the
  exact factory/target, and return distinct authentication and status errors.

## CI gate after hotpatch

Ask before dispatching another slow CI round:

1. Has the bench-proved fix been reflected in tracked source?
2. Is there still a question that only factory/OTA proof can answer?
3. Is this the smallest push/build path that answers it?
4. Are we about to wait on CI just because the bench pass felt good?
5. Is GitHub CI enough here, or do we truly need Foundries?

## ETA guidance

Distinguish container-only and full-platform work. Use current
project measurements and actual task/state evidence for estimates;
do not transfer private historical sample timings or invent a
universal duration. A slow run is not proof of failure; use the
agreed event/wait mechanism and bounded diagnostics when needed.

## Failure handling

A Foundries log is not clean while it contains an unexplained `ERROR:`. Never
hide, filter, relabel, suppress, or omit an error merely because BitBake carries
on to a later task or reports a different final failure. Read and report every
distinct error block in occurrence order, including task-initialisation,
provider-selection, archive/SBOM and later recipe failures. Treat the earliest
error as actionable evidence, not console noise.

Before retrying, either fix every known error or list each unresolved error and
state explicitly that the candidate remains knowingly broken. Do not use
provider preferences, `BBMASK`, QA suppression, log filters, or exception
handling simply to make the message disappear: each change must select one
technically correct owner while preserving the capabilities required by all
dependees. If a deliberately partial diagnostic build is still useful, obtain
the user's explicit choice and keep the outstanding errors visible.

A Foundries wrapper line such as `cmd seems hung, dumping diagnostic info to
archive/hung-*.txt` is a watchdog observation after a quiet command, not a
BitBake failure by itself. Use one bounded status/log read to identify the
active task; require a terminal run state or the task's own failure result
before restarting. Do not turn the model into a polling sensor. Long
kernel/module builds can complete normally after this warning.
When the run publishes artifacts, retain the diagnostic archive with the build
evidence if the duration was abnormal.

1. Identify the run from the manifest commit and CI URL. A failed Foundries run
   may never publish a TUF target, so `fioctl targets show <version>` returning
   `no Target found` is not evidence that the CI run never existed.
2. Read the failing platform job log end-to-end. Inventory every distinct
   `ERROR:` block rather than stopping at the final summary or first task that
   returns non-zero. Use the authenticated portal for unpublished runs;
   `fioctl targets` is a published-target interface.
3. If portal authentication is unavailable to the agent, ask the user for the
   first complete error block. Do not infer a recipe fix from target absence.
4. Form evidence-based hypotheses for the complete error inventory. Apply the
   smallest coherent fix set, then retain any still-unresolved errors in the
   handoff instead of silently narrowing the reported failure.
5. Re-run or ask whether to continue the babysit loop.
6. If a cheap exact-component preflight could have caught it, add that durable
   gate before dispatching another Foundries/the project owner build.

For any recipe source revision or version bump, force the licence task against
the exact candidate revision before accepting cached build evidence:

```bash
bitbake <recipe> -c populate_lic -f
```

An sstate hit can conceal a stale `LIC_FILES_CHKSUM`; Foundries' clean builder
will then fail at `do_populate_lic` even though a local image previously looked
green. Compute the new checksum from the exact pinned source file, keep the
declared SPDX licence under review, and rerun the forced task before repinning
the factory manifest.

When a dependency family is repinned together, enumerate every recipe whose
`SRCREV`, source branch, or version changed and force this task for each one.
Do not stop after correcting the first clean-builder failure: a cached sibling
can hide the same stale checksum and spend another remote build discovering it.

Do not stack speculative fixes without fresh evidence.

## Moving a factory branch between LmP releases

Treat an LmP upgrade as a **release-set migration**, not a handful of XML SHA
bumps. Foundries CI derives `LMP_VERSION` from the manifest branch's reachable
official LmP tags; the checked-out files and git ancestry must both agree.

1. Fetch the official `foundriesio/lmp-manifest` target tag and inspect it.
   Confirm `git merge-base --is-ancestor <tag> HEAD` after the migration and
   check `git describe --tags` reports the intended release.
2. Bring across the target release as a coherent set: `default.xml`,
   `lmp-base.xml`, `lmp-bsp.xml`, and `conf/` (especially
   `bblayers-base.inc` and `bblayers-bsp.inc`). Preserve and reapply only the
   factory manifest, `bblayers-factory.inc`, machine pins, and intentional
   local overlays.
3. Do **not** use a history-only `git merge -s ours <tag>` as the complete
   upgrade. It fixes tag ancestry while silently retaining old BBLAYERS and
   other release files. If used to repair ancestry, separately diff the tree
   against the official tag and reconcile every release-owned file.
4. Update each factory/subscriber layer's `LAYERSERIES_COMPAT_*` for the Yocto
   series used by the new LmP release. Retain the old series too when the same
   branch genuinely supports both (for example `kirkstone scarthgap`).
5. Check image dependencies against the target release's providers before CI.
   For `mdio-tools`, verify the pinned `meta-openembedded` contains the recipe
   and that its layer is in BBLAYERS; do not remove a required dev package just
   to make parsing pass.
6. Confirm the factory CI scripts tag the manifest ref being pushed. A valid
   manifest branch that is absent from `lmp.tagging` may push successfully but
   trigger no target.

Validate the first CI run in stages:

- log shows the intended exact `LMP_VERSION` and matching sstate-cache family
- `repo sync` fetches every directory named by generated BBLAYERS
- layer compatibility checks pass for the new Yocto series
- BitBake parsing resolves required providers such as `mdio-tools`
- only then wait for platform and mfgtool artifacts and call the build green

If CI reports missing layer directories immediately after an upgrade, compare
generated `conf/bblayers*.inc` with the target official tag before adding more
projects. Stale old-release BBLAYERS are often the cause.

## OTA target diagnostics (aktualizr-lite)

When a board is not running the target you expect, check *why* before rebuilding:

- **Confirm what it actually runs:** `grep IMAGE_VERSION /etc/os-release`; match the
  OSTree hash to the built target with `fioctl targets show <n> -f <factory>` and to
  the device DB. Do not assume an OTA landed.
- **"is a failing Target (aka known locally). Skipping its installation"** = the
  updater blacklisted that target after a failed attempt and will **not auto-retry**
  it. A newer target supersedes it; the same one is skipped forever until forced.
- **Install-abort vs boot-rollback** (read-only `sqlite3 /var/sota/sql.db`):
  `installed_versions.was_installed = 0` means it **never deployed/booted** (pull or
  install failed) — *not* a boot rollback. `was_installed = 1` + empty
  `device_installation_result` after a reboot points at a real boot failure/rollback.
  This distinction stops you blaming a code change for a boot failure that never
  happened.
- **Concurrent instances corrupt installs:** "Storage in /var/sota is already in use,
  running several instances concurrently may result in data corruption!" A manual
  `aktualizr-lite` run while the daemon is active can abort an in-flight install and
  leave the target blacklisted. Never run a second instance — `systemctl stop
  aktualizr-lite` first.
- **Force a blacklisted target:** stop the daemon, `aktualizr-lite update
  --update-name <version>`, then reboot. Require the actual board's verified rollback/recovery contract;
  the existence of a `bootlimit` setting alone does not make forcing
  a blacklisted target safe or grant authority to do so.

## Branch-based CI isolation (experiments / features)

The Foundries factory builds only what the **manifest pins** — a specific
branch/SHA of each layer. That pin *is* the isolation boundary, so use branches
to keep risky work off production instead of gating it inside shared machine
confs.

- **Production builds from its own branch/pin.** A layer's `main` (or the
  release branch) is what the production factory tracks. Anything on another
  branch cannot affect it until the manifest is repinned.
- **Experiment/feature = own git branch + own Foundries CI branch.** For a big
  change (e.g. moving a private board to a mainline `linux-fslc` kernel), do the work on a
  dedicated layer branch (`experiment/...`, `feature/...`) and point a **separate
  Foundries CI branch / factory target** at it. Then you can edit the *existing*
  machine conf directly on that branch — no need for a parallel machine variant
  or a build-time flag — because production (a different branch) never sees it.
- Keep the experiment's target tag distinct from the board's production tag.
  Publication is evidence, not permission for an automatic OTA; promotion
  remains an explicit board-test/release action.
- **This is why "which branch" is the first question**, not "how do I gate this
  in the conf". Isolation lives in git + the manifest pin, not in `:append`
  hackery.
- **Local kas dev** builds from whatever the submodule/layer has **checked out**,
  so switching the layer to the experiment branch is how you dev-build it
  locally; switching back restores production behaviour.
- Which branch a push builds depends on the factory's tracked refs: pushing to a
  **CI-tracked** branch triggers a factory build; a **non-CI** branch does not
  (see the redundant-build trap below for the SHA-pinned-layer interaction).

### Creating or renaming a buildable platform branch

Treat the manifest ref, CI watch configuration and published tag as separate
identifiers. A branch existing in `lmp-manifest.git` does not make it buildable:

- `ci-scripts.git` `master` must contain the exact manifest ref under both
  `lmp.tagging` and `lmp.ref_options`. Change both entries together so the new
  ref retains its machine and per-branch build parameters.
- The key is the watched ref; the nested `tag` is the publication/OTA tag. For
  example, `refs/heads/product-old: [{tag: product-new}]` still
  watches only the old `product-old` branch. A push to
  `product-new` is ignored until the key itself is renamed.
- Validate `factory-config.yml`, then push `ci-scripts/master` **before** the
  first manifest push. Foundries does not replay a manifest commit that arrived
  while its ref was untracked; after enabling the ref, push a new manifest
  commit (an intentional empty trigger commit is sufficient when its tree and
  pins must remain unchanged).
- A successful Git push is not proof that CI started. Prefer the server's
  `remote: CI job started: ...` response; otherwise perform one bounded API or
  portal check. Also reject trigger commits containing `[skip ci]` or
  `[ci skip]`.

The platform trigger name follows the watched manifest branch (normally
`platform-<branch>`), while the nested tag controls target publication. Keep
both product-specific when correcting a misleading generic name.

## Redundant-build trap (SHA-pinned layers)

If a layer is pinned by SHA in the manifest (e.g. `meta-subscriber-overrides` on
the selected lab factory), the LmP build always uses the **manifest-pinned** SHA. Pushing that layer to
its CI-tagged branch triggers a build on the **old** pin (redundant), and the manifest
bump triggers the real one — two CI runs. Push layer commits to a **non-CI branch**,
then do one manifest pin. See [network/audio bench methods](network-audio-bench.md) and the actual
private factory development-workflow owner.

## Related helpers

- Long CI babysit loops: `babysit`
- IMX95 / FRDM-specific flash and target details: `lmp-board-bringup`
- Actual board/factory build policy nuances: the qualified private project profile
- Actual project service history and archived watch notes stay with
  their private owner; no watcher or archived service is reactivated.
