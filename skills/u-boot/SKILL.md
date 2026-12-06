---
name: u-boot
description: Diagnose and change U-Boot boot flow, environment, FIT/SPL images, eMMC boot layouts, and Foundries LmP boot-firmware OTA on embedded Linux targets.
disable-model-invocation: true
metadata:
  agent-skills-exchange-dependencies: dependencies.json
---

# U-Boot

**Need-band:** freedom — change boot flow without bricking from guesswork.

Use this skill for U-Boot configuration, boot scripts, `fw_printenv` /
`fw_setenv`, SPL/FIT composition, redundant boot firmware, early display, and
boot-firmware OTA. Use a board or transport skill alongside it when accessing
physical hardware.

## Establish the actual boot chain

Do not infer the running bootloader from the root filesystem alone. Correlate:

- the running identity, preferably `/proc/device-tree/chosen/u-boot,version`;
- the packaged `imx-boot`, `u-boot.itb`, `boot.itb`, and firmware metadata;
- `bootcmd`, `preboot`, device/partition variables, and update flags from
  `fw_printenv`;
- the physical storage surface used at each stage: raw eMMC boot area,
  redundant secondary area, FAT boot partition, or OSTree deployment.

An OSTree update, boot-firmware update, and FAT-partition update are separate
operations. Prove which one owns a missing artifact before changing version
numbers or forcing a flash.

## Work safely with the environment

Start read-only with `fw_printenv`. Confirm `/etc/fw_env.config`, the selected
device, offset, size, and redundancy before using `fw_setenv`.

Before a mutation, record the exact old values and identify a recovery route
(Linux `fw_setenv`, serial console, recovery media, mfgtool/UUU, or redundant
boot path). Never erase the environment or replace `bootcmd` speculatively.

Prefer a reversible `preboot` diagnostic when the normal `bootcmd` must remain
untouched. A useful diagnostic:

1. records a short status marker such as `started`;
2. performs one bounded load/display/verification operation;
3. records the exact terminal state, such as `loaded`, `displayed`,
   `load-failed`, or `display-failed`;
4. boots normally;
5. is removed after the next Linux boot.

Avoid repeated `saveenv` writes. Quote U-Boot variable expansion so `${...}` is
expanded by U-Boot, not by the host shell.

For a reversible Foundries signed-FIT test or one-shot kernel-argument
isolation, read [references/one-shot-testing.md](references/one-shot-testing.md).
Use these hotpatches to identify the eventual source/driver fix; do not ship
diagnostic blacklists or ignore arguments as product configuration.

## Foundries LmP boot-firmware OTA

`LMP_BOOT_FIRMWARE_VERSION:<machine>` marks a new boot-firmware payload. Before
incrementing or overriding it, compare the deployed
`/usr/lib/firmware/version.txt`, the U-Boot environment's
`bootfirmware_version`, and the running U-Boot identity. Treat the version as
opaque: current releases may generate content-derived values.

For every deployable change to SPL, U-Boot proper, its configuration or DT,
the boot script, or another file in the boot-firmware payload, advance
`LMP_BOOT_FIRMWARE_VERSION:<machine>` in the same BSP revision before moving the
manifest pin or triggering factory CI. An OSTree target can contain freshly
built `imx-boot` and `u-boot.itb` files while firmwared skips installing them
because the marker is unchanged; a successful rootfs update therefore does not
prove that the new bootloader is running.

After deployment and reboot, verify all three surfaces: the packaged
`/usr/lib/firmware/version.txt`, persistent `fw_printenv
bootfirmware_version`, and an active-runtime property or behaviour introduced
by the change. If the live marker did not advance, diagnose boot-firmware
rollout before debugging the new bootloader code.

Only enable a boot-firmware rollout after proving the board-specific update
contract:

- primary and secondary offsets match the eMMC layout;
- the Secondary Image Table and runtime secondary-boot support exist where
  required;
- SPL, U-Boot FIT, boot script, signing keys, and recovery path are aligned;
- warm reset and rollback/confirmation behaviour are proven;
- the update payload actually contains the changed artifact.

Do not bump the version to solve a missing FAT file: package that file into an
OTA-managed surface or provide a separately atomic boot-partition updater.

For current semantics, verify against the official Foundries documentation:
<https://docs.foundries.io/latest/reference-manual/security/boot-software-updates-imx.html>.

## Early display and splash diagnosis

Read [references/early-display.md](references/early-display.md) for staged
coordinate ownership, asymmetric test images, atomic boot-partition hotpatches,
and NXP i.MX framebuffer/scanout handoff diagnosis.

## Evidence before handoff

Capture the running version, relevant environment values, artifact hashes,
partition contents, command/result markers, and cold/warm reboot observations.
Do not claim a bootloader fix from compilation or rootfs deployment alone.

## Non-negotiables

- Correlate running U-Boot identity with packaged images and env — never infer from rootfs alone.
- Prefer the smallest safe change; verify on hardware/logs before claiming fixed.
- Do not burn fuses/OTP without the P0 fuse gate.
- Use a board/transport skill alongside when accessing physical hardware.
