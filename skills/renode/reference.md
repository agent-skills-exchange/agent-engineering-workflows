# Renode — how-to

Dispatcher: [SKILL.md](SKILL.md).

## Select a qualified runtime

Use the actual approved pinned Renode, Python/Robot runner and
dts2repl toolchain in an isolated source-test workspace. Verify
their real version, integrity, licence and platform contracts.
Historical mutable-nightly downloads and package versions are
not a current installer. This package installs or fetches none.
Python requirements come from the selected runner, not an
inference about annotation syntax. See dependency-notes.md.

## dts2repl

```bash
dts2repl --loglevel warning -o board.repl build/zephyr/zephyr.dts
```

Need `-o`. Redirecting stdout can yield an empty file.

Check: `cpuType` (`cortex-m7` vs `cortex-m33`), UART model `UART.NXP_LPUART`,
RAM (HyperRAM @ `0x38000000` on FRDM-IMXRT1186). Most of the SoC will be
`Tag`s — tags are not models.

## NXP XIP VTOR

`LoadELF` often sets `PC=0` / `SP=0` because flash starts with a boot header
(`CONFIG_NXP_IMXRT_BOOT_HEADER`, `CONFIG_IMAGE_VECTOR_TABLE_OFFSET=0x1000`
is the **ROM IVT**, not the Cortex-M table).

Find the real table: in the LOAD segment at flash base, search for the ELF
entry point (Thumb bit set) as the **second word**; the word before is SP
(must land in RAM: RT1170 SDRAM `0x8000…`, RT1186 HyperRAM `0x3800…`).

Derive actual addresses from the exact selected ELF and board
map. Historical per-build register values are not defaults.

Robot after `LoadELF`:

```robot
    Execute Command           cpu0 VectorTableOffset ${VTOR}
    Execute Command           cpu0 SP ${SP}
    Execute Command           cpu0 PC ${PC}
```

Adjust addresses per ELF. Helper: [scripts/find-vtor.py](scripts/find-vtor.py).

## Robot template

```robot
*** Settings ***
Suite Setup                   Setup
Suite Teardown                Teardown
Test Setup                    Reset Emulation
Test Teardown                 Test Teardown
Resource                      ${RENODEKEYWORDS}

*** Variables ***
${UART}                       sysbus.lpuart1
${REPL}                       @/path/board.repl
${ELF}                        @/path/zephyr.elf

*** Test Cases ***
Should Print Hello World On LPUART1
    Execute Command           mach create
    Execute Command           machine LoadPlatformDescription ${REPL}
    Execute Command           sysbus LoadELF ${ELF}
    Execute Command           cpu0 VectorTableOffset ${VTOR}
    Execute Command           cpu0 SP ${SP}
    Execute Command           cpu0 PC ${PC}
    Create Terminal Tester    ${UART}
    Start Emulation
    Wait For Line On Uart     Booting Zephyr OS    timeout=30
    Wait For Line On Uart     Hello World!         timeout=15
```

```bash
# Use the qualified runner and explicit actual-image variables.
# Supply REPL, ELF, VTOR, SP and PC through its validated contract.
renode-test hello.robot
```

Pass: Robot **OK** and UART contains `Booting Zephyr OS`. Fail in `clock_init`
= missing CCM/ANATOP — record the PC (`addr2line`) and stop.

## When native_sim is still OK

- Pure host unit tests / TAP that never claimed to be the flash ELF.
- A target the selected Renode model cannot boot, with the exact gap recorded.
- Still label proof **`native_sim`**, never `renode`.

## Private project integration

Actual firmware/board/probe mapping, exact-image hooks, mesh
configuration, historical reports and measured outcomes remain
in the qualified private profile. Tests that patch flash, alter
PC/control flow or fabricate HCI completion are explicitly
hooked simulation, not unmodified execution or RF proof.

## What Renode does not prove

ELE/EdgeLock, FlexSPI timing, e-ink waveforms, RF PHY, analog PMU, HAB/AHAB,
Foundries/Mender on silicon, NETC Ethernet until modelled.

## CI

Prefer self-hosted (`github-self-hosted-runners`). Upstream action:
[antmicro/renode-test-action](https://github.com/antmicro/renode-test-action).
Cache the portable tarball; do not rebuild Renode from source on every PR.
