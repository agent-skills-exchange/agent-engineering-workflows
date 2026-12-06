# MCU low power — reference

Dispatcher: [SKILL.md](SKILL.md).

## SoC mode vs board tree

| Claim | SoC must | Board must |
|-------|----------|------------|
| WAIT/STOP WFI | GPC next mode + WFI; NVIC wake | 3.3 V may stay; current still mA |
| SUSPEND / set-point | Platform MIX down; RAM retained | Same 3.3 V often still present |
| Battery / SNVS / BBSM (**BOM**) | Only RTC/BBSM domain powered | **Turn off the board main 3.3 V regulator**; `DCDC_IN` / `VDD_AON_IN` (and LPSR feeds) collapse because they are driven from that 3V3 — **no separate FET on those nets required**. **BBSM stays up** via always-on supply (`VDD_BBSM_IN`: FRDM = always-on LDO; product often coin cell) |

If the board keeps the **3.3 V regulator** on (FRDM USB/jack), **TOSP/`PMIC_ON_REQ` cannot reach
datasheet battery current**. Software can still program the RTC.

## Traps after IRQ park

| Trap | Why it looks like “deaf WFI” | Do this instead |
|------|------------------------------|-----------------|
| `k_busy_wait()` / `k_cycle_get_32()` after SysTick off | Cycle counter frozen → infinite spin **before** `__WFI()` | Drain UART with `k_busy_wait` **while SysTick still runs**, then park, then `__WFI()` with no cycle waits |
| `LOG_INF` after park | Deferred log thread never runs; UART IRQ is off | `printk` before park; unpark **before** any post-wake log |
| `SLEEPDEEP` without GPC IRQ wakeup | WFI may ignore NVIC BBNSM | Shallow WFI first; then `GPC_CM_EnableIrqWakeup` if still deaf |
| `IRQ_CONNECT`/enable RTC in `SYS_INIT` POST_KERNEL | Zephyr 4.4 prints the boot banner **after** POST_KERNEL; a BBNSM fault or pending alarm looks like “MCUboot jump, then silence” | Hook the RTC IRQ on the **sleep entry** path, after the shell is up |
| `irq_enable(RTC)` before programming a new alarm | Leftover TA pending → ISR storm; UART dies right after the last LOG line | W1C the event + `NVIC_ClearPendingIRQ` first; enable only when about to `__WFI()` |
| `(EVENTS & TA_MASK) != 0` | 2-bit field idle is `0b01`, so the test is always true | Wait for **`TA(0x2)`**; W1C `TA(0x2)` (NXP `kBBNSM_RTC_AlarmInterruptFlag`) |
| `SLEEPDEEP` without GPC BBNSM wakeup | WFI never returns (deaf) | Clear `CM_IRQ_WAKEUP_MASK` for `BBNSM_IRQn` before DEEP (Zephyr RT118x may not link `GPC_CM_EnableIrqWakeup`) |

## Spurious WFI wake (usual suspects)

Park or mask **before** WFI, then re-enable on the intended path:

| Source | Why it fires | Typical park |
|--------|----------------|--------------|
| SysTick / system timer | Zephyr default; SoC init may **force clocks through WFI** | Switch to RTC tick or stop SysTick; undo “keep clock for SysTick” |
| Console UART | Shell RX / TX complete | `uart_irq_rx_disable` / pin idle; no pending TX |
| ETH / NETC / PHY | Link, DMA, GPT for PTP | `net_if_down`, PHY power-down, IRQ off |
| GPT / LPIT | Kernel or driver timeouts | Stop timers |
| Debug / SWO / ITM | Probe connected | Accept higher current; don’t call it field sleep |
| GPIO | Floating / active-low buttons | Latch idle, disable IRQ |

**Gemba check:** if logs show enter and “woke” **<100 ms** later, it was not
the RTC alarm. Dump `NVIC->IABR` / pending IRQs or a GPIO heartbeat around
WFI.

RT118x Zephyr `soc.c` currently sets GPC **RUN** and **keeps clocks for
SysTick through WFI** — WAIT will bounce immediately until that is changed
for a sleep path.

Project-specific dated bench samples, helper commands and recovery
state remain private. Preserve the reusable diagnostic lessons above;
repeat measurements for the exact board/firmware. A previous board
result is not present sleep/current or recovery qualification.

## i.MX RT118x (FRDM-IMXRT1186)

SoC (IMXRT1180EC): on-chip DCDC+LDO; typical **main 3.3 V + BBSM always-on**.
**BOM (battery-only / BBSM mode):** only BBSM + 32 kHz RTC. Board turns **off the
main 3.3 V regulator**; `DCDC_IN` and `VDD_AON_IN` are fed from that 3V3 so they
go away with it — they do **not** need their own power gates.
`VDD_BBSM_IN` typ ~8 µA (4–13 µA). **BOM wake** (AN13847 §4.7): the **BBSM
module** (RTC still running) and/or **WAKEUP** / **ONOFF** (FRDM **SW1**)
re-enables main power → **full POR**, not WFI resume.
Hold SW1 ≥5 s can also *enter* BBSM via hardware.
`PMIC_ON_REQ` / `PMIC_STBY_REQ` are BBSM pads for an **optional external
PMIC** (or the enable that kills the main 3V3 regulator).

FRDM: **`VDD_BBSM_IN` is an always-on LDO** (RTC/BBSM stays alive without a
coin cell). USB-C **J23** MCU-Link / jack often keeps the **main 3.3 V
regulator** on — that is what blocks BOM µA, not missing BBSM power. TOSP
must actually kill main 3V3 to enter BOM. Use FRDM to prove **BBNSM alarm
programming** and (after IRQ park) WAIT hold — and, if main 3V3 can drop,
BOM + RTC/ONOFF cold-boot — not field µA while USB keeps 3V3 up.

Resolve the actual sleep-entry helper from the private project profile.
A helper that requests BBNSM TOSP still requires the schematic power
contract; without IRQ park, WFI can return in tens of ms.

Product board: **BOM** = main 3V3 regulator off + `VDD_BBSM_IN` always-on
(coin cell or dedicated LDO); wake = **CM33 cold boot**.

## Proof honesty

| Setup | May claim |
|-------|-----------|
| FRDM USB + project sleep helper | RTC programmed; WFI entered; IRQ bounce or not |
| FRDM + IRQ park + WAIT | Hold until RTC/GPIO; still mA |
| Product schematic + current shunt | Battery/BBSM µA |

Do not promote FRDM UART success to field SNVS.
