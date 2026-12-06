# Android AOSP CI reference

## Android shell and host compatibility

- Source `build/envsetup.sh`, then run `lunch` and `m`, with `set -u` disabled:
  LineageOS 20 helpers read optional variables such as `TOP` without defaults.
- If a legacy tool invokes `python`, use a workspace-local `python -> python3`
  shim rather than changing the system interpreter.
- Android 13's pinned Clang may need `libncurses.so.5`; on Debian 12 install
  `libncurses5` (and `libtinfo5`) instead of symlinking ABI 6.
- For the recorded Waydroid Mesa 26.1.8 build, preflight `meson >= 1.7`,
  `glslangValidator >= 12.2`, `bison`, `flex`, `mako`, and `pycparser`.
- Expose pinned `prebuilts/mesa-tools` through
  `prebuilts/build-tools/path/linux-x86`; apply the upstream patch idempotently
  after `repo sync` and verify `mesa_clc` and `vtn_bindgen2` exist.

## Self-hosted runner

- Obtain workspace paths, runner identity, access route and resource limits
  from the project's private host profile; do not infer them from examples.
- Soong graph generation can OOM before Ninja. Check RAM, container cap and
  runner state; size the actual workload rather than adopting a lab cap.
- An OOM can kill the Actions listener. Under existing authority, recover
  the actual runner service and verify reconnection.
- Use the approved host/container route with bounded connection timeouts.
  For a diagnosed suspect ControlMaster, `ControlMaster=no` and
  `ControlPath=none` select a fresh SSH connection, not weaker authentication.
- Prove progress from runner state, process CPU and memory/disk headroom—not
  GitHub's in-progress label. Use a bounded host observation; never scan a
  growing Ninja log with `wc -l`. This is not permission to start polling.
- Keep outputs owned by `runner`. Repair interrupted root-owned output before a
  rerun; do not put recursive source-cache ownership scans in service startup.

## Waydroid source compatibility

- Apply patches idempotently with forward and reverse checks against the lock.
- Lineage 20 needs only the narrow Mesa PATH, fractional-scale Wayland,
  `libsync`, dynamic `host` UID, and ordered Lineage SDK compatibility patches.
- Android 16 uses image APEX. Validate `sys.boot_completed=1`, platform service,
  graphical session, and bounded display proof—not merely LXC/Binder presence.
- Keep vendor images board-specific; i.MX8MM/Etnaviv cannot prove i.MX95/DPU.
- Keep the project's selected Android distribution and release mapping
  explicit. Treat NXP BSP or proprietary packages as gated vendor inputs,
  not a replacement Android OS.

Actual transport, storage layout, service names, measurements and recovery
commands remain in the project's private host profile. This source package
does not supply host access, installation, runner operations or build proof.
