# LmP board bringup — BSP checklist

Use this when adding a new `MACHINE` or checking bringup completeness.

## New machine checklist

| # | Area | Path / action |
|---|------|---------------|
| 1 | Machine conf | `<project-bsp-layer>/conf/machine/<MACHINE>.conf` |
| 2 | imx-boot / parent | `recipes-bsp/imx-boot/imx-boot_%.bbappend` and parent `IMXBOOT_TARGETS` |
| 3 | Kernel + DTB | `recipes-kernel/linux/linux-lmp-fslc-imx_%.bbappend` |
| 4 | `lmp-device-tree` | board DTS; include `bootloader { compatible = "lmp,bootloader"; }` for mfgtool fitImage |
| 5 | `u-boot-fio` | board config dir with DTB/env/boot config |
| 6 | `u-boot-fio-mfgtool` | fastboot / SDP path, shared with production where possible |
| 7 | `u-boot-ostree-scr-fit` | board `boot.cmd`, correct MMC dev / VFAT / `BOOT.ITB` handling |
| 8 | WIC | board-specific WKS if layout differs |
| 9 | `mfgtool-files` | board `full_image.uuu.in`, correct flash device/layout |
| 10 | Factory CI | `factory-config.yml`, scoped to the right branch/machine |
| 11 | Optional kas | local validation YAMLs |
| 12 | Display + CTP contract | Record LCD native mode separately from CTP native min/max; verify zero corner, inversion/swap and raw edge coverage before setting generic touchscreen DTS properties |
| 13 | Supply-chain evidence | Artifact-derived SBOM plus reviewed binary risk register; record firmware purpose, hash, licence, support route, risks and mitigations |

## Display and CTP gate

For a board with a capacitive touchscreen, do not derive
`touchscreen-size-x/y` from the LCD mode. CTP coordinates are the controller's
stable native coordinate space and may use a different numerical resolution.

Before the first production image:

1. Obtain the CTP native minima/maxima from primary module/controller evidence
   or bounded raw traces at all four physical corners.
2. Confirm the physical zero corner, X/Y direction and whether the mounted
   module requires `touchscreen-inverted-x`, `touchscreen-inverted-y`, or
   `touchscreen-swapped-x-y`.
3. Check how the selected kernel driver establishes its default input range and
   how generic touchscreen properties alter it; omit redundant size overrides.
4. Validate the kernel-declared range with `evtest`, then verify corners,
   centre, edges, strokes and multiple contacts through the production
   compositor.
5. Remove diagnostic libinput/udev matrices before acceptance. A pre-calibrated
   CTP must use one fixed BSP profile, not per-screen application/compositor
   calibration.

## Mandatory pre-build gate

Before a Foundries or project image build, sync the exact intended manifest and
run `bitbake lmp-device-tree -c compile` for the selected `MACHINE`/`DISTRO`.
This is required after any board DTS, include, kernel-DTS, or device-tree recipe
change. It must compile through Yocto's actual preprocessor/include paths; a
text diff or a DTC run against another kernel checkout does not satisfy it.

For changes outside DTS, use the same rule: build the smallest owning recipe
or task first, then allow the long image build only after that gate passes.

## Naming pattern

Mirror board-specific paths consistently:

- `u-boot-fio/<MACHINE>/`
- `mfgtool-files/<MACHINE>/`
- `u-boot-ostree-scr-fit/<MACHINE>/`

## CI notes

- Prefer BSP-only manifest pins when possible.
- Do not use `machines: []` as a shortcut for mfgtools-only behavior.
- Keep the active board scoped tightly so other machines do not get dragged into
  the same CI wave.

## Related refs

- Iteration loop: [flash-loop.md](flash-loop.md)
- IMX95 caveats: [imx95-pitfalls.md](imx95-pitfalls.md)
- Shared repo policy: [embedded-engineer repo policy](../embedded-engineer/repo-policy.md)
