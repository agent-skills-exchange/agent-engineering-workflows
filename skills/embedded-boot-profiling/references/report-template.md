# Embedded boot profile report template

## Identity and method

- Board and product role
- Image/target, kernel and boot-firmware identities
- Reset class and whether shutdown time is excluded
- UART transport, ownership check and timestamp source
- Persistent boot environment and temporary overrides

## Milestones

Record raw samples plus median or range. Keep bootloader host timestamps and
kernel/systemd monotonic timestamps visibly distinct.

| Milestone | Samples | Baseline | Notes |
| --- | --- | --- | --- |
| Reset to first intentional frame | | | |
| Reset to kernel entry | | | |
| Kernel to early Linux frame | | | |
| Kernel to shell active/visible | | | |
| Kernel to network usable | | | |
| Kernel to application ready | | | |
| Kernel to formal target | | | |

## Critical path and A/B evidence

For each candidate, record the original condition, single test change, measured
delta, functionality retained, cleanup and recovery command.

## Risk-ranked backlog

Separate product readiness from diagnostic convenience. State security,
recovery, OTA, networking, storage and display-handoff risks explicitly.

## Acceptance

Require repeat measurements, no bench overrides, cold boot, application first
frame, OTA deployment and rollback/recovery proof before calling a source
optimisation shipped.
