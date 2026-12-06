# Required LmP lab and build profile

These are reviewed procedures and historical family-specific examples, not a
flash kit or working hardware claim. The mandatory private profile supplies exact
board/SoC/storage identity, live approval, flash host, USB/UART ownership and power
route, signing/factory/TUF policy, current artifacts and hashes, tool versions,
recovery and enrolled update state. Host endpoints and credentials are not bundled.

Preserve the exact factory and security state. Erasing boot partitions is
destructive and is not justified by a past recovery. Device numbering varies;
the recorded examples are not a universal mapping for every board in that family.
No operation may run until the actual board/artifacts/partition profile and its
approved recovery are verified. Fuses/OTP and production transitions retain their
separate gates. The package authorises no device operation.

## Tool and helper closure

Prefer the reviewed uuu bundled with the exact matched programming target when
it exists and is qualified. A historical old-tool or hotplug problem is not an
automatic upgrade instruction; pin/review alternatives before use. Fioctl,
optional fastboot and KAS are independently provisioned tools, not bundled code.
Builds need the full pinned BSP/manifest/BitBake/toolchain/container contract on
the project-approved remote build host; never use the operator workstation as a
fallback or disable production signing to make a source test pass.

Named flash-imx95/fetch/partition-preflight/download helper interfaces are external
project tools whose implementations are not part of this source. The required
profile must supply their exact reviewed revisions, complete dependencies and
qualification before invocation. Do not invent replacements or mistake the
example CLI for a bundled executable. Actual board/serial/power keepers, sudo and
secret resolvers remain private infrastructure. Re-enrol SSH host keys through
the trusted recovery procedure; never disable host-key verification.

Historical notes contain invalid or unsafe commands as failure explanations.
They are not permission to execute them. Reconcile only the exact owned job/PID
when stopping stale flashing/serial work; no broad process-name kill is approved.
An active wrapper/service, tool OKAY or rootfs target alone does not prove a
successful boot, signed firmware identity or finalized OTA.

## CI log reduction

Use the separately qualified diagnostics owner for actual CI/event/download
adapters. Consume the authenticated terminal build event, fetch one complete
log in the approved context, extract the earliest meaningful BitBake ERROR and
nearby concrete cause locally, and return bounded evidence. Do not poll, upload
raw logs or infer the cause from a final generic tail. Normal CI remains fail-fast;
multiple-failure continuation requires an explicitly selected diagnostic run.
No diagnostics service, watcher or model/provider operation is bundled here.

The original embedded-engineer entrypoint, repo-policy and Foundries-CI links are
retained and remain unresolved until their complete reviewed source is migrated.
This is a publication gate, not a reason to create a stub or skip link validation.
