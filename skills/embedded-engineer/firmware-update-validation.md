# Firmware-update bring-up and acceptance

Use for a first MCUboot/MCUmgr/Mender path, a new host updater or an unexplained
upload timeout. Reuse existing verified evidence; these checks are preparation
for the required test/review, not a second parallel process. Scope all device
and debugger actions to existing live authority.

## P0 development bench versus field recovery

Apply [lightweight development testing](dependency-notes.md#development-bench-policy)
before selecting checks below. For designated reprogrammable development boards,
establish a known compatible baseline rather than requiring preservation or
reconstruction of the previous installation. Old-image recovery artifacts are
not a default bench gate; the known build can be programmed again after failure.
Keep actual writable-region/bootloader compatibility and protected data/security
checks. A known baseline must boot and communicate before its dependent tests.

The recovery-image/current-image expectations below apply to the selected
deployment contract, particularly field/customer preservation; they must not
silently add historical recovery requirements to a development-bench task.
Test the real update/cancel/disconnect/rollback behavior and record failures.
If automatic rollback fails, reprogramming restores the bench, not a passing
rollback result. Capture the useful fault evidence, batch repairs and rerun the
affected tests; do not turn every first bench test into full release qualification.

## P0 preserve upgrades from supported older firmware

Firmware and updater changes must not break the update path from supported older
firmware. Treat compatibility as part of implementation, not a check postponed
until after flashing. This includes host tools, controller and sensor firmware,
bootloaders, image/slot formats, authentication, startup/bootstrap, discovery,
control and telemetry—not just accepting the image transfer.

**Improve the protocol; preserve the upgrade path.** This is not a freeze on
the update protocol or a ban on changing it. Under Kaizen/TWP, improve observed
weaknesses with the smallest verified change. Evolve protocols using explicit
version/capability negotiation, compatible handling or an ordered bridge release
as needed. Keep supported older installations able to reach the new version and
continue updating; never confuse compatibility with retaining a known defect.
Do not turn that improvement into unrelated support tooling or a larger process.

- Identify the installed versions and capabilities needed for the proposed
  transition. Check old-to-new and every required intermediate mixed-version
  state, including reboot and interrupted updates. Use explicit compatibility
  metadata or verified protocol support; a version number alone is not proof.
- Where peers must change together, provide and verify a workable upgrade order
  or bridge release before updating the dependent device. For example, deploy
  controller bootstrap support before a sensor that requires that bootstrap;
  never strand it unable to rejoin discovery or receive its next update.
- Reject incompatible or unknown required capabilities before erase, activation
  or the first other write that would break the supported path. Explain the
  required prerequisite. Never bypass signatures, authentication, replay
  protection or rollback policy, or add automatic insecure fallback to make an
  old peer work. An intentional support withdrawal needs the principal's explicit
  migration decision and a documented viable path, not a silent break.
- Batch the smallest decisive cases: a representative supported older baseline
  through the real update path, necessary mixed-version states, and an
  incompatible combination rejected before harmful writes. Verify expected
  running identity, boot confirmation, rejoin/discovery, normal communication
  and ability to update again; exercise affected interruption/recovery behavior.
  Reuse unchanged source-bound evidence. Transfer ACK or two new versions
  working together does not prove backward compatibility.
- Keep development testing lightweight. Reprogramming can restore a designated
  bench device, but cannot turn a broken customer upgrade path into PASS. Do not
  reconstruct every historical installation or build a new matrix framework;
  record the supported paths actually proved and any remaining gaps.

## Separate the updater from release identity

Apply [project capability classes](dependency-notes.md#execution-location-and-release-policy).
Recoverable DEV work needs no advance old-image snapshot or rollback feature.
Production/field recovery and product-required rollback are different acceptance
contracts. Keep supported old-to-new and continued-update paths for OTA/bus work.
Capture useful failures, then reprogram a designated bench when appropriate;
that restores testing, not proof that a field recovery test passed.

Follow [reusable deployment logic](dependency-notes.md#task-scoped-external-guidance):
the updater should normally be version-independent, while a validated manifest
binds the exact candidate, target and relevant running-image expectations.
Include a recovery image only when the selected product/production contract
requires one; unknown bench firmware is not a historical reconstruction task.
Keep device/transport and bootloader/slot compatibility checks in the reusable
mechanism; validate supplied expectations against the actual device and signed
artifacts. Do not turn a stale qualification script into a new deployment by
blind version/hash replacement, or remove safety checks to make it generic.

Test the actual manifest-consuming path before live use: wrong target or image,
unexpected running image, contract-required recovery, malformed/unsupported
manifest and approval mismatch must fail before the relevant write. Preserve
maintenance/quiescence, exclusive ownership, staging verification, bounded boot,
confirmation and contract-required rollback/reconciliation gates. A new version must not reuse an
old operation receipt or imply renewed authority. Retain the old qualification
and failed-operation evidence unchanged.

## Prepare before the live write

1. Prefer an established compatible client/library over a partial protocol
   implementation when it meets the constraints. Apply the existing
   open-source-standards skill; do not install dependencies without coverage.
2. Check the pinned device implementation, including encoder defaults and
   transport limits. Add literal upstream or captured wire fixtures independent
   of the host's own encoder. Encoder/decoder round trips alone cannot establish
   interoperability. For CBOR, exercise the map/array forms the peer emits,
   nested errors, truncation, invalid breaks, duplicate keys and finite limits.
3. Calculate complete first and subsequent request sizes: protocol headers,
   image length/hash metadata, encoding expansion, CRC, fragment headers and
   terminators. Compare with actual MTU, UART/shell rings, fragment pools and
   scheduling behaviour. A burst can consume all fragment buffers before the
   consumer runs. A short control command is not a bulk-transfer proof.
4. Identify the worker that executes CBOR, flash, hashing and callbacks. Apply
   [stack safety](stack-safety.md): static evidence, full-path runtime
   measurement, supported guards and a justified margin. Do not assume a
   library's default workqueue stack fits the selected features.
5. Reconcile a reused helper's assumptions with the accepted bench state:
   exact device/port/host, power, probe, CAN acknowledgement, network profile,
   image/session and update ownership. Do not weaken checks to accommodate a
   stale expectation or turn off a healthy bus merely because old code says so.
6. Prepare one complete review candidate. Include the implementation behind
   delegated behaviour such as upload-slot selection and rollback protection,
   not just declarations or a caller. Make artifact-derived region/slot/stack
   evidence inspectable within the reviewer's permitted snapshot; omit private
   configuration and credentials. Compile generated remote scripts and test
   wrapper completion/error handling locally before costly or physical work.

## Diagnose a timeout before choosing a repair

- Distinguish host/route failure, missing USB device, protocol rejection,
  controller fault and slow operation. Check the narrow evidence needed for
  that distinction. A larger timeout or buffer is a hypothesis, not a fix.
- Capture a bounded sanitised protocol/error record before discarding input
  or raising. Preserve request identity, phase, offset, response/error and
  current receipt. Never put credentials or arbitrary memory dumps in context.
- If ordinary commands also stop replying, investigate device health before
  another upload. Use retained faults or an authorised independent diagnostic
  route when the failed transport cannot carry its own crash log. Preserve
  fatal reason, thread, exact ELF and valid exception/register evidence.
- Save useful diagnostic output before classifying command errors. Report the
  original workload error separately from cleanup failures. An already-running
  CPU during a resume check must not erase the captured fault evidence; only
  treat that exact state as running after checking what the tool reported.
- Debugger halts must be bounded and have a known resume/containment path.
  Do not reset or write firmware just to remove the symptom. After a fatal
  event, preserve evidence and establish a known recovery state before testing.
- Do not replay an uncertain upload. A permitted new attempt needs a concrete
  correction, reconciled target state and a distinct receipt preserving the
  original failure. Respect monotonic state and remaining grant limits.

## Complete the actual acceptance test

In one bounded operation where possible: validate identity/health, enter the
approved maintenance state, upload the full distinct signed image, verify
staging, record stack headroom before reset, observe USB/device reattachment,
verify the expected running image and health, confirm it, exit maintenance,
and verify required transport state. Keep acquisition/update exclusion intact.
An upload ACK, boot smoke or cloud success marker alone is not completion.

Use the product's required interrupted, rejected-image, rollback and normal
runtime tests. Report each proof separately; Linux success does not prove
Windows, and one successful path does not establish every error path. Record
gaps explicitly rather than silently expanding the claimed release status.

## Keep the work short without losing evidence

- After a definitive failure, make the correction before another paid review
  or live attempt. Batch related diagnostics in a saved helper when useful.
- Use completion events and bounded completion waits. Avoid sequences of tiny
  model-driven waits/status reads. Keep the one required startup validation.
- Reuse unaffected tests and source-bound review sections where the configured
  gate supports it. Never forge clean coverage or weaken a required exact-source
  gate; identify a missing carry-forward capability instead of bypassing it.
- A documentation/branding-only change can preserve functional test evidence
  when its lack of behavioural effect is established. Keep artifact hashes and
  the exact change explicit; check the user's settled branding before handover.

Assisted-by: Briar.
