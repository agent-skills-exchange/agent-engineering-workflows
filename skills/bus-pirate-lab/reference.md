# Bus Pirate lab — reference

Dispatcher: [SKILL.md](SKILL.md).

## Required private lab profile

Identify the exact USB unit, serial interfaces, firmware lock,
pin assignments, permissions, attached DUT and actual adapters.
Historical port numbers, serials, inventories and firmware limits
remain private; do not transfer them to another bench. Verify
current on-device help and electrical limits before use.

## Helper (`bp6`)

Globals (`-p` / `--port`, `--settle`, `--allow-dangerous`) may appear **before or
after** the subcommand.

| Subcommand | Role |
|------------|------|
| `probe` / `info` / `volts` / `hiz` / `port` | Discovery + safe park |
| `binmode-port` | Print SUMP/binmode ACM |
| `quiet` / `loud` | Persist ANSI color+toolbar off/on via `c` menu |
| `selftest` | `~` in HiZ; wait for button + `PASS :)` / FAIL |
| `cmd …` | Raw CLI lines (blocks `W`/`$`/`~`/`reboot` unless allowed) |
| `i2c-scan` | `m i2c -s` + optional `W`/`P` + `scan` + teardown |
| `uart` | `m uart -b` (+ optional power/pullups; `--keep-mode`) |
| `spi` | `m spi -s` (default 100 kHz; verify actual firmware/device ceiling) |

## Serial rules (hard-won)

1. **Send `\r` only.** `\r\n` → `Invalid command: …`
2. Strip ANSI + live statusbar before parsing (`bp6` does this).
3. Abort stuck menus with **Ctrl-C** then `\r`.
4. Prefer **by-id `…-if00`** for CLI. Never send shell text to `…-if02`.
5. Humans: `tio` / `picocom` / `screen`. Agents: always `bp6`.

## Mode entry (scriptable)

| Goal | Command / helper |
|------|------------------|
| Help | `?`; `CMD -h` |
| Info / volts | `i` / `v` |
| HiZ | `m hiz` · `bp6 hiz` |
| I2C 400 kHz | `m i2c -s 400` · `bp6 i2c-scan …` |
| UART 115200 | `m uart -b 115200` · `bp6 uart --baud 115200` |
| SPI 100 kHz | `m spi -s 100000` · `bp6 spi --speed 100000` |
| Power | `W 3.3 50` / `w` |
| Pull-ups | `P` / `p` |
| I2C scan | `scan` (needs VREF + pull-ups) |
| Self-test | `bp6 selftest` (button; Space skips in human term) |

Prefer **names + flags**. Bare `m 5` still opens the numeric menu on this build.

### Pin map (confirm after mode change)

Function labels appear on the live toolbar / pin row. Example
mappings below must be checked against the actual unit/mode:

| Mode | IO0 | IO1 | Notes |
|------|-----|-----|--------|
| I2C | SDA | SCL | Pull-ups required (`P` or external) |
| UART | TX (BP→DUT RX) | RX (DUT TX→BP) | Cross TX/RX; see on-device `i` |
| SPI | (see toolbar) | … | CS active low default; `m spi -h` for CPOL/CPHA/CS |

**Never wire Vout to an IO pin.** Vout → DUT VDD only when using onboard PSU.

## Quiet vs loud

```bash
bp6 quiet   # c → ANSI color Disable → toolbar Disable → save
bp6 loud    # full-color + toolbar (human-friendly)
```

Persists in device config. Agents prefer `quiet`; restore `loud` before handing
the BP back for interactive use if the authorised operator wants colours.

## Logic analyzer (SUMP + follow-along)

Two complementary paths (share one capture buffer — **never both**):

| Path | Port | Host / UI | Helper |
|------|------|-----------|--------|
| **SUMP** (default) | `…-if02` / `ttyACM1` | PulseView / `sigrok-cli` driver `ols` | `bp6 binmode sump` · `bp6 la-sump` |
| **Follow-along** | CLI + binmode 4 | In-terminal `logic` graph; optional follow binmode | `bp6 binmode follow` · `bp6 logic start` |
| **CLI graph only** | CLI (`if00`) | `logic start/show/nav` | `bp6 logic …` |

**Not continuous streaming.** SUMP/PulseView fills a fixed buffer (~131k
samples) then stops — lower the sample rate for a longer wall-clock window.
Follow-along re-arms around each bus transaction (near-continuous for
command-driven bench work), still not an infinite Saleae-style stream. Stock
Ubuntu PulseView has **ols/SUMP only**; FALA→PulseView needs a patched build
(mostly Windows upstream). True streaming LA → dedicated hardware (e.g. Saleae).

### PulseView / sigrok (requires actual client/firmware qualification)

External clients: `pulseview` and `sigrok-cli`; see dependency-notes.md.

```bash
bp6 hiz
bp6 binmode sump          # persists; inspect actual configuration
bp6 la-sump               # print connect recipe + port
sigrok-cli -d ols:conn=$(bp6 binmode-port) --show
# → ols - Bus Pirate 6 … 8 channels; max samples 131072
sigrok-cli -d ols:conn=$(bp6 binmode-port) --samples 4096 -o /tmp/bp6-la.sr
```

PulseView GUI: driver **Openbench Logic Sniffer & SUMP compatibles (ols)** →
**Serial Port** → select the **binmode** ACM (`bp6 binmode-port`) → Scan.
Docs: [PulseView SUMP](https://docs.buspirate.com/docs/logic-analyzer/pulseview-sump/).

CLI (`if00`) can still run bus ops while SUMP captures on `if02`. Prefer **HiZ**
when using the BP as LA-only. BP6 has a second buffer for true pin capture vs
earlier hardware that sampled behind the IO buffer.

### Follow-along + `logic`

```bash
bp6 binmode follow        # warns: don't also use SUMP
bp6 logic -f 1000000 -o 8 info
bp6 logic start
# … bus ops on CLI …
bp6 logic stop
bp6 binmode sump          # restore SUMP when done
```

`logic nav` is interactive (human terminal). Base pin `-b 20` = follow-along
(see `logic -h`).

### Binmode menu (this firmware)

1 SUMP · 2 BPIO2 · 3 CH32V003 SWIO · 4 Follow-along · 5 Legacy flashrom/avrdude ·
6 IRMAN · 7 AIR capture — `bp6 binmode <name|number>`.

## Safe I2C bring-up

```text
GND  → DUT GND
IO0  → SDA
IO1  → SCL
Vout → DUT VDD   # only if using onboard PSU
```

```bash
bp6 i2c-scan --pullup --power 3.3 --current 50
# external VDD already present:
bp6 i2c-scan --pullup
```

Missing VREF/pull-ups → firmware aborts with explicit errors (not an empty ACK
list).

## UART / SPI stubs

```bash
bp6 uart --baud 115200 --keep-mode    # leave in UART>; human does bridge
bp6 spi --speed 100000 --keep-mode
bp6 hiz                               # park when done
```

`bridge` (transparent UART) exits via the **device button** — do not auto-start
from the agent; `bp6 uart --bridge` only prints that reminder.

Bus syntax (`[` `]` `r` `0xNN` …) works inside the active mode; chain with
`;` / `&&` / `||` per on-device help.

## Self-test / firmware

| Action | How | Notes |
|--------|-----|--------|
| Self-test | `bp6 selftest` | HiZ; press button (or Space in human term) |
| Bootloader | `bp6 cmd --allow-dangerous '$'` | Explicit authorised operator request |
| Reboot | `bp6 cmd --allow-dangerous reboot` | ACM drops briefly |

## Official automation notes

- Mode config files on storage (`bpi2c.bp`, …) can change prompts; prefer flags.
- Upstream sample automation:
  [BusPiratePythonAutomation](https://github.com/DangerousPrototypes/BusPiratePythonAutomation)
- Docs: [docs.buspirate.com](https://docs.buspirate.com/)

## Troubleshooting

| Symptom | Likely cause | Fix |
|---------|--------------|-----|
| `Invalid command` with blank/`\n` name | CRLF | Use `bp6` / `\r` only |
| Permission denied | not in `dialout` | `groups`; re-login |
| Opens but garbled | wrong ACM (`if02`) | `bp6 port` |
| Scan aborts VOUT/pull-up | no PSU/VREF | `W`/`P` or external |
| `speed out of range` on SPI | exceeds actual firmware/device limit | verify ceiling, then lower `--speed` |
| `unrecognized arguments: --settle` | old habit | globals OK anywhere now |
| Port busy | another terminal | `fuser $(bp6 port)` |

## Related

- Python/serial and optional capture clients: [dependencies](dependency-notes.md).
- [embedded-engineer](../embedded-engineer/SKILL.md)
- [qualified remote-lab access](dependency-notes.md#external-guidance)
- [qualified tool-selection guidance](dependency-notes.md#external-guidance)
