---
name: bsp-screen-support
description: Reusable embedded Linux display-panel profiles, rotation defaults, DSI bring-up, and screen reference validation.
disable-model-invocation: true
metadata:
  agent-skills-exchange-dependencies: dependencies.json
---

# BSP screen support

**Need-band:** freedom — make a proven display configuration reusable across products.

Use with [embedded-engineer](../embedded-engineer/SKILL.md). For LmP build,
flash, onboarding, and OTA mechanics also use
[lmp-board-bringup](../lmp-board-bringup/SKILL.md).

## Outcome

Represent a display module as a named panel profile, selected by a machine,
rather than scattering timings and init bytes through board-specific patches.
Keep physical mounting orientation separate from the panel's native scan.

## Model

```text
panel profile -> compatible/driver descriptor -> timing + DSI + init + power
machine       -> selects profile          -> mounting + console rotation
product UI    -> consumes DRM orientation -> compositor + touch transform
```

The machine profile also declares connector policy (for example fixed MIPI or
EDID-driven HDMI), preferred/native mode and splash derivative. Keep those
transport facts out of the common branded renderer so a proven boot experience
can move from an evaluation-board HDMI output to a custom MIPI product by
changing the profile and display pipeline, not the product policy.

Assume the normal product endpoint is a fullscreen Godot, Qt or Flutter kiosk.
Keep panel and mounting policy below the application so every toolkit can take
over the same logical output without private rotation, modeset or splash
workarounds. Desktop shells are less common but use the same output contract.

## Workflow

1. Identify the exact module and controller(s); do not use the controller name
   alone when different glass shares it.
2. Collect primary evidence: module datasheet, controller datasheet, vendor
   init sequence, schematic/power notes, and any known-good Android/Linux
   configuration.
3. Create a panel-specific compatible and descriptor containing native mode,
   lanes, pixel format, DSI traffic/clock mode, command state, init sequence,
   delays, and power/reset semantics.
4. Put the compatible, supplies/GPIOs, backlight and physical `rotation` in the
   panel DTS node. Keep carrier wiring in DTS, not in the reusable descriptor.
5. Let each screen machine select a named profile and its mounting defaults.
   For the established layer pattern use `DISPLAY_PANEL_PROFILE`,
   `DISPLAY_PANEL_ROTATION`, `DISPLAY_FBCON_ROTATE`, and
   `DISPLAY_WESTON_TRANSFORM`. The image generates its compositor output from
   that machine policy; applications must not apply mounting compensation.
6. Enable `CONFIG_FRAMEBUFFER_CONSOLE_ROTATION=y` when a machine rotates the
   boot console. Inject `fbcon=rotate:<0..3>` through `OSTREE_KERNEL_ARGS` so
   the default is regenerated for every Foundries deployment and survives OTA.
7. Preserve DTS `rotation = <0|90|180|270>` as DRM orientation metadata.
   Do not claim this rotates fbcon or scanout; ensure the panel driver exposes
   orientation and configure the compositor/touch transform separately.
8. Validate with a staged pattern: backlight, solid red/green/blue, geometric
   grid, readable console, graphical scanout, then touch alignment.
   Keep native DRM geometry separate from compositor geometry: a portrait
   `1200x1920` mode rotated by Weston is correctly exposed to clients as a
   landscape `1920x1200` logical output. Verify both rather than changing an
   application's designed canvas to hide a compositor error.
   Also validate static U-Boot -> matching Linux frame/animation -> kiosk first
   frame with no blanking, flash or transform change.
   Treat every visible defect before the kiosk frame as customer-facing: test
   cold boot, reboot, OTA/recovery boot, disconnected HDMI and late hotplug.
   A connector that is absent must not hold up the rest of system startup.
9. Record the first known-good build/target and the remaining limitations in
   the panel catalogue. Iterate routine Linux changes via OTA after networking
   and updater enrolment are proven.

## Diagnostics and touch

Read [reference.md](reference.md) for effective-state auditing, live driver
ownership, disciplined timing experiments, and capacitive-touch geometry.
For Weston kiosk injection and screenshots, use `weston-browser-lab` and apply
signed-off pattern `test-harness-preserve-sut`: discover the board's deployed
touch ranges and transforms without substituting known-good values. A harness
that compensates for bad DTS/libinput policy masks the product regression.

## Reference profile record

For the required fields and the private module-profile boundary, read
[references/panel-profile.md](references/panel-profile.md).

For seamless NXP i.MX firmware-to-Linux display takeover, delayed blackouts,
or an i.MX8M LCDIF/DSI pipeline that survives only when native initcalls are
disabled, read
[references/nxp-imx-display-handoff.md](references/nxp-imx-display-handoff.md).
It distinguishes framebuffer preservation from inherited clock, reset and
power-domain ownership.

## Boundaries

- DTS describes wiring and physical orientation; it is not a substitute for a
  controller initialization sequence.
- `fbcon` rotation affects the Linux text console only.
- 90/270-degree graphical rotation may require compositor support or a DRM
  plane capable of rotation; do not assume LCDIF performs it.
- Keep touch logical geometry and axis transforms explicit and validate them
  after the display orientation is final.
- Keep synthetic and physical touch as separate proof classes. Synthetic input
  above the driver cannot prove the controller, bus, IRQ, or driver path.

## Non-negotiables

- Prefer reusable panel profiles over one-off DTS hacks.
- Never shell-regenerate tracked overlays.
- Validate rotation/DSI against the screen reference before claiming fixed.
