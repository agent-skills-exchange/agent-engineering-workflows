---
name: usb-hardware-tracing
description: Capture and decode bounded, device-scoped USB traces to diagnose hardware, firmware and host-driver behaviour.
metadata:
  agent-skills-exchange-dependencies: dependencies.json
---

# USB hardware tracing

Use when a USB device's raw traffic can resolve a concrete hardware/protocol
question, especially when application output and driver diagnostics disagree.
This skill uses existing tracers; it does not install a new kernel tracing driver.

## Choose one observation

1. Name the device, host, question, controlled action and finite capture window.
   Reuse saved evidence before repeating hardware work. Establish whether the
   requested transition still exists; an already recovered device cannot show
   an earlier transition. Fault injection requires its own explicit selection.
2. Identify the exact USB device using the product's normal identity checks,
   vendor/product IDs, physical path, bus and current device address. Addresses
   can change on reconnection. Preserve exclusive bench/resource ownership.
3. Follow [log-analysis](dependency-notes.md#external-guidance) for a bounded
   reduction plan. Capture raw USB alongside application/bus traffic and host
   state, using timestamps that can be correlated. Cached driver counters are
   not fresh hardware measurements merely because they were queried again.
4. Use [Linux usbmon](references/linux-usbmon.md) on Linux. Other platforms need
   their own verified capture procedure; do not claim Linux proof for Windows.
   Never silently enable system-wide tracing or capture another USB device.

## Run and stop safely

- Record initial module/interface/power state. Check required diagnostic access
  without broadening privileges. Loading a diagnostic module is not permission
  to patch a device driver, relax security or change transport settings.
- Apply a validated capture filter for the intended device, not merely an
  entire USB bus. No capture first/filter later when unrelated devices might
  carry credentials or private data. If isolation cannot be verified, stop.
- Use an enforced finite process deadline and a forced-stop/reap fallback.
  Validate actual packet arrival once before the selected hardware action.
  A running wrapper or an empty capture file is not proof tracing works.
- Reuse the project's normal power/debugger/firmware gates. Do not create a
  fault, power-cycle, send commands or reset counters just to improve a trace
  unless that particular action was selected and authorised.
- Keep traces private. Release temporary clients/locks and restore only tracing
  setup introduced for this run. Leave the working device interface up unless
  the selected test requires otherwise. Do not remove pre-existing tracers.

## Decode what was actually transmitted

1. Validate capture format/link type, byte order, complete record boundaries,
   selected device addresses, packet/URB status and captured-versus-declared
   lengths before assigning field meanings. Keep malformed records visible.
2. Derive layouts from the exact relevant protocol/firmware/driver source.
   Account for endpoint, direction, submission versus completion, timestamps,
   variable lengths and optional fields. Do not decode a field absent from the
   declared record just because bytes remain in the transfer buffer.
3. Test the reducer on the smallest valid record, optional/missing fields,
   truncation and representative interleaving. Mark unavailable values unknown,
   never zero. Compare raw records, host decoder behaviour and application
   results in time order; correlation alone is not causation.
4. Retain raw evidence, reducer/source identity, concise findings and limits in
   the owning project. A forced-stop capture may retain decisive valid records
   but lacks a clean completion/drop-statistics claim. Recover evidence before
   deciding whether another hardware run is needed.

Keep functional success separate from reporting correctness and acceptance.
A proved reporting defect does not waive a test, prove zero physical errors,
or authorise a driver change. Follow the existing review/approval gates for any
proposed fix. Related skills: [poka-yoke](dependency-notes.md#external-guidance),
[preferred-tools](dependency-notes.md#external-guidance),
[ops-security](dependency-notes.md#external-guidance).

## Dependencies and recovery

Read [dependency-notes.md](dependency-notes.md) for the actual host,
canonical external guidance and separately maintained protocol reducers.
Private recovery records and raw traces are not bundled.

Assisted-by: Briar.
