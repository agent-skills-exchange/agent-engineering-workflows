# Embedded engineer — remote debugging

Read this when iterating directly on a board over SSH instead of waiting on CI
time immediately.

## Default loop

1. Confirm identity and current state.
2. Run one bounded command bundle or helper script.
3. Apply the smallest board-side change that can prove the hypothesis.
4. Verify immediately after the change.
5. Record what changed on the board before moving on.
6. If the loop is slow, identify the slow step and choose a faster command or
   proof path before repeating it many times.

## Preflight

Check only what you need to avoid debugging the wrong target:

- host / board identity
- active image / target if relevant
- key service or container state
- whether the board is already in a modified bench state

## Command shape

Prefer:

- one multiplexed SSH session
- one batched remote command/script where practical
- bounded logs and state checks
- the smallest command shape that answers the question

Avoid:

- many small round-trips
- unbounded log streams (host pull *and* DUT `printk`/`LOG_*` floods —
  `serial-log-skews-bench`)
- repeated rediscovery of the same board state
- silently rerunning a slow loop without changing the command shape

## Change types

- state/log check only -> no source action yet
- temporary runtime proof -> hotpatch / override
- persistent fix -> reflect the same change in tracked source before closing

## Verification after change

Verify right away with a concrete signal:

- log line / state transition
- metric / peak / counter
- service/container health
- short repro step showing the behavior changed

Do not treat a restart alone as proof.

## Timing awareness

Treat loop duration as a debugging signal:

- if a command bundle is slower than expected, say which part is slow
- prefer helper scripts, board-side batching, or cached state checks over
  repeated manual round-trips
- if a bench question can be answered faster than waiting for CI, stop and use
  the bench proof first
- for long waits, make the mode explicit: babysit or stop-and-report

## Restore path

Before risky changes, know how to get back to baseline:

- remove override
- restart/recreate service
- restore known-good file or container state
- reboot only when simpler resets are insufficient

## Scope boundary

Remote-debug proof is not OTA/factory sign-off. It answers "does this fix the
behavior on this board right now?" not "is this shipped correctly yet?".

## LinkServer / FRDM flash

When the requested development task and verified device/host scope
cover flashing, use the actual qualified lane helper rather than
handing the covered operation back to the human. Mere USB presence,
a named lab role or this procedure is not authorisation.

- Resolve the actual board/probe/flash-host and helper revision from
  the private profile; never reuse an archived serial or host alias.
- With multiple MCU-Link probes, select the exact enrolled probe
  through the qualified helper's PROBE selector/LinkServer --probe.
- LinkServer probe <serial> wiretimedreset 100 is nRESET only, not
  POR. Verify command semantics against the installed version.
- USB POR requires the actual qualified port/topology and explicit
  scope for every affected device; a ganged hub can reset others.
  No universal uhubctl command or private power adapter is bundled.
- Do not leave a probe holding nRESET. Helpers must detach after
  load; release plus DTR may be needed for CDC/ACM output.
- Open the actual application TTY, not merely MCU-Link VCOM
  showing MCUboot. Under load CDC/ACM can drop lines; counters are
  not interchangeable with live printk evidence.
- Verify the named FRDM and bounded startup/console. Development
  reflash proof is not product-silicon or field-recovery proof.

Transport/probe inventory, power and Hosted-OTA order remain with
the separately qualified private host/update profile described in
[dependency notes](dependency-notes.md#task-scoped-external-guidance).
