---
name: zephyr-systemview-jlink
description: >-
  SEGGER SystemView over J-Link RTT (incl. Remote Server). Use for -S
  SysView flash, connect, or RTT/OVERFLOW analysis.
disable-model-invocation: true
metadata:
  agent-skills-exchange-dependencies: dependencies.json
---

# Zephyr SystemView + J-Link

**Need-band:** safety — prove where CPU time goes on the bench before guessing
SPI/I²C/schedulers.

Opt-in Zephyr `CONFIG_TRACING` + `CONFIG_SEGGER_SYSTEMVIEW` (RTT), captured
with SystemView on the probe host **or** a laptop via **J-Link Remote Server**.
Actual image flags, counters, probe identity, licensed tools and
authorised host routes come from the required private profile;
see [dependencies and limits](dependency-notes.md).

## Defaults

- Separate **SysView image** from soak / Thread Analyzer images — never stack
  backends for a quiet rate soak.
- **One J-Link client** at a time (SystemView GUI **or** Remote Server client
  **or** `JLinkExe` flash — not two).
- Prefer **THREAD-only** tracing; leave ISR/IDLE/sync/work/timer off until the
  RTT budget is proven (ISR `_SendPacket` has bus-faulted on lab MCXW).
- Confirm RTT control block with `nm` (`_SEGGER_RTT`) — do not hard-code
  or transfer a historical address.
- Verify the selected tool's licence permits the intended use;
  never dismiss a licence restriction as a procedural shortcut.
- Correlate SysView with app counters (`mems spiprof`, `us_loop` / `us_*`) —
  timeline alone is not rate SoT. Pattern: `spiprof-wall-over-sysview-cpu`.
- Caption Context Stats PNGs with **`ok_Hz`** (or period); never compare CPU%
  across unmatched rates.
- CS `k_busy_wait(0)` floods RTT — skip delay=0 in spi_context; mute ≠ fix.

## Setup workflow

1. Build/flash the lane’s **`-S` / SysView** image; free LinkServer from SWD
   (MCU-Link CDC OK). Discover RTT CB.
2. **Probe-host local:** use the qualified SystemView command with
   the exact USB probe, target, SWD speed and RTT symbol address.
3. **Remote:** use only the approved protected J-Link Remote Server
   route and authenticated transport. A listening port is not an
   authenticated endpoint. Do not expose a debug server publicly.
4. Smoke: prove the intended probe/target and live events with no
   competing client. No proof follows from an open TCP port alone.
5. Before flash, close only the exact owned capture/client/server
   processes. Do not broadly kill unknown or busy sessions.

Capture and analysis details: [reference.md](reference.md).

## Analysis playbook (short)

1. **OVERFLOW first** — status / RTT drop → trim events or raise RTT buf; do
   not trust dense timelines during overflow.
2. **Context Stats** — who owns CPU% / activations / max run; name the hot
   thread (`mems_can_tx`, TEF/`int_thread`, shell). **Caption every PNG with
   `ok_Hz` (or period)** — CPU% is duty at the prevailing sample rate; do
   **not** compare CPU% across different `ok_Hz`.
3. **Trust plane** — `mems spiprof` / `us_*` = µs/CS and rate SoT; SysView
   names the hot context. CPU% ≈ rate × avg_run — higher Hz can raise duty
   while lowering µs/sample (not a regression by itself).
4. **`TRACING_IDLE=n`** — Idle row often shows **100%** (artifact); residual
   idle ≈ `100 − Σ(named threads)`. Do not enable IDLE tracing just to “fix”
   a scary CPU% delta — match rate first.
5. **Timeline** — run slices vs idle; do **not** read CS `busy_wait(0)` spam
   as SPI wire time (CS delay-0 skip patch; mute retired).
6. **period 10 vs 0** — default `-S` often ~10 ms; `mems period 0` max-poll
   floods RTT — expect more overflow risk.
7. **CS tax vs FIFO poll** — Context Stats + spiprof vs event spam; see
   the project's matched wall/CS and rate evidence.
8. **Evidence** — capture Context Stats, timeline and status; record
   image/SHA, period/rate, exact probe and remote/local mode in the
   private project evidence record. Do not publish probe serials.

Detail checklist: [reference.md](reference.md#analysis-playbook).

## Memory and performance

Requests to analyse flash, RAM, heap or stack usage also use
[resource usage analysis](../embedded-engineer/resource-usage-analysis.md).
Correlate allocation pressure, flash erase/program activity and memory
placement with CPU, latency, jitter and throughput at the same workload.
SystemView scheduling data does not by itself measure heap or stack capacity.

## Stack faults and measurements

A SystemView CPU timeline does not establish stack headroom. Use the
[stack-safety procedure](../embedded-engineer/stack-safety.md) and a separate
matched Thread Analyzer build where needed. Preserve fatal reason, thread and
image identity before reset; use exact-ELF symbols for probe reads. Report
trace-image measurements separately from release-image measurements.

## Non-negotiables

- No dual-drive SWD (LinkServer + J-Link) on the same target.
- No SysView on default soak conf; opt-in only.
- Do not conflate `k_busy_wait` Timeout=0 flood with real SPI transfer time.
- Do not treat CDC printk rate as proof while SysView is the question.
- Do not compare Context Stats CPU% across unmatched `ok_Hz` / period.
- Point agents at lane `docs/PROFILING.md` for project deltas — keep this
  skill generic and keep private lab examples in that profile.

## Pointers

- Actual lab recipe and counter semantics: required private project profile
- Pattern `spiprof-wall-over-sysview-cpu` (signed-off) — wall/CS/`ok_Hz` over
  SysView CPU% alone
- Bench access: [qualified private integration](dependency-notes.md#external-guidance)
- Embedded proof ladder: [embedded-engineer](../embedded-engineer/SKILL.md)
- Commands + tables: [reference.md](reference.md)
