# Network and audio bench methods

These are reusable methods from a private board bring-up record, not that
board's profile, addresses, service names, measurements or provisioning policy.
Resolve the exact board/SoC/storage, image and component pins, schematic,
console/programming route, physical connections and recovery path privately.
An old address registry or multiple NICs does not establish current identity.
Do not perform a subnet ping sweep by default.

## Audio and VoIP

Check PBX registration and actual call state first, then the laptop/helper's
real capture/playback path, then board logs and metrics, before code or tuning.
A capture on a helper host is not a recording of the board's physical output;
record the actual taps and bridges. Do not force-recreate a service during an
active call. Make one relevant change per bounded test cycle. When measurements
plateau, inspect the real code path rather than continuing environment-only
sweeps. Use synthetic fixtures; sending or playing audio needs separate approval.

Keep source parity explicit when hotpatching: source revision, manifest and
component pins, copied artifacts and observed image differences. A successful
hotpatch is not clean OTA acceptance. Use [hotpatching.md](hotpatching.md) and
the existing [release ladder](ci-release-proof-ladder.md) for final evidence.

## Ethernet and control buses

A CPU fixed-link marked up does not prove front-panel switch health, physical
ports or DHCP. Check the actual topology, switch communication and external
packet path. ACKs from peer devices narrow the fault but do not prove the entire
bus is healthy. Silence or ENXIO may involve power, clock, reset, pinmux, address,
straps, wiring or software: establish evidence before declaring a hardware fault.

Straps are often sampled at reset; confirm the actual schematic, voltage,
polarity, sampling rules and approved profile before operations. Never copy
GPIOs, bus addresses or reset commands from another board.

## Recovery and final artifacts

Separate DEV and PROD builds and profiles. Do not relabel development artifacts
as production. Verify the exact production artifact identities and provisioning
evidence under the canonical [release ladder](ci-release-proof-ladder.md).
Irreversible fuse/key operations need their own classification, exact approval,
pre/post checks, wrong-key rejection and recovery evidence; a development
designation is not permission to burn fuses or weaken protections.

Resolve actual console, USB/OTG mode, boot device and storage identity before
recovery. No generic eMMC wipe recipe is supplied. This document neither
authorises hardware writes nor qualifies a production device or network.
