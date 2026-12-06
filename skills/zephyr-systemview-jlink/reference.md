# Zephyr SystemView + J-Link — reference

Dispatcher: [SKILL.md](SKILL.md). Project deltas live in the lane
(`docs/PROFILING.md`); keep this file as the reusable recipe.

## Capture setup and ownership

Resolve the exact licensed SystemView/J-Link versions, probe and
target, image, transport, speed and RTT symbol from the private
profile. Determine RTT CB from that exact ELF, never a saved
address. Host paths, serials, IPs, tool commands and measured
project outcomes remain private.

Use either a local USB client or an approved protected remote
debug route, never competing clients. Check host and target
ownership before launch or flash. Stop only the exact owned
session; no broad pkill or unknown service shutdown. Licence
compliance and current authority precede capture. Observe actual
target events, not just a listening port. After capture, release
that session before authorised flash, then restore only the
project-approved local/remote setup if requested.

## Analysis playbook

### A — Capture hygiene

| Check | Fail means |
|-------|------------|
| OVERFLOW / RTT drop in status | Timeline incomplete — trim hooks, raise RTT buf, or slow `mems period` |
| Dual client / flash mid-capture | Garbage or disconnect — one client rule |
| Wrong RTT CB | No / empty recording — re-`nm` after rebuild |
| CDC flood open | Skews CPU% — park printk (`mems period 200`) when comparing load |

### B — Context Stats (primary quantitative view)

Open **Context Statistics** (bottom / System tabs). Record for the soak window:

- **CPU Load %** per named thread
- **Activations** (wake rate)
- **Max / Min / Last Run Time**
- Stack info if shown (not proof of worst-case stack headroom)
- **`ok_Hz` / `mems period`** on the caption (required)

Example workload names, supplied by the actual project: `mems_can_tx` (stream), TEF/`int_thread` / `tcan4x5*`,
`shell_uart`, `logging`, Idle, RTIO WQ (often quiet if direct I²C).

**Read:** hot thread CPU% + max run ≈ where wall time went. Low Idle + high
`mems_can_tx` under `period 0` is expected; compare to `mems load` / counters.

**Matched-rate rule:** CPU% is duty (`total_run / wall`) at the *prevailing*
sample rate. Compare Context Stats CPU% **only at matched `ok_Hz` / period**.
Caption every PNG with rate. A rate increase can raise CPU duty
while reducing time per sample; compare matched windows and
rates before claiming a regression.

**`TRACING_IDLE=n`:** Idle row often shows **100%** (lab artifact). Residual
idle ≈ `100 − Σ(named threads)`. Do not turn IDLE tracing on just to explain
an 8→42 scare — fix the comparison window/rate first (IDLE costs RTT at
period 0).

### C — Timeline reading

- Dense coloured bars = that context runnable; white/Idle = headroom.
- Zoom to one sample period: run slice length vs sleep/block.
- API / `Timeout` / `busy_wait` spam: **after CS skip-zero**, delay-0 CS
  should not emit Timeout=0. Remaining busy_wait is real short-xfer poll —
  **not** SPI wire µs. Do not equate event count with CS wall from
  `mems spiprof`.
- Mute patch is **retired**; do not re-enable unless diagnosing RTT flood
  (`FORCE_SYSVIEW_DROP_BUSYWAIT=1`).

### D — period 0 vs 10

| Pace | Use |
|------|-----|
| Default `-S` **10 ms** | Safer RTT budget (~100 Hz profile); OVERFLOW often 0 |
| `mems period 0` | Max-poll / rate RCA; expect denser events + OVERFLOW risk |

Always note pace on evidence PNGs.

### E — Correlate with shell counters

SysView answers *which context*. Shell answers *how many µs / Hz*:

| Shell | Question |
|-------|----------|
| `mems spiprof [n]` | SPI CS wall, pkt/CS, loop medians — **trust for TEF/SPI cuts** |
| `us_loop` / `us_tx` / `us_read` / `us_out` / `us_e2e` | Full sample budget account |
| `ok_Hz` / `tx_done` | Rate SoT for captions + matched-rate CPU% compares |
| `mems load` | Thread analyzer + cpu_load snapshot (`-L` image — not `-S`) |
| Rate docs | `RATE-HEADROOM.md`, `SPI-CS-TAX.md`, `LAB-CAN-MEMS.md` |

Trust **`mems spiprof` + `ok_Hz`** for µs/CS and throughput. SysView CPU% is
complementary duty, not a conflicting µs SoT — cheaper TEF + higher rate can
raise duty while lowering µs/sample. If Context Stats say `mems_can_tx` ~8%
but a later soak shows ~42% at ~2× Hz, check rate eras before chasing a
regression; use SysView for preemption / TEF thread contention shape.

### F — CS tax vs FIFO / poll

1. Context Stats: is time in stream thread or TEF/`int_thread`?
2. `mems spiprof` / `spixfer`: CS wall vs wire expectation.
3. Event list: busy_wait / Timeout density — CS delay-0 flood vs real poll.
4. Actual project wall/CS evidence (including controller setup tax) — SysView will not show
   SCLK edges; scope/LA still needed for wire proof.

### G — OVERFLOW diagnosis

1. Confirm THREAD-only / IDLE off / the actual reviewed SysView RTT buffer budget.
2. Slow pace to period 10; re-capture.
3. Check CS skip-zero applied; avoid reintroducing Timeout=0 flood.
4. Last resort: temporary mute (`FORCE_SYSVIEW_DROP_BUSYWAIT=1`) to prove
   flood source — then remove mute again.

### H — Evidence for agents

Save under lane `docs/evidence/` (e.g. `systemview-*.png`):

1. Context Stats table (full)
2. Timeline + CPU Load strip with readable window
3. Status bar (events, OVERFLOW if any)
4. Caption: date, SN, remote vs local, `mems period`, **`ok_Hz`**, build
   dir / SHA

## Anti-patterns

- Stacking `-S` + `-L` + soak printk.
- Reading busy_wait flood as “SPI is 90% CPU”.
- Comparing Context Stats CPU% across different `ok_Hz` / period eras.
- Chasing a mems regression from Idle 100% under `TRACING_IDLE=n`.
- Claiming product TCAN4551-Q1 from FRDM + TCAN4550EVM SysView.
- Leaving Remote Server up while another agent flashes J-Link.
