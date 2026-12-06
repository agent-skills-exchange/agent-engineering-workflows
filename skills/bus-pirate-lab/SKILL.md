---
name: bus-pirate-lab
description: >-
  Drive Bus Pirate 5/6 over USB CDC for bench protocol debug (I2C/SPI/UART
  scan, power, pull-ups). Use when BP6/ttyACM Bus Pirate is connected…
disable-model-invocation: true
metadata:
  agent-skills-exchange-dependencies: dependencies.json
---

# Bus Pirate lab

**Need-band:** safety — prove wiring/protocol on the bench before blaming
firmware.

Agent-friendly driver for **Bus Pirate 6** (BP5 firmware family). Prefer `bp6`
over raw `screen`/`minicom` so line endings and ANSI do not corrupt the CLI.

## Defaults

- CLI port: `/dev/serial/by-id/usb-Bus_Pirate_Bus_Pirate_6_*-if00`.
  Binmode/SUMP: `*-if02` (`bp6 binmode-port`) — PulseView/`sigrok-cli` **ols**
  driver only; never send VT100 there. SUMP vs follow-along share one buffer.
- **Line end = CR only** (`\r`). CRLF makes every command invalid.
- Start/end in **HiZ**. Enable PSU (`W`) / pull-ups (`P`) only when energising
  a DUT is intentional.
- Named modes + flags: `m i2c -s 400`, `m uart -b 115200`, `m spi -s 100000`.
- Agents: run `bp6 quiet` once per device (disables ANSI/toolbar). Humans can
  `bp6 loud` afterward.
- Docs: [docs.buspirate.com](https://docs.buspirate.com/) — on-device `?` / `-h`
  beat stale notes.
- Resolve the actual unit, firmware, adapter inventory, wiring,
  permission and power limits from the required private lab
  profile; no inventory or device entitlement is bundled.

## Fast path

Examples only, after exact device/DUT identification, wiring and
live operation authority. Even probe opens interrupt the CLI;
quiet/loud/binmode can persist device configuration. The helper
is preserved source, not a qualified unattended safety gate.
Read [dependency and safety limits](dependency-notes.md) first.

```bash
bp6 probe
bp6 quiet                         # once; cleaner agent logs
bp6 selftest                      # press BP button when prompted
bp6 la-sump                       # PulseView/SUMP recipe + binmode port
sigrok-cli -d ols:conn=$(bp6 binmode-port) --show
bp6 i2c-scan --pullup --power 3.3
bp6 uart --baud 115200 --keep-mode
bp6 spi --speed 100000 --keep-mode
bp6 cmd 'v' --settle 1.5          # globals OK before or after subcommand
bp6 hiz
```

Helper: [`scripts/bp6`](scripts/bp6) is bundled source, not installed on PATH. `BP6_PORT=` is a
port override, not verified device identity or authority.

## Workflow

1. `bp6 port` / `lsusb` → `1209:7331`.
2. `bp6 probe` — firmware, S/N, mode.
3. Wire GND first; protocol pins; Vout only if using onboard PSU (**never** Vout→IO).
4. Enter mode with flags; avoid interactive menus when scripting.
5. Optional `W`/`P` → ops → `w`/`p` → `m hiz`.
6. Evidence = cleaned transcript. A scan that aborts on missing VREF/pull-ups is
   a power/wiring result, not an empty bus.

## Non-negotiables

- Park with `w` + `m hiz` unless the authorised operator asks to leave power on.
- No `$` / `~` / `reboot` without explicit ask (`bp6 selftest` or
  `--allow-dangerous`).
- Match prompts exactly (`HiZ>`, `I2C>`) — no substring status parsing.
- `bridge` / button self-test need a human at the bench.

## Pointers

- Pin maps, SUMP, recipes, troubleshooting: [reference.md](reference.md)
- [qualified remote-lab access](dependency-notes.md#external-guidance) · [embedded-engineer](../embedded-engineer/SKILL.md)
