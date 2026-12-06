# Embedded engineering dependencies — runtime not qualified

All twenty-one original guidance documents have been reviewed/extracted: the router,
README, repo policy, Foundries CI, flash endurance, container CI bootstrap,
hotpatching, remote debugging, memory analysis, retained RTT/capacity proof,
rootfs provenance, session tuning, stack safety, workflow templates, development
speed, CI/release proof, layer adoption, reference, firmware-update validation,
GitHub CI and hardware document reading. The scanner baseline is
retained only as private historical evidence, never exported or activated.
General display/PMU commissioning lessons from a separate private lab owner are
merged into [display-pmu-bench.md](display-pmu-bench.md). Its product identity,
service/host routes, credentials, actual GPIOs, measured results, targets and
historical scanner baseline remain private. No extra board-specific public
skill or runtime/capture implementation is created.
The router's real local references are retained;
this package is not publishable or operationally qualified until the actual
collection validation, scan, review and delivery gates are met.

The mandatory private project profile supplies actual source/manifest/toolchain
locks, stack and board identity, workspace/runner ownership and layout, SDKs,
compiler/build dependencies, approved remote build hosts, signing/compliance
policy, bench/transport/flash/update tools, credentials and recovery. No host,
factory, customer, project record or account access is supplied by these docs.

West, KAS and BitBake are external stack-dependent tools, not bundled code or
an exhaustive installer. Their actual full runtime/version/platform contracts
belong to the selected reviewed source lock. Running builds requires live
authority on the approved remote host; operator-workstation builds and local
containers are not a fallback. No builds, firmware, jobs or provider calls run
from this package's tests. Source publication does not adopt a release policy.

## Debugging and analysis tools

LinkServer/MCU-Link, ELF binutils and any optional SEGGER/SystemView/RTT or stack
report tooling require their own reviewed versions/licences and actual target/
toolchain configuration. They are external tools, not vendored implementations.
The vendor homepage is a provenance pointer, not a pinned installer. Actual
probe serials, USB hub topology, serial owners, power controls and helper scripts
remain in the qualified private profile. Resolve exact device ownership before
using them; never transfer a saved serial or ganged-hub reset command.

Use the existing image/ELF/map and matched runtime receipts for read-only analysis.
Do not rebuild, reset, change counters or allocate to exhaustion merely to make
an inventory. Instrumentation and debugger activity require actual device scope;
memory dumps can contain secrets. A static call graph or low sampled stack peak
is not worst-path proof. Preserve overflow guards, fault evidence, protected
flash/security state and supported update paths.

OSTree unlock/hotfix and systemd/container overrides are described development
mechanisms, not authorised security-posture changes. Any relaxation of a control
needs its specific review/approval; source availability does not waive it. Keep
explicit undo/source parity and the real clean OTA/deployment acceptance path.

## Development bench policy

Use the separately qualified poka-yoke/working-practices owner for the complete
development-test procedure. Identify a designated development board once,
establish a known baseline, run finite related tests, preserve exact-image and
measured results, then reprogram when needed. Do not demand production rollback
or old-image preservation for ordinary designated development-device work.
Keep production/customer preservation and final rollout acceptance separate.

Choose relevant static/fixture/simulation/bench/CI/deployment proof to answer the
actual question, not a rigid sequence. Establish the smallest real path before
fan-out, switching, recovery or long runs. Loading guidance is not device
designation or authority. Irreversible key/fuse/security changes retain their
separate gates; confirmations/MCQs are not hardware-backed authority proof.

## Execution location and release policy

The actual private project policy supplies approved build executors, focused/
matrix routing, product registry, supported capability/profile set, lifecycle,
signing, merge-queue/readiness and production release/HIL/OTA requirements. Public
examples do not register runners, enable queues, impose another project's toolkit
set or activate alternate OTA. Never transfer a development waiver, old grant,
local-build example or familiar host name across execution-location boundaries.

Preserve all supported baseline tuples; a candidate must not weaken its own
comparison. Require real builds of the full retained supported matrix at the
deliberate readiness boundary, distinct from focused development. Test exact
production artifacts on representative production-configured hardware for final
affected cybersecurity proof; unreviewed DEV-to-PROD relabelling is not promotion.
Irreversible fuse steps retain exact-action authority, the existing confirmation
gates and pre/post-transition evidence. Reading these instructions grants none.

Actionlint is an external tool for changes to GitHub workflows. A YAML parser
does not validate Actions expression contexts. No workflow in this source slice
was changed or executed; its inherited packaging workflow remains separate from
any product's full-image/HIL gate. No benchmark or recurring measurement programme
is started by the development-ladder guidance.

Historical action major/runtime/runner-version claims are not verified current
facts. Check upstream metadata and release notes for the exact selected action
before use. Pin approved container images before execution; do not infer trust
from an upstream-looking registry name. Untrusted PR code, host mounts, Docker
sockets, credentials and writable caches need the actual runner isolation and
trust policy. Separate caches by trust boundary; an untrusted job must not seed
a trusted release cache. These documents do not deploy those controls.

The private project policy supplies resource warning/stop thresholds and complete
version-independent update/deployment procedures. Keep actual signed manifests,
target binding, supported older-peer paths, negative tests, wire fixtures, stack
budgets, staging/boot/confirmation/health/transport evidence and recovery gates.
No portable threshold, private lab baseline or historical action version is
silently adopted as a new project's acceptance criterion.

## Task-scoped external guidance

Resolve optional roles through the actual qualified package/private profile at
the phase that needs them, not old laptop/category paths:

- Working practices: poka-yoke, collaboration/worktree workflow and actual
  approval/communication procedure. Preserve their complete controls.
- Diagnostics: the canonical log-analysis owner for bounded complete evidence.
- Host operations: lab-board-ssh and enrolled update-host integration; actual
  credentials, aliases, signer controls and endpoint bindings remain private.
- Standards/open-source reuse and embedded post-quantum guidance: separately
  qualified optional sources, not copied from unmapped concurrent additions.
- Regulatory/compliance and project-specific specialist guidance: private owners;
  no private legal rules or project knowledge are exported into this collection.

Their runtime/source pin qualification is not supplied by this manifest. If the
needed qualified owner is unavailable, stop that affected operation; never infer
rights or invent an implementation. Actual board-specific tasks additionally
need the named engineering skills and their complete helper/reference closure.

Required persistent security state cannot be removed for endurance reasons
without the principal's specific verified approval. Fuse/OTP/HAB/RPMB/SE05x and
production security transitions retain their full existing gates. No default
factory permission, archived service reactivation or automatic monitoring follows
from generic CI/workspace examples.
