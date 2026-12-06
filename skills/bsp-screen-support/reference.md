# BSP screen support reference

## Diagnostic discipline

- Audit effective machine config, CI/local DTS, recipe `SRC_URI`, fragments,
  and deployed DT—not commit subjects. Classify old deltas as present,
  superseded, intentionally removed, or omitted.
- Identify the production DTS recipe. Keep supported duplicates byte-identical
  or generated from one source; validate the live flattened tree after OTA.
- Verify live driver ownership for modular PHY, bridge, panel, touch, and
  backlight devices. Kernel config and patches do not prove binding.
- Change one class at a time: timing, DSI mode, clock continuity, D-PHY, init,
  power, or orientation. Preserve totals for porch/sync experiments.
- Use reversible boot overrides, then promote proven values into the descriptor.
- Colour-dependent corruption suggests transport/timing, not rotation. A lit
  backlight is not scanout; a readable console is not full graphics proof.
- Resolve a persistent test process through its cgroup or `systemctl status
  <pid>` before killing it; distinguish enabled, active, packaged, and respawned.
- Validate Yocto patches with CI's parser (`git am` where applicable). Do not
  poll long Foundries builds; verify the board after the agreed completion event.

## Capacitive touch panels

Treat a pre-calibrated CTP as a deterministic coordinate source. Record native
min/max, zero corner, inversion, and swapping once in the panel profile.

- LCD pixels need not equal CTP coordinates. Do not copy display dimensions
  into `touchscreen-size-x/y` without native-range evidence.
- Establish ranges from module/controller evidence or bounded raw corner traces.
- Understand driver defaults before overriding them; `edt-ft5x06` controller
  ranges can be replaced by generic touchscreen properties.
- Use `evtest` for declared axes and raw extrema. A compositor calibration is a
  diagnostic affine fit, not a per-unit production fix.
- Promote fixed geometry and mounting transforms into DTS, remove temporary
  matrices, reboot, and repeat edge/corner/centre and multi-touch tests.

Large scale terms indicate range metadata; cross terms indicate axis swapping;
left appearing right indicates X inversion.
