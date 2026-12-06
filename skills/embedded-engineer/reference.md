# Embedded engineer — reference

Thin-dispatcher overflow only. Prefer sibling docs over duplicating policy:

- [repo-policy.md](repo-policy.md)
- [foundries-ci.md](foundries-ci.md)
- [github-ci.md](github-ci.md)
- [remote-debugging.md](remote-debugging.md)
- [hotpatching.md](hotpatching.md)
- [hardware-doc-reading.md](hardware-doc-reading.md)
- [workflow-templates.md](workflow-templates.md)
- [session-tuning.md](session-tuning.md)
- [README.md](README.md)

SSH / ser2net detail: [qualified lab access](dependency-notes.md#task-scoped-external-guidance).

## Step 0 intake (expanded)

When context is missing, ask only what unblocks:

1. Platform / stack (`imx8mm`, `imx95`, Zephyr, etc.).
2. Active machine / board / target number.
3. Available evidence (logs, serial, CI link, board access).
4. Goal and constraints (reflash allowed? prod vs dev?).
5. If CI/build is likely: whether to monitor and max CI rounds.
6. For pin/register work: schematic or pin table; ask the user to
   double-check risky datasheet/RM interpretations before implementation.
7. For PDF/table work: ask for the page, screenshot, excerpt, or exact device
   variant when OCR or family identity is ambiguous.

## Lab / hardware (detail)

- FRDM-style boards: serial first; no SSH until Linux boots.
- If a lab exposes UART via `ser2net`, prefer that path over opening the helper
  host TTY directly; treat remote serial as a first-class bringup path for boot
  logs, early panics, and pre-SSH proof.
- VPN/dev boards: SSH/MCP is fine; reuse one multiplexed SSH session for
  repeated calls.
- Do not assume the board SSH endpoint and the UART owner are the same machine;
  many labs put USB serial on a helper host.
- If `ser2net` is unavailable, refuses connections, or stays silent, first
  check whether `minicom` or another process already owns the UART on the
  exporting host before blaming the board.
- **Console flood skews the bench** — see
  [Serial / console log load](#serial--console-log-load) below.
- Resolve audio routing, instrument USB ownership and GUI/CLI
  contention from the private lab profile before capture.

## Hardware documents / schematics / registers

- Read [hardware-doc-reading.md](hardware-doc-reading.md) before acting on a
  datasheet, schematic, pin table, register map, or OCR'd PDF.
- Separate verified facts, inferences, and open questions explicitly.
- Do not collapse similar parts, buses, or driver families just because the
  names look close.
- If ambiguity could change hardware behavior, flag it for the principal to decide
  instead of guessing.
- Clock / bitrate / SPI frequency: stay ≤ datasheet max — see
  [Datasheet clock / interface maxima](#datasheet-clock--interface-maxima).

## Proof ladder (reminder)

Default order:

1. local/static checks
2. bench/runtime proof
3. GitHub CI when the repo has meaningful checks
4. Foundries/OTA proof only when shipped/deployed behavior is the question

Do not skip straight to CI or OTA just because those paths exist. Choose the
fastest proof that still answers the real question. Timing and Foundries
policy: [foundries-ci.md](foundries-ci.md). Shared spine:
[qualified collaboration guidance](dependency-notes.md#task-scoped-external-guidance).

## Resource headroom (RAM / Flash / CPU)


Goal: notice approaching MCU limits in good time — not at link failure,
stack overflow, or missed real-time deadlines.

Use the actual project-approved warning/stop thresholds for flash,
RAM, CPU and idle time. These depend on workload, deadlines, update
slots and recovery reserves; this package supplies no universal
numeric acceptance threshold. Missing thresholds remain open.

### What to measure

| Resource | Zephyr | Linux / Yocto |
|----------|--------|---------------|
| Flash | `Memory region` FLASH %; or `text+data` vs FLASH length in map | rootfs / FIT / partition fill vs slot |
| RAM | `Memory region` RAM %; or `data+bss` vs RAM length | peak RSS / cgroup; leave headroom for page cache |
| CPU | `CONFIG_CPU_LOAD` / thread analyzer / idle % under the real stream rate | `top` / perf under target workload — idle at idle ≠ headroom under load |

### Agent habits

1. After a sizeable feature build, print headroom (or run the lane’s
   `report-resource-headroom.py` / equivalent).
2. Update the project's resource-headroom evidence record.
3. AMBER → call out in PR; prefer trim conf / buffer cuts before claiming
   more features “fit”.
4. RED → stop stacking; propose cuts or hardware/partition change; do not
   treat “it still links” as green.
5. Lab-only analyzers (`THREAD_ANALYZER`, heavy logging) inflate RAM — measure
   **shipping** conf separately from profile conf.
6. Dual-slot / MCUboot: track **slot image size** vs partition, not only chip
   FLASH vs `zephyr.elf`.

## Serial / console log load


High-rate `printk` / `LOG_*` / shell dumps — especially over USB-ACM or UART —
are not free. They can dominate MCU CPU, stall threads, drop or delay CAN RX,
and make throughput/latency soaks look worse (or different) than a quiet run.

### Agent habits

1. For soak / timing / queue / throughput claims: prefer **counters**,
   **rate-limited** logs, or a **closed/quiet console** — not a live ACM flood.
2. Treat open-console WARN/INFO storms as **non-diagnostic** for perf; re-measure
   quiet before blaming the DUT, bus, or firmware path.
3. Do not leave per-frame / per-ISR / per-packet logs enabled for long soaks.
4. Lab analyzers and verbose conf inflate CPU the same way they inflate RAM —
   measure shipping (or soak) conf separately from debug conf.

## USB CDC/ACM console drops


Sibling of `serial-log-skews-bench` (DUT CPU / timing skew from floods). This
pattern is **host capture loss**: USB CDC/ACM under load often **drops or
garbles** lines; DTR/open quirks and a probe left holding nRESET make the
console look dead even when the DUT is fine.

Do not treat a live high-rate printk / IR dump stream over ACM as proof that
an ISR, TEFN/`tx_done` path, or rate soak failed.

### Agent habits

1. Prefer **atomic counters** and **shell snapshots** after a quiet park (or
   throttled dumps) over continuous ACM floods.
2. Missing or skewed console lines ≠ “callback never fired” — re-check counters
   with the console quiet or closed.
3. During soaks: quiet/close CDC; reopen briefly for a counter/snapshot read.
4. If ACM is silent after flash: confirm LinkServer is **not** holding nRESET
   (lane scripts: detach + `wiretimedreset`); then DTR on open — see
   [remote-debugging.md](remote-debugging.md) LinkServer table.

## Bench SPI / rate profiling SoT


For SPI/sample-rate attribution and TEF/CS cuts: trust app wall timers /
`spiprof`-class CS counts / `ok_Hz` (and related counters) **over** SystemView
Context Stats CPU% alone. CPU% is duty at the prevailing rate — caption every
SysView PNG with `ok_Hz` / period; do not compare CPU% across unmatched rates.

### Agent habits

1. A/B with the same wall/CS/`ok_Hz` metric before and after
   (`measure-optimisation-deltas`).
2. Skip CS `k_busy_wait(0)` in spi_context when delay is 0 — mute is not the
   RTT fix. See skill **`zephyr-systemview-jlink`**.
3. Inventory chip-selects / bits / empty wakes before cutting; wall ≫ wire.
4. Stay ≤ datasheet SPI max (`no-overclock-above-datasheet`).
5. Southbound `rx_dropped`/`seq_gap` with a clean host bus ⇒ check msgq depth
   + drain priority vs stream WQ before “CAN broken”.
6. Lab FRDM + PEAK / lab TEF shortcuts ≠ product proof class.

## Datasheet clock / interface maxima


Do not run embedded interfaces or clocks **above vendor datasheet
specifications** unless the principal explicitly labels a **lab-only over-spec
experiment** with written acceptance.

Applies to (non-exhaustive): SPI `spi-max-frequency` / SCLK, CPU and PLL
clocks, CAN bitrate beyond rated, I2C/UART bit clocks, and other peripheral
clocks called out in the part datasheet.

### Agent habits

1. Before raising a clock or bitrate, cite the **binding** part’s datasheet
   max (the slower end of a multi-chip link wins — e.g. TCAN SPI max binds
   even if the MCU SPI can go higher).
2. Prefer datasheet max (or a deliberate under-clock) in DTS / overlays / lab
   SoT. Do not “try a bit faster” without written lab-only acceptance.
3. If the principal approves an over-spec lab experiment: keep it labelled lab-only,
   record the acceptance, and **revert** to datasheet max for product and
   lasting lab SoT afterwards.
4. Over-spec runs are not product proof and must not be promoted as green
   freeze evidence.

## Board-development bus-rate check

Before board bring-up, performance diagnosis or throughput qualification:

1. Identify the actual board revision, physical bus and all attached devices,
   including shared-bus devices whose software drivers are disabled. Check
   current manufacturer interface ratings for the actual part/voltage/mode,
   plus MCU peripheral, pin/pad and driver capabilities. The slowest applicable
   limit wins; an advertised MCU maximum alone does not qualify a shared bus.
2. Check board constraints: pull-ups, capacitance, rise/fall times and voltage
   for I2C; routing/loading/level shifters and sampling mode for SPI; topology,
   transceivers and termination for CAN. Separate datasheet support from
   measured board electrical margins; label unknowns rather than invent proof.
3. Compare that ceiling with the exact active DTS/overlay, runtime configuration
   and clock-divider result. Verify generated build artifacts and effective
   hardware clock where available. A nominal request can round above a limit;
   stay at or below the binding rating. Historical conservative defaults are
   not evidence that a higher rated mode is unavailable.
4. Prefer the highest supported rate consistent with known board constraints
   for the authorised development test, or state the concrete reason for a
   deliberate under-clock. Do not silently carry an old bring-up default into
   a maximum-throughput claim. New wiring/devices or a changed voltage/mode
   invalidate affected rate evidence, not every unrelated test.
5. Run a short bounded functional/throughput check with error/drop counters;
   stop on its first unexpected fault, retain the evidence and diagnose before
   another stress run. Do not lower the required sampling rate, discard frames,
   enlarge queues or relax correctness criteria to make the result pass.
   Use the existing rate ladder when electrical/bus evidence warrants it.
6. Record requested/configured/measured bus rates separately from sampling
   rates, accepted throughput and utilisation. A faster clock reduces wire time,
   not necessarily total software latency by the same factor. A clean short
   run does not certify electrical margins or product reliability.
7. When the principal selects a default, update the owning operational configurations
   and add a focused regression against accidental fallback; preserve separate
   preparation/legacy defaults only where intentional and clearly identified.

This check adds no device-operation authority, overclock exception, security
waiver, automatic monitoring or release approval. Existing development-device,
first-fault, no-overclock, independent review and publication gates still apply.

## Bus soak rate ladder


Buses must work **reliably**. When bring-up or soak testing needs a rate
ladder, prefer **max-first then step-down** so unreliable ceilings fail fast
instead of climbing from a conservative default.

Applies to I²C, SPI, CAN, and similar datasheet-rated buses/interfaces.

### Agent habits

1. From specs/datasheets, determine the **maximum supported rate** for each
   device on the bus; the **binding (slowest) part** sets the ceiling.
2. **Soak at that maximum** first (still ≤ every part’s datasheet max —
   never above; see `no-overclock-above-datasheet`).
3. If errors, CRC/NACK storms, lost frames, or flaky recovery appear:
   **step back** (one sensible step at a time) and re-soak until reliable.
4. Record the reliable rate in lab SoT / DTS. Do **not** treat max-first as
   product freeze or as license to ship over-spec.

Max-first is for **soak-test speed**; shipping/product defaults stay at a
**proven reliable** rate at or below datasheet max.

## Shared open-drain INT nets


On boards where several devices wire-OR (or share) INT!/nINT/DRDY lines,
**every** pad that can drive the net must be open-drain / open-collector
active-low — or actively released. One chip left in **push-pull idle-high**
wins the fight; OD peers never assert to the MCU GPIO.

**DT trap:** `status = "disabled"` on a Zephyr node does **not** reconfigure
reset silicon. Unused onboard sensors can still hold shared SNS INT nets.

### Agent habits

1. When an OD/active_lo INT looks stuck high: list **all** co-tenants on that
   net (schematic + board DTS), not only the device under test.
2. Honour HW partner warnings (shared nets; BMP/peer OD/active_lo) **and**
   check onboard MEMS / PMICs the partner did not name.
3. Do not treat DT disable as pad release — use I²C/SPI register release
   (INT off + PP→OD) when a disabled peer shares the line.
4. Prefer counters / edge counts over live ACM floods when proving IRQ
   recovery (`usb-cdc-drops-debug`).

## Dispatcher overflow (from SKILL.md 2026-09-22 P2-1)

For slow image-build feedback, use the signed-off
`embedded-dev-feedback-ladder`: userspace hotpatch → loadable module → kernel /
DTB → bootloader → one batched factory/OTA proof. Detail:
[development-speed-ladder.md](development-speed-ladder.md).

For product CI, tuple lifecycle, merge-queue matrices, trusted baselines,
the project's Foundries/OTA and HIL sign-off, read
[ci-release-proof-ladder.md](ci-release-proof-ladder.md).

For Yocto image size, file ownership, or “why is this installed?” work, use
[rootfs-provenance.md](rootfs-provenance.md).

**Proof ladder:** local/static → **Renode (flash ELF)** → bench → GitHub CI → Foundries/OTA only when shipped behaviour is the question. `native_sim` is host-ELF fallback — [qualified Renode integration](dependency-notes.md#task-scoped-external-guidance).

**Yocto/LmP preflight:** before the project's remote CI, build the smallest affected
recipe against the exact manifest-selected layers. DTS changes must pass the
real `lmp-device-tree` compile; text review is not proof. See
[foundries-ci](foundries-ci.md#exact-component-preflight-before-remote-ci).

**New Yocto layer gate:** merely adding a layer can mutate unrelated builds
through `layer.conf`, bbappends, providers and preferences. Before changing a
manifest/BBLAYERS set, run the blocking
[layer-adoption gate](layer-adoption-gate.md) across every supported
active/maintained tuple at the product-readiness boundary, including recovery
and mfgtool images. Use one explicit tuple—not the full matrix—during ordinary
development iteration.

**Branch-consolidation audit:** before retiring a bring-up branch, compare its
effective machine config, recipe inputs, config fragments, patches, and
production artifact sources against the destination. Use patch equivalence and
live behaviour—not commit names alone. Check the manifest pin separately from
the BSP head. For modular hardware support, prove the intended live driver owns
the device; generic fallback binding can make an installed fix inert.
