---
name: imx-low-power-core
description: Use when enabling or debugging i.MX CM4/CM33 remoteproc, RPMsg, RDC/TRDC ownership, firmware staging, or low-power wake.
disable-model-invocation: true
metadata:
  agent-skills-exchange-dependencies: dependencies.json
---

# i.MX low-power core

**Need-band:** freedom — reusable CM4/CM33 work without unsafe peripheral sharing.

Use for i.MX8/i.MX9 Cortex-M cores, Linux remoteproc/RPMsg, M-core Zephyr
firmware, RDC/TRDC partitioning, and low-power wake designs.

## Core rule

`low-power-core` is an opt-in Yocto `MACHINE_FEATURES` contract. It adds the
common Linux remoteproc/RPMsg stack and `lpcorectl`; the product supplies the
core-specific device tree, firmware recipe, boot policy, and peripheral
ownership. Never enable it just because the SoC has an M core.

## Workflow

1. Establish the actual SoC/core from the reference manual: i.MX8MM is CM4;
   selected i.MX8ULP/i.MX9 parts use CM33. Do not transpose DTS labels between
   SoCs.
2. Add `require conf/machine/include/low-power-core.inc`, append
   `low-power-core`, and set `LOW_POWER_CORE = "cm4"` or `"cm33"`.
3. Add the matching remoteproc DT node and reserved memory (resource table,
   vrings, shared buffer, and any firmware carve-out). Keep all addresses in
   the firmware resource table, DT, and linker script consistent.
4. Make ownership explicit before probe: on i.MX8 configure RDC; on i.MX9
   configure TRDC. One peripheral must not be accessed by both Linux and the
   M core. Pinmux, clocks, DMA, interrupts, and mailbox channels count.
5. Package a product-specific signed firmware below `/lib/firmware`; do not
   reuse a `zephyr.bin` merely because it is staged for another board/core.
6. Verify on target: `lpcorectl status`; set firmware; start; check RPMsg;
   stop/restart; then measure current and wake behaviour with the board rails
   and intended wake source.

## Safety and proof

- Start/stop only after the DT and RDC/TRDC contract is reviewed; it changes
  live hardware ownership.
- An external MCU on UART is not the SoC CM4/CM33 and needs its own update
  path.
- A booting RPMsg demo is not a low-power claim. Use `mcu-low-power` for rails,
  IRQ wake audit, and current measurement.
- Do not claim support from kernel config alone. Proof requires a compiled DT,
  remoteproc state transition, functional IPC, and a board measurement.

## References

- Required project BSP feature contract: [dependency notes](dependency-notes.md)
- Sleep/wake measurement: `mcu-low-power`
- General BSP work: `embedded-engineer`

## Non-negotiables

- Evidence from boards/logs before claiming power savings.
- Respect fuse/OTP and debug-lock gates.
- Do not transpose one machine's profile proof to another.
