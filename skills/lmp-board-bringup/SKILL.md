---
name: lmp-board-bringup
description: >-
  Foundries LmP bringup for new i.MX MACHINE work (95/93/8MM), mfgtool/uuu
  flash loops, and serial proof. Use for board bringup.
disable-model-invocation: true
metadata:
  agent-skills-exchange-dependencies: dependencies.json
---

# LmP board bringup


**Need-band:** freedom — LmP MACHINE bringup loop.  
Overlay on [embedded-engineer](../embedded-engineer/SKILL.md): bringup deltas
only. Pattern: `imx-uuu-family-not-interchangeable`.

## Defaults

- Template: `imx95-frdm-evk` pattern for the next board.
- bbappend / BSP machine files — never patch upstream layers for board work.
- Fastest proof matching the change (boot test / bootloader reflash / full rebuild).
- Prefer remote serial over `ser2net` as normal evidence.
- Edit canonical BSP DT (`recipes-bsp/device-tree/…`), not kernel symlink views.

## Intake

Board/`MACHINE` · phase (first CI / flash / eMMC / iteration) · lab type · CI budget.

## Bringup loop

```text
machine.conf → kernel/DT → u-boot/mfgtool → factory CI → flash
→ serial → persistent network → updater enrolment → OTA iterations
```

| Ref | Use |
|-----|-----|
| [bsp-checklist.md](bsp-checklist.md) | BSP completeness |
| [flash-loop.md](flash-loop.md) | Flash / serial iteration |
| [imx8mm-uuu-fastboot.md](imx8mm-uuu-fastboot.md) | the recorded i.MX8MM variant / 8MM only |
| [imx93-uuu-fastboot.md](imx93-uuu-fastboot.md) | the recorded i.MX93 board / 93 only |
| [imx95-pitfalls.md](imx95-pitfalls.md) | IMX95 WKS / SPL-FIT |

**SoC families are not interchangeable for USB flash** — open the matching note
for SDP PID + `mmcblkNboot*` before blank-boot/uuu.

## Fast iteration

- Reuse artifacts → no new target build.
- Bootloader-only → prefer bootloader reflash.
- New WIC/rootfs/mfgtool → usually new build.
- No SSH → serial/`ser2net` first; check UART consumers if silent.
- **Flash only until network + updater enrolment are proven.** After that,
  Linux/LmP iterations use Foundries OTA; see [flash-loop.md](flash-loop.md).
- Reflash an enrolled board only for recovery, bootloader/storage-layout work,
  or a fault that prevents the updater from booting or reaching its service.

## Core commands (imx95 helper)

```bash
./scripts/flash-imx95-foundries.sh prep|check|run|run-bootloader|boot-test TARGET
./scripts/flash-imx95-foundries.sh fb-cmd TARGET 'mmc part'
```

Use `boot-test` after flash — not `run TARGET --test` if avoiding another flash.

## Non-negotiables

- **Never** change a board’s Foundries **factory** without the principal's explicit, verified action-bound
  authorisation (cross-factory OTA bricks secure boot — see reference/incidents).
- Keep `uuu` + serial evidence + helper/`ser2net` endpoint.
- Do not assume remote SW1 automation; do not set `machines: []` as a debug hack.
- Family-specific flash quirks → the matching `imx*-uuu-fastboot.md` note.
- For Factory failures, consume the signed build event and make one bounded
  complete-log fetch. Extract the earliest meaningful BitBake `ERROR:` plus a
  nearby concrete diagnostic locally; never send the raw log or assume the
  final log tail contains the cause. See
  [CI log reduction dependency](dependency-notes.md#ci-log-reduction).
- Keep BitBake/Factory continuation disabled unless a deliberate diagnostic run
  needs multiple independent failures; normal CI should stop scheduling work at
  the first fatal task and publish the failure event promptly.

## Pointers

[reference.md](reference.md) · [embedded-engineer](../embedded-engineer/SKILL.md)
