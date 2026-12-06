---
name: embedded-boot-profiling
description: Measure embedded Linux boot milestones, preserve comparable baselines, and rank boot-speed changes by risk.
disable-model-invocation: true
metadata:
  agent-skills-exchange-dependencies: dependencies.json
---

# Embedded Boot Profiling

**Need-band:** freedom — shorten startup without weakening recovery or trust.

Use for U-Boot, kernel, systemd, network, compositor or application startup
timing on embedded Linux hardware. Use the board transport and bootloader
skills alongside it when physical access or U-Boot changes are involved.

## Define readiness before measuring

Do not collapse boot into one ambiguous number. Record the milestones relevant
to the product:

- reset/power edge;
- first bootloader output and first intentional panel frame;
- kernel entry;
- early Linux splash;
- longest unintended blank interval and every visible mode/orientation change;
- serial getty active and visible login prompt;
- usable network;
- application runtime and first product frame;
- formal systemd target completion.

Distinguish a service being started, active and visibly useful. For example,
`serial-getty` with `Type=idle` may be active before it prints a prompt, while
`multi-user.target` may be delayed by work that does not block the product UI.
For a display product, UART progress does not compensate for a black, stale,
console-damaged or incorrectly oriented customer display. Treat those intervals
as product-readiness failures and correlate a power-to-application recording
with the serial timeline.

## Measurement method

1. Record board, target, boot firmware, kernel, command line, persistent
   environment and reset type.
2. Check UART ownership before connecting. Add host receive timestamps to the
   serial stream and state their precision limits.
3. Use at least three comparable boots for the stable bootloader milestones.
   Include cold power, warm reboot and an update/recovery boot when evaluating
   customer-visible display continuity. Also prove that disconnected or
   late-plugged HDMI does not delay headless readiness.
4. Correlate UART events with kernel monotonic timestamps and systemd unit
   properties. If `systemd-analyze` is absent, use `journalctl -b -o
   short-monotonic` and `ActiveEnterTimestampMonotonic`/
   `ExecMainStartTimestampMonotonic`.
5. Change one condition at a time. Preserve the old value and recovery command,
   then restore every bench-only override.
6. Store board-specific results in the owning repository, not in this skill.
   Use [references/report-template.md](references/report-template.md).

For a signed FIT, inventory each component with `dumpimage -l` and record the
whole-file checksum. Extract the ramdisk to identify its real payload format:
FIT metadata may say the ramdisk is uncompressed while the embedded bytes are
a gzip-compressed cpio archive. Attribute large files through the image
manifest and package runtime graph before removing anything; preserving
OSTree, factory reset and rollback is part of the acceptance test.

Forced reboot may exclude a known slow shutdown from a boot-only measurement,
but label it clearly. Cold-power and OTA acceptance still require their own
measurements.

## Risk-ordered optimisation

Prioritise by measured product impact, then risk:

1. **No/very low risk:** remove accidental waits, stale debug delays and unused
   service ordering; do not count log suppression as a speedup without proof.
2. **Low risk:** change machine-scoped service readiness semantics after a
   reversible one-shot A/B test.
3. **Medium risk:** defer services, trim initramfs or kernel features, or alter
   time/network readiness contracts. Re-test OTA, recovery and offline boot.
4. **High risk:** change FIT compression, SPL/DDR/display ordering or trusted
   firmware. Require cold-boot, rollback and recovery evidence.
5. **Prohibited shortcut:** never remove signature verification, rollback,
   watchdog recovery, OP-TEE or hardware security merely to improve a timing.

Report both absolute and delta timings. Promote only source-captured changes
through exact component build, bench regression and factory/OTA proof.

## Non-negotiables

- Preserve comparable baselines before claiming faster boot.
- Measure with the agreed milestones; no vibe-only speed claims.
