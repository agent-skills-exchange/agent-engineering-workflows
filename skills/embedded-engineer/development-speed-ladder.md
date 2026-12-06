# Embedded Linux development-speed ladder

Use this for Foundries LmP / Yocto board development when full cloud images
are too slow for the inner development loop. Optimise edit-to-evidence time; keep factory CI as
the signed integration and OTA proof.

## Principle

### Build-host hard gate

The project's build-host policy prohibits Yocto builds/task execution
on the operator workstation because they obstruct the principal's
work. Use only the approved remote builders or Foundries; local
containers, recipe/dependency builds and setscene are not exceptions.
Lightweight source inspection may remain local.

Before every launch, distinguish the source/edit host, actual build executor and
target board; verify the executor's identity and current resource availability,
then match that executor to the signed grant's allowed execution hosts. Missing,
unknown or mismatched location must fail closed. An unavailable remote builder
is a blocker, never permission to build locally. Do not reuse an old local-build
grant to defeat the principal's later restriction. See the
[required execution-location authority](dependency-notes.md#execution-location-and-release-policy).

Choose the lowest rung that executes the changed code. Record source SHA,
running image/kernel identity, transferred artefact hash, command, result and
elapsed time. A bench pass is labelled `hot-fix session`; it is never silently
promoted to shipped proof.

```text
userspace/rootfs → module → kernel + DTB → bootloader → factory image / OTA
 focused task       module     reboot proof    recovery risk   integration
```

Escalate one rung only when the current rung cannot answer the question.

## CI feedback split

Do not make a full supported-product matrix the development loop. For a
material PR, run global source/schema/layer checks and one exact tuple selected
by a validated `ci-tuple:<tuple-id>` label. Superseded development runs may be
cancelled. Use the repository's complete active+maintained matrix only at its
deliberate product-readiness/merge-queue boundary; see
[ci-release-proof-ladder.md](ci-release-proof-ladder.md).

Use the actual private profile's focused and matrix runner routes,
workspaces, ownership and existing heavy-job lock. Verify exact
executor coverage before launch. Named host routes and historical
measurements are private, not new-host defaults. Change routing only
through the approved process and evidence for the actual workload.

## 1. Userspace and main filesystem

- Container/application code: rebuild or copy only that application; restart
  only its service/container. Prefer Compose Apps for product applications so
  they remain detached from the OS image.
- For recipe-owned userspace, prefer the standard Yocto loop when the target is
  reachable: `devtool modify` → `devtool build <recipe>` → `devtool
  deploy-target <recipe> <target>`. Use `devtool undeploy-target` to restore.
  This bypasses package management and assumes runtime dependencies already
  exist, so do not mix it casually with target-side package installs.
- Host daemon/config: stage under `/var/lib/<feature>` and use a narrow systemd
  drop-in under `/etc`; keep a removal/restore command.
- Immutable `/usr`: prefer `ostree admin unlock` for reboot-discarded tests.
  Use `ostree admin unlock --hotfix` only for a deliberate persistent overlay;
  it creates a rollback deployment. Inventory the overlay and reproduce it in
  the Yocto recipe immediately after proof.
- For sustained low-level work, use an approved-builder `lmp-base` development
  image: writable rootfs, no OSTree/OTA, separate kernel and DTB files.

Gate: service starts, focused functional test passes, logs are bounded, and
the board-only delta is listed. Do not overwrite libraries used by SSH,
updater, init or storage without a console and rollback path.

## 2. Loadable kernel module

- First confirm the driver is actually `=m`; built-ins require the kernel rung.
- Build against the exact manifest-selected kernel source, `.config`,
  `Module.symvers`, compiler and `uname -r`. Never use `insmod -f` to hide ABI
  or vermagic mismatch.
- Copy the `.ko` to `/tmp`, record its SHA and `modinfo`, unload the old module
  only if it is not carrying rootfs, console, storage or the active network
  path, then `insmod`/`modprobe` and run the focused hardware test.
- Check module-signature enforcement and symbol namespaces before assuming an
  unsigned out-of-tree module can load. Record kernel taint.
- Persist under `/var/lib/<feature>/modules/<uname-r>/` plus a controlled
  service only for a bench hotpatch; bake it into the recipe for integration.

Gate: unload/reload is safe and repeatable, `dmesg` has no new warnings/oops,
module identity matches the running kernel, and rollback reloads known-good.

## 3. Kernel and device tree

- Reuse one approved-remote Foundries SDK/container build tree with persistent downloads,
  sstate, ccache and hash equivalence. Build the smallest exact target:
  `lmp-device-tree` for standalone DTS, then `virtual/kernel`; do not build the
  image.
- Prefer Yocto's `devtool modify virtual/kernel` workflow for iterative kernel
  source/config work, then finish the proved changes back into the owning layer.
- Prefer `lmp-base` while iterating: Foundries deliberately exposes `Image` and
  DTBs as replaceable boot files. Copy to alternate filenames/slot, retain the
  known-good files and select the test artefacts for one boot.
- Keep kernel, modules and DTB from one build identity. Treat DTB as its own
  artefact but escalate with the kernel when it changes binding/driver state.
- `kexec` may shorten a kernel-only reboot when enabled, but it does not test
  SPL/U-Boot, firmware reset, secure boot, early hardware reset or a cold boot;
  never use it as final BSP proof.
- Signed FIT/secure-boot production paths require correctly signed artefacts;
  do not weaken verification to gain speed. Use the explicit development boot
  path instead.

Gate: serial console captured, exact kernel/DTB hashes recorded, focused test
passes, and a power-on/cold boot is completed before integration sign-off.

## 4. Bootloader / SPL / firmware

- Build only the exact U-Boot/mfgtool recipe with the manifest-selected source.
- Prefer RAM/USB recovery loading (`uuu`/SDP where supported) before writing
  eMMC boot areas. If persistent testing is needed, use an alternate boot file,
  slot or explicit one-boot environment with bootcount/rollback.
- Before any write, prove board identity, UART, recovery USB enumeration,
  known-good artefact and restore command. Never experiment first on the sole
  bootable copy.
- SPL, DDR training, OP-TEE, secure firmware and boot-container changes require
  real power-on reset evidence; kernel reboot or `kexec` cannot prove them.

Gate: recovery exercised, cold-boot log captured, rollback tested, then bake.

## 5. Factory CI / OTA trust proof

Trigger one build when a logical batch is source-captured and the remaining
question is image composition, signing, reproducibility, update, rollback or
production boot. Run exact-component preflights first. Record manifest/layer
SHAs and compare the OTA result with the hot-fix session; remove every bench
override before declaring `OTA-only pass`.

Foundries builds only actual release tuples after internal product readiness.
HIL blocks customer release against the exact release artifact. Qualify the project owner
OTA initially as a non-blocking lab shadow; promote it only after explicit
integrity, update, rollback, recovery and audit parity sign-off.

## Requested improvement measurements

When the principal requests workflow measurement, compare matched
edit-to-evidence time, failures/recovery and bench-versus-deployment
disagreements. Prefer existing unchanged evidence and the smallest
useful approved helper. This is not a request for autonomous
benchmarking, repeated accounting or recurring reflection. A slow
or failed rung is not a reason to default every edit to an image.

## Authoritative basis

- Foundries developer workflow (local builds and `lmp-base`):
  https://docs.foundries.io/96/user-guide/developer-workflow/developer-workflow.html
- Foundries local SDK/container build:
  https://docs.foundries.io/95/user-guide/lmp-customization/linux-building.html
- Foundries LmP distro differences and replaceable kernel/DTBs:
  https://docs.foundries.io/latest/reference-manual/linux/linux-distro.html
- Foundries U-Boot environment/boot script:
  https://docs.foundries.io/95/porting-guide/pg-spl-uboot-env.html
- OSTree development and persistent hotfix overlays:
  https://ostreedev.github.io/ostree/man/ostree-admin-unlock.html
- Linux kernel build/install guidance:
  https://docs.kernel.org/admin-guide/README.html
- Yocto `devtool` build/deploy/undeploy development workflow:
  https://docs.yoctoproject.org/5.0.12/sdk-manual/extensible.html
- Yocto kernel development workflow:
  https://docs.yoctoproject.org/dev/kernel-dev/intro.html
