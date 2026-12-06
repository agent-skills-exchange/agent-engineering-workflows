# Embedded product CI and release proof ladder

Use this when designing CI across local/self-hosted builders, Foundries,
OTA services and hardware-in-the-loop (HIL). Keep development feedback,
merge confidence and customer-release sign-off as separate proof classes.

## Product model

- A **machine** is a hardware target.
- A **profile** is a canonical product composition such as display, Flutter,
  Godot, Qt or Android container (currently Waydroid).
- A security profile such as DEV versus PROD is a product-defining dimension
  whenever it changes signing, debug access, credentials, secure boot/update,
  hardening or fuse/OTP state. Record it in the tuple; do not hide it behind a
  generic target number.
- A **tuple** fixes machine, distro, image, KAS/manifest inputs, profile and
  build variables. CI selects tuples, not vague board names.
- Give each tuple a stable ID that exposes the product-defining dimensions.
  For Android-container products this normally includes machine, Android
  release, memory profile and build variant, for example
  `<machine>-<android-release>-<memory-profile>-<variant>`.
- Name hardware-specific Foundries branches and build labels after the machine
  product, not a generic `host`. For example, use branch
  `product-screen` (reported by Foundries as
  `platform-product-screen`) for an `<machine>-screen` tuple. Preserve
  old names in evidence as historical identifiers; do not silently relabel
  completed runs.
- Lifecycle is `active-development`, `maintained` or `deprecated`.
  Active and maintained tuples are supported; deprecated definitions receive
  metadata validation and build only on explicit request.

Keep lifecycle/capabilities in a reviewed registry and expand canonical
profiles deterministically. A supported machine with the screen/display
capability must get the complete supported display-profile set plus its
mfgtool/recovery tuple where one exists. Keep Qt version-neutral in the product
contract. Allow an exception only as reviewed data with owner and rationale.

Reject duplicate IDs, missing configs, silent removal/redefinition of supported
tuples and lifecycle downgrades without explicit deprecation metadata. New
tuples must complete a candidate build; after protected-main success they gain
their first baseline.

## Three build lanes

### 1. Focused development

- Run global static/schema/layer checks, then only one explicit tuple.
- Select it with one validated `ci-tuple:<tuple-id>` PR label. Fail closed on
  zero, multiple or unknown labels when a material build is required.
- Prefer the smallest task that executes the change before a full tuple image.
- Superseded development runs may use `cancel-in-progress`.
- Resolve the actual approved focused runner from the private profile;
  do not infer availability, authority or performance from an example.

Never expand the development label into every tuple for that machine. Shared
machine or distro changes are still developed against one chosen tuple; the
full gate owns cross-product assurance.

Do not execute untrusted/fork PR code on persistent privileged self-hosted
runners. Restrict runner groups/repositories and trusted actors, minimise token
permissions and secrets, and prefer ephemeral isolation where possible. Never
use `pull_request_target` to check out and execute candidate code.

### 2. Product readiness

Run the complete active+maintained matrix only in the merge queue:

- Trigger GitHub Actions with `merge_group: {types: [checks_requested]}` and
  require its stable aggregate check on the protected branch.
- Test `GITHUB_SHA`, the synthetic merge-group commit. Resolve the immutable
  target baseline from the event; do not guess with `HEAD^`, because a group
  may contain multiple changes.
- Validate the candidate registry against the protected target baseline before
  expanding it. Candidate code cannot shrink its own gate.
- Shard every tuple independently with fail-fast disabled. Configure the merge
  queue's status timeout above evidenced worst-case queue+matrix duration.
- Keep development and merge-group concurrency separate. Do not let ordinary
  PR cancellation cancel a required merge-group check.
- Resolve the actual matrix runner from the private profile. Verify
  repository/group access, labels, storage/ownership and heavy-job
  locks before use. Routing/capacity changes need their real approved
  process; this source creates no runner or measurement programme.

The aggregate is **Product Readiness Gate**. Every supported tuple, comparison
and required CRA engineering-evidence check must succeed for the exact merge
group SHA.

### 3. Release and deployment sign-off

After internal readiness passes:

1. Foundries builds only the tuples actually included in the release. It is the
   current production build/OTA proof, not a duplicate of the whole matrix.
2. Generate release evidence from delivered artifacts: manifests, SBOM,
   hashes, provenance, licences, VEX and binary-risk-register conclusions.
3. HIL blocks customer release, not routine merge. Deploy the exact release
   artifact, then prove boot, relevant peripherals/runtime, update, interrupted
   update, rollback and recovery on representative supported hardware.
4. Run the project owner OTA as a non-blocking shadow lane on a lab cohort. Promote it to a
   release gate only by an explicit decision after repeated integrity,
   authentication, rollout, rollback, recovery, reporting and audit parity.

### DEV evidence versus the PROD cybersecurity gate

This is the default split for every current and future embedded machine. Record
the security profile independently for each machine; do not infer one machine's
DEV/PROD controls, equivalence or production transition from another's.

Use DEV builds for fast engineering work: static analysis, SBOM and dependency
coverage, vulnerability discovery, protocol/negative tests and controls proved
independent of the relaxed profile. Label every retained result with its exact
tuple and security profile.

Final cybersecurity sign-off uses the exact PROD artifacts and representative
PROD-configured hardware. Rerun any test affected by production signing,
credentials, debug lockdown, secure boot/update, rollback, provisioning,
runtime confinement or production-only configuration. A DEV result transfers
only when immutable inputs or a reviewed equivalence record prove the tested
control is identical. Never promote an unsigned/unlocked DEV artifact by
renaming it or by attaching PROD metadata.

### Production fuse and board checkout gate

Fuse/OTP programming is an irreversible production transition, not an ordinary
test setup step. Keep three board classes visibly distinct: unfused development
unit, authorised production-intent unit awaiting burn, and fused representative
production unit. A board checkout record must state the class, exact hardware
revision, non-identifying unit reference, intended PROD artifact/profile and
current public security state.

Before a burn:

- use the `embedded-engineer` two-MCQ P0 fuse rule for the exact board and exact
  action; never infer permission from a general build/test approval;
- read and retain the existing fuse state before proposing changes;
- review the SoC/revision-specific fuse map, public root/key identifiers,
  lifecycle/debug/rollback effects, fixture/power requirements and recovery
  limits with the production and security owners;
- bind the approved plan to the intended PROD artifact and controlled signing
  material without exposing private keys; and
- prevent development, loan, customer or ambiguous boards from entering the
  irreversible step.

After the real production step, retain privacy-safe evidence of fuse readback
and prove on representative hardware: authorised PROD boot/update acceptance,
wrong-key/tampered/rollback rejection as applicable, debug-lock behaviour,
provisioning and unique-credential state, normal recovery/update and traceable
production disposition. A successful pre-fuse checkout or DEV build is not a
substitute for this post-fuse cybersecurity gate.

Prefer build once and promote the identical artifact. If Foundries and the project owner
cannot consume the same representation, prove input/pin equivalence, record
both hashes and treat them as distinct artifacts requiring distinct HIL/OTA
evidence.

## Trusted baselines and caches

Successful protected-main jobs publish immutable, checksummed baseline bundles
per exact build-input identity and tuple. Include source/manifest/layer SHAs,
tuple definition, builder/container and capture-schema versions, artifact
hashes and comparison evidence. PR and merge-group jobs are read-only consumers.
An arbitrary "last green tuple" is not a baseline unless these inputs match.

Separate trust domains:

- protected jobs may publish baseline bundles and promoted cache mirrors;
- candidate jobs use protected download/sstate mirrors read-only and write only
  job-local caches;
- never share `TMPDIR` or live build trees;
- do not let candidate scripts overwrite protected baselines, signing material
  or release evidence.

Sstate/download reuse accelerates work but does not replace a successful real
candidate build. Retain an auditable cache-miss fallback: create the missing
baseline in a protected workflow, then rerun the consumer.

## HIL bank direction

Manual sign-off and future automation use the same evidence contract: board
identity, source/artifact hashes, deployment path, power-cycle/serial evidence,
tests and result. An automated bank additionally needs exclusive leases,
remote power, console and recovery transport, known-good restore, health checks
and quarantine so infrastructure faults are not reported as product failures.

Profile tests launch and exercise the relevant Flutter, Godot, Qt or Waydroid
runtime. Screen tests should use deterministic frame capture/camera evidence
where practical. Always prove OTA rollback and the recovery/mfgtool path for a
release that changes boot, storage, signing or update behaviour.

## Container CI bootstrap and runner discovery

Use the [canonical container-CI method](container-ci-bootstrap-and-runner-discovery.md).
Its complete bootstrap and runner-discovery text is retained there rather than
duplicated in this ladder.
