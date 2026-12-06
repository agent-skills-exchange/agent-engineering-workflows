# Yocto layer-adoption gate

Read this before adding, enabling, replacing, or materially repinning a Yocto
layer. A layer is executable configuration: adding it to `BBLAYERS` can change
unrelated recipes and images even when none of its advertised packages are
selected.

## Blocking rule

Do not advance the product/factory manifest until both the audit and
product-readiness matrix pass. Fail the gate on any unexplained delta. An
intended delta is acceptable only when it is documented, narrowly scoped by
machine/distro/recipe override, and covered by a matching proof.

Keep this expensive proof out of the edit loop. Development CI runs global
static checks and one explicit tuple; the full active+maintained matrix runs at
the deliberate product-readiness boundary. For the project's lifecycle, runner,
merge-queue, baseline, Foundries, OTA and HIL contract, read
[ci-release-proof-ladder.md](ci-release-proof-ladder.md).

The full matrix contains every supported machine, distro, image and product
profile tuple. Always include bootloader, kernel/DT, factory image, and
mfgtool/recovery initramfs tuples where they exist. Test a new tuple too, but
never substitute it for the supported matrix. Deprecated machines retain
reviewed metadata but build only on explicit request.

Use a capability registry plus canonical profile definitions rather than a
hand-maintained accidental Cartesian product. Every supported screen-capable
machine must expand to its full reviewed supported profile set (for example
display, Flutter, Godot, version-neutral Qt or Android/Waydroid), unless
a reviewed exception records an owner and rationale. The actual
private product policy defines the supported set; this source does
not silently add or remove a product capability.

## Static audit

Inspect the candidate layer before enabling it:

- `conf/layer.conf`: unscoped `IMAGE_INSTALL`, `CORE_IMAGE_*`,
  `MACHINE_*`, `DISTRO_FEATURES`, `PACKAGECONFIG`, `INHERIT`, `BBMASK`,
  `PREFERRED_PROVIDER`, `PREFERRED_VERSION`, SDK/task additions, `BBPATH`,
  `BBFILES`, priorities, dynamic layers, and anonymous Python/event handlers;
- every `.bbappend`, including wildcard versions, its target recipe/provider,
  and whether it becomes dangling in any supported release;
- `LAYERSERIES_COMPAT`, recipe `PV`/`DEFAULT_PREFERENCE`, provider collisions,
  version assumptions, and dependencies on a vendor distro or machine include;
- patches or classes that alter shared recipes, image construction, signing,
  packaging, rootfs, SDK, kernel, U-Boot, or initramfs behavior.

Treat a global append from `layer.conf` as a defect until proven intentional.
Move product selection to a packagegroup/image or add the narrowest valid
override. Do not hide contamination by raising image-size limits, masking all
appends, or disabling BitBake's dangling-append check.

Parse the candidate layer in its own exact-pinned integration KAS stack before
testing a product consumer. An exact patch-version append such as
`foo_2.16.1.bbappend` is a contract with that provider revision: if the pinned
provider advances to `2.16.2`, the standalone parse must fail before CI or
manifest promotion. When the append is genuinely compatible across patch
releases, use the narrowest justified wildcard (for example `foo_2.%.bbappend`)
and keep its functional change machine/distro scoped. Do not add a redundant
provider layer or set `BB_DANGLINGAPPENDS_WARNONLY` to make the parse green.

## Baseline-comparison evidence

Use the exact old and proposed manifests. For every existing tuple, retain and
compare:

1. `bitbake-layers show-layers`, `show-recipes`, and `show-appends`;
2. parse output and all warnings, especially missing preferred versions,
   skipped providers, dangling appends, compatibility, and overrides;
3. `bitbake -e` values and provenance for image/package variables, provider and
   version preferences, features, signing, kernel and bootloader selection;
4. `bitbake -g <image>` package/task graph outputs (or an equivalent
   deterministic graph) and the resolved providers/PVs;
5. the smallest real compile/package task for changed consumers, followed by a
   complete build of every supported pre-existing image tuple before merge.

At minimum, compare `IMAGE_INSTALL`, `CORE_IMAGE_BASE_INSTALL`,
`CORE_IMAGE_EXTRA_INSTALL`, `PACKAGE_INSTALL`, `IMAGE_FEATURES`,
`DISTRO_FEATURES`, `MACHINE_FEATURES`, `PREFERRED_PROVIDER_*`,
`PREFERRED_VERSION_*`, `INITRAMFS_MAXSIZE`, image filesystem/layout variables,
and selected kernel/U-Boot/OP-TEE recipes.

For image graphs, classify every added or removed package. Development and
static-library packages in a runtime or recovery image are presumed accidental.
Record rootfs/initramfs size before and after; size growth without an explained
package delta fails the gate.

## Runner resource safety

Do not attach the gate's runner label merely because a host is idle. Before
registration, verify repository/organisation scope, privileged-container
support, free disk, and other heavy jobs. A runner scoped to another repository
or organisation cannot serve the gate and must not be repurposed silently.

Treat baseline evidence and caches as trust boundaries. Successful protected
main jobs publish immutable checksummed baseline bundles; candidate jobs consume
them read-only. Do not let PR-controlled code write protected baselines or the
promoted sstate/download mirrors used by release jobs. Candidate jobs may write
job-local caches. Baseline and candidate never share `TMPDIR` or build trees.

Point the KAS overlay at the cache paths actually restored, enforce a
conservative free-space preflight and BitBake `BB_DISKMON_DIRS`, then remove the
completed job-owned build tree. Preserve caches until post-job actions finish.
Cleanup must resolve and allowlist exact paths; do not recursively delete a
broad workspace or remove the checkout before checkout post-actions.

## Pass criteria

The gate passes only when:

- every pre-existing tuple parses with no new warnings or errors;
- no pre-existing tuple changes providers, preferred versions, bbappend set,
  image packages, task graph, signing policy, or layout except reviewed,
  scoped changes;
- all intended consumers pass their smallest real build task;
- every pre-existing image tuple completes from the proposed manifest on
  the approved controlled remote builder; a parse-only,
  graph-only, or new-machine-only result can never satisfy this condition;
- mfgtool/recovery remains boot-size-safe and contains no product-only payload;
- the manifest records exact layer SHAs and the audit artifact records the old
  and new manifest SHAs, commands, deltas, allowlist rationale, and results.

Automate this comparison in repository CI ahead of the full image job. The
comparison command must return non-zero for an unallowlisted delta so the gate
cannot degrade into an advisory report.

Validate every changed GitHub Actions workflow with `actionlint` before push.
A generic YAML parser cannot detect expression-context errors such as using
`runner.temp` in job-level `env`; GitHub rejects those workflows before creating
any jobs, which makes the required gate disappear rather than fail usefully.

Run the full comparison matrix as the required **Product Readiness Gate** on the
GitHub merge queue's synthetic commit. The workflow must handle
`merge_group`/`checks_requested`, and its timeout must exceed measured
queue+matrix duration. Keep its concurrency separate from cancellable
development runs. Do not merge or repin a release manifest when the required
gate is absent, skipped, cancelled, allowed to fail, or green only because a
tuple was filtered out.

Keep lifecycle, machine capabilities and canonical profiles in reviewed
repository data, not an ephemeral CI command line. A lifecycle transition to
deprecated needs explicit reviewed metadata; it must not masquerade as tuple
deletion.

The candidate change must not be able to weaken its own comparison matrix.
Before expanding the registry, validate its schema, unique IDs, lifecycle
transitions, capability/profile completeness and referenced KAS configs, then
compare it with the immutable target baseline. Every supported baseline tuple
must still exist with the same effective machine, distro, image, profile and
variables; additions are allowed, but removal or redefinition fails before any
builds are scheduled. Regression-test this preservation logic.

## Failure response

Find the assignment provenance in `bitbake -e` rather than guessing from the
package name. Correct the owner layer with a packagegroup/image-level selection
or narrow override. Re-run the full existing tuple matrix after the fix. If a
failure escaped this gate, extend the compared variables or graph checks before
the next remote build.

Historical example: enabling NXP's OTBR layer appended Boost development/static
packages and the OTBR packagegroup globally from `conf/layer.conf`, inflating an
unrelated i.MX95 manufacturing initramfs from a small recovery image to about
1 GiB. The correct response is to prevent product packages entering mfgtool,
not to increase `INITRAMFS_MAXSIZE`.
