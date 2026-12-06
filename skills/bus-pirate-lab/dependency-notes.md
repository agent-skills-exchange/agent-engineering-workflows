# Bus Pirate source and operating dependencies

This package preserves the existing Python serial helper and general bench
methods. It is not an installed tool or a qualified unattended device controller.
Private serials, inventories, workstation permissions and dated firmware
measurements remain outside the public source.

The required private lab profile supplies exact unit/DUT ownership, board and
firmware identity, the CLI/binmode interface pair, serial permission, electrical
ratings, wiring, external supply state, recovery and live operation authority.
USB enumeration, a matching device name or a CLI option proves none of those.
Designated development-device work follows the actual principal's instruction;
production/customer devices retain their separate controls. No hardware is
opened by this package's offline tests.

## Runtime and optional clients

Use a project-qualified Python3.10+ and pyserial runtime. Linux by-id discovery
is implemented; other platforms are not claimed supported. The manifest declares
tools, not verified versions, an installer or a complete firmware compatibility
matrix. The helper is an ordinary Python source file; migration does not copy it
to PATH or install Python packages. Optional sigrok-cli/PulseView clients need
their own selected versions, `ols`/SUMP support and actual firmware qualification.
Check on-device help for the exact mode, pin mapping, clock ceiling and buffer.
The historical 625kHz ceiling and 131072-sample observation are not guarantees
for another firmware. SUMP and follow-along share a buffer, not continuous
streaming capacity. The hardware itself and its firmware are external dependencies.

## Known helper limits — no safety or authority claim

- Auto-selection chooses the first matching CLI and can fall back to another
  interface or `/dev/ttyACM0`; binmode discovery is independently first-match.
  It does not prove a unique unit or that two interfaces belong to the same
  unit. Live use requires an exact independently verified private binding;
  do not rely on defaults on a multi-device bench.
- Opening the port sends Ctrl-C/CR and clears input. Even `probe` can alter
  an existing session; do not treat it as a passive discovery operation.
- The inherited `--allow-dangerous` is only a parser override, never approval,
  authentication or a substitute for the live authority gate. No new approval
  switch is introduced. Raw-command checking looks only at the first token;
  chained or embedded device syntax is not a robust safety allowlist. Inspect
  complete commands under the actual hardware policy; do not claim blocked
  syntax makes another command safe.
- `_drain` extends its deadline when bytes arrive and retains received bytes;
  continuous output can defeat a nominal settle time. Self-test has its own
  timeout, not a universal process deadline or memory bound. Enforce the actual
  approved operation's deadline outside this helper before live use.
- Scan/UART/SPI routines print firmware responses but do not validate every
  prompt/error. Exit0 is not proof of mode entry, ACKs, wiring or electrical
  safety. The wrapper's `finally` closes the serial port, not a guaranteed PSU,
  pull-up or HiZ teardown after every exception. Existing supply/pull-up state
  may remain. Capture first-fault evidence and reconcile state before replay.
- Quiet/loud and binmode can persist configuration. Bridge/self-test require
  their actual human/button procedure. Sample power/current values are not
  approved DUT limits. Explicitly authorise energising the correctly wired DUT;
  do not back-feed externally powered rails or connect Vout to an IO pin.

These are retained-source limitations, not accepted residual risk for live use.
Resolve the affected limits and complete hardware qualification before unattended
operation. Publication of source alone never changes a host control or grants a
device operation. No live firmware, serial, GPIO or power test runs in CI.

## External guidance

Resolve remote-lab access and tool-selection through their actual qualified
optional owners at the task phase that needs them. Endpoint routes, access
credentials, signer controls and host-specific dependencies remain private.
The generic [embedded engineering](../embedded-engineer/SKILL.md) owner retains
hardware-document, first-fault, firmware-update, review and release distinctions.
Missing qualified guidance blocks the affected live operation, not source reading.

Assisted-by: Briar
