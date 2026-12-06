# Retained RTT and complete bridge-capacity proof

Use for MCU retained/no-init RTT after reboot or layout changes, opt-in LTO
diagnostics, and controller-to-host capacity tests. Procedure, not lane history.

## Contract-first development

For a missing protocol or runtime capability, usually follow this sequence:

1. Locate the actual missing contract: wire format, correlation/replay rules,
   ownership, admission and device-state verification. Reuse unchanged evidence;
   do not patch around the gap with fabricated capability or success replies.
2. Implement a small opt-in policy against existing codecs/APIs. Keep default
   behavior unchanged. Separate portable state decisions from hardware I/O;
   mocks must report real failure cases, not silently supply known-good state.
3. Test valid transitions, malformed input, stale/duplicate/cross-session replies,
   timeout and partial failure. Require actual relevant device readback before
   APPLIED/success; for paired sensors verify both channels, not just one ACK.
4. Integrate with the existing single owner, persistence and admission lifecycle.
   Review exact build/artifact/partition provenance before deployment; never
   weaken a gate or start a second owner just to make an offline test pass.
5. Prove the matching candidate on hardware, then measure the real requested
   end-to-end workload. Portable tests and synthetic traces are intermediate
   evidence, not substitutes for physical delivery, timing or sustainable capacity.

This is a reusable development approach, not a new universal release gate or
authority grant. Use the lowest proof class that answers the current question,
while retaining every part of the principal's requested final outcome.

## Fresh RTT sessions

- A valid RTT ASCII ID is not proof of valid descriptors, buffer addresses or
  cursors. Retained/no-init memory can survive reset while a new ELF moves it.
- Prefer the existing firmware-owned initializer when the DEV profile requires
  a fresh session. SEGGER/Zephyr `CONFIG_SEGGER_RTT_INIT_MODE_ALWAYS=y` reconstructs
  descriptors/cursors; STRONG_CHECK can retain a valid ID with invalid descriptors.
  Review the actual library/configuration, not just the option's name.
- A fresh logical session does not require zeroing buffer storage. Bound reads
  using current descriptors/cursors and ring wrap; stale tails and inherited
  bootloader bytes are not current application evidence. Do not clear arbitrary
  target RAM through the debugger or treat an old RTT tail as a new boot failure.
- Test the actual library with valid-ID/invalid-descriptor and prior-session
  fixtures, then prove startup/reset on the exact physical candidate. A host
  regression does not establish physical fault causality; without a captured
  exception frame, label a suspected failure mechanism as a hypothesis.

## LTO and controlled deployment

- Treat LTO as a layout change. Compare software IRQ routes and vector entries,
  retained memory, diagnostic control symbols and the final artifact's footprint.
  Preserve control symbols through explicit build exclusions where required.
- ELF section flags alone do not prove effective memory permissions: inspect
  load segments and actual MPU settings. Existing DEV RWX exceptions are risks,
  not production qualification; do not silently weaken protection.
- Bind the exact build and signed binary to an owned erase envelope. Unknown
  nonblank flash sectors are not free space. Keep MCUboot, partitions, keys,
  guards and vendor clock limits intact; verify readback and bounded startup.

## Capacity and complete delivery

- Calibrate recorder response at idle, partial and saturation reference loads.
  Report window length, thread matching, stack minima and missing ISR attribution.
  Response calibration is not absolute CPU accuracy or bridge-capacity proof.
- Measure CPU, queue high-water/drop counts, per-node freshness, latency,
  southbound and northbound wire utilisation, and host-received acquisitions.
  Bind ingress and egress to source sequence/session and acquisition timing;
  account for wraps, resets, loss, duplication and reordering end to end.
- Latest-value snapshots can repeat or overwrite acquisitions. Matching pressure
  values or aggregate counts cannot prove every source sample reached the host.
  Prove one-node complete delivery before scaling; do not extrapolate a fixed
  slot/board limit away or activate persistent epoch/storage without its gates.
- Separate theoretical wire arithmetic, measured source-only simulations,
  synthetic packet-processing stress, and physical fresh-pressure delivery.
  Record actual board count, rates/mix, duration and load-generation method.
  More physical boards or synthetic on-bus traffic need matching signed scope.

## Project-specific development recovery

Use the actual private project's current development recovery
preference and live signed coverage. A waiver for one project is
not transferable to production or another device/project. Preserve
dirty source, exact diffs/build/config/artifact identity, existing
evidence/backups and bounded flash ownership/readback/startup.
If signed coverage still requires backup/rollback, obtain its
proper amendment before departing; never modify predecessor bytes.

Actual-library fixtures, IRQ-checker and physical recorder receipts
remain with the private owning project. Reuse unchanged evidence;
do not import a transcript or rerun unrelated proofs.
