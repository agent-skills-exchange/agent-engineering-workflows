---
name: renode
description: >-
  Run Zephyr MCU tests in Renode on the flash ARM ELF (not native_sim).
  Use for i.MX RT UART smoke, Robot CI, or dts2repl platforms.
disable-model-invocation: true
metadata:
  agent-skills-exchange-dependencies: dependencies.json
---

# Renode

**Need-band:** freedom — test the flash ELF without a board queue.

Antmicro [Renode](https://github.com/renode/renode): full-system sim, shared
virtual time, Robot tests. **Default Zephyr MCU test runner** (signed-off
`renode-before-native-sim`). `native_sim` only when Renode cannot boot that
board. Never promote `renode` → FRDM/EVK.

## Defaults

- Resolve the exact approved Renode, Python/Robot and dts2repl
  source/runtime locks from the required private project profile.
  No mutable nightly, local install path or inherited dependency
  version is a qualified portable default. See
  [dependencies and model limits](dependency-notes.md).
- Platform: `dts2repl` from the **board** build `zephyr.dts` (not `native_sim`).
- Console: `zephyr,console` UART (RT1170 `lpuart1` @ `0x4007c000`; RT1186
  `lpuart1` @ `0x54380000`).
- Proof class: **`renode`**. A UART boot line is only a boot-smoke signal, not complete
  functional, security or timing acceptance.

## Workflow

1. `west build -b <real-board> samples/hello_world` (or product app).
2. `dts2repl -o board.repl build/zephyr/zephyr.dts`.
3. Set Cortex-M **VTOR / SP / PC** from the ELF (NXP boot header ≠ vector
   table). Recipe: [reference.md](reference.md#nxp-xip-vtor).
4. Robot: `Wait For Line On Uart    Booting Zephyr OS` then app banner.
5. If `dts2repl` Tags leave you in `clock_init`: write **PythonPeripheral**
   models from CMSIS/TRM (`request.IsInit` / `IsWrite`, not `Type=="Read"`).
   Example: `scripts/rt118x_anatop.py`. Sticky `0xFFFFFFFF` Tags fail PFD
   waits that need STABLE to *toggle*. M33: `numberOfMPURegions: 16`.
   The included ELE S3MU and FlexCAN register stubs only unblock
   selected firmware paths; they do not implement enclave crypto
   or qualify CAN/PHY/ENETC behaviour.

## Source coverage, not new runtime results

Included platform/model examples cover selected RT118x, MCXW23
and MCXN947 console/peripheral paths. Historical board-pass tables,
private firmware tests, exact-image PC/HCI hooks and saved reports
stay private. Source and mocked-model tests are not fresh Renode
runs. State every stub, synthetic response and execution hook
before interpreting results. Hooked/modified execution cannot
be called unmodified-firmware or real-controller proof.

## Non-negotiables

- Same ELF you would flash. Host `native_sim` ELF is a different class.
- `renode` ≠ FRDM/EVK/custom. Pattern `renode-before-native-sim`.
- Do not flash, reset or operate lab hardware as part of a
  simulator task without the principal's explicit device scope.
- Verify support in the exact selected Renode source; a dts2repl
  skeleton or advertised family name is not complete SoC support.
- Linux application-processor proof needs the selected supported
  emulator or silicon; do not infer it from these MCU models.
- CI: `antmicro/renode-test-action` on **self-hosted** runners when added.

## Pointers

- How-to + Robot template: [reference.md](reference.md)
- Zephyr ladder: [zephyr-imx-rt-project](../zephyr-imx-rt-project/SKILL.md)
- CI runners: prefer self-hosted (rule `memory-preference-github-self-hosted-runners`)
