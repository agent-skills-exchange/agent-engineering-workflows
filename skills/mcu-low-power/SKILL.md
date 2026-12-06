---
name: mcu-low-power
description: >-
  MCU sleep/wake: SoC vs board rails, WFI IRQ audit, SNVS/BBSM. Use when
  implementing or debugging sleep, WFI, SNVS, PMIC_ON_REQ, or spurious wake.
disable-model-invocation: true
metadata:
  agent-skills-exchange-dependencies: dependencies.json
---

# MCU low power

**Need-band:** freedom — field battery life, not a lab WFI that returns in 30 ms.

Senior embedded default: **do not claim sleep** until (1) the **board** can
actually kill the supply those SoC pins need for that mode (often **3V3
regulator off** → `DCDC_IN`/`VDD_AON_IN` collapse; not always a FET per net),
and (2) **every IRQ that can resume WFI is parked or allowed**.

## When

Sleep, STOP/WAIT/SUSPEND, SNVS/BBSM, `PMIC_ON_REQ`/`TOSP`, premature wake,
current in µA, duty-cycle and project-specific sleep-entry commands.

## Defaults

- Read **SoC power chapter** and **board schematic/UM** before coding entry.
- Lab EVK/FRDM USB 3.3 V **does not** prove battery/SNVS current.
- WFI returning immediately is an **IRQ** until proven otherwise (SysTick,
  UART, ETH/NETC, GPT, debug).
- Product SNVS/BBSM (**BOM**) wake is a **full POR**, not a WFI resume.
- After parking SysTick, **do not** `k_busy_wait()` — the cycle counter is
  frozen and the CPU hangs. Flush printk/UART **before** park.

## Workflow

1. Name the **mode** (WAIT / STOP / SUSPEND / **BOM** / BBSM-only) and what
   must die (SoC nets vs board 3V3 regulator).
2. Confirm the **board** path: FRDM keeps 3V3 up; product **BOM** turns the
   3V3 regulator off (feeds to `DCDC_IN`/`VDD_AON_IN` collapse with it).
3. **IRQ audit:** list enabled NVIC sources; park or mask all except the
   intended wake (RTC, WAKEUP pad, button). SysTick must not run.
4. Enter; measure **hold time** (GPIO toggle / RTC / current), not a log
   line written *after* wake.
5. On product silicon: program RTC; use `PMIC_ON_REQ` / TOSP only when the
   schematic uses it to **disable the 3V3 regulator** (BOM), not as a
   substitute for per-pin FETs on `DCDC_IN`/`VDD_AON_IN`.

## Non-negotiables

- Do not treat FRDM/EVK USB power as field sleep proof.
- Do not leave NETC/PHY, console UART, or SysTick enabled and call it SNVS.
- Do not confuse GPC WAIT (RAM kept, mA) with BBSM battery mode (µA, rails
  off).

## Pointers

- How-to + RT118x FRDM notes: [reference.md](reference.md)
- Bench flash/console: `embedded-engineer` · `lab-board-ssh`
- Required project power/schematic contract: [dependency notes](dependency-notes.md)
