---
name: cannelloni
description: Understand and evaluate Cannelloni for lab CAN-over-IP links, including virtual-bus limits and reliable control testing.
metadata:
  agent-skills-exchange-dependencies: dependencies.json
---

# Cannelloni

Task-scoped knowledge for connecting a local SocketCAN application to a remote
physical CAN adapter. Not an always-loaded Briar core component or authority to
operate hardware, install software, change networking or send control frames.

## What it does

Cannelloni is an existing standalone SocketCAN-over-IP tool. Leave the physical
adapter and its USB driver on the hardware host; forward CAN identifiers and
payloads to a virtual SocketCAN interface near the application. This avoids
carrying USB transactions and their completion timing across a network.

Upstream: [mguentner/cannelloni](https://github.com/mguentner/cannelloni).
Standalone GPL-2.0 software; check licensing separately before distribution.
Verify the installed version and actual help/source before choosing flags.

## Transport choices

- UDP is low-overhead but does not guarantee delivery or ordering.
- SCTP is an optional reliable transport; availability depends on the build.
- TCP is reliable and ordered, but head-of-line blocking can delay fresh data.
  Current upstream TCP mode uses `-C s` / `-C c`, with `-L` / `-l` selecting
  the listener and `-R` / `-r` selecting the remote endpoint.
- A loopback-bound TCP listener can use an existing authenticated SSH forward.
  Cannelloni does not itself provide peer authentication or encryption.
  Preserve existing security controls; do not expose an unauthenticated CAN
  bridge on a LAN/public interface merely because the route includes a VPN.

## What forwarding does not prove

- A virtual interface has no physical bitrate, termination or bus-error state.
  Check those at the real adapter; report local bitrate as unknown/virtual.
- Local virtual-CAN echo or TCP delivery is not a device acknowledgement.
  Verify the controller's correlated response and actual resulting state.
  Forwarded frames injected into vcan can also carry local-origin flags; those
  flags alone do not distinguish application requests from remote replies.
- Local arrival times include network/queueing delay, not just wire timing.
- Reliable transport does not create transaction expiry or prevent stale writes.
  Verify buffering/reconnect behaviour for the installed version; do not assume
  UDP batching/timeouts or the `-x` option apply to TCP. Never silently replay
  a timed-out mode/save/firmware command after reconnecting.
- Forwarding is not a firmware/protocol fix. Test actual updates separately;
  do not use a lab bridge to hide a product regression.

## Comparison and acceptance

Use approved project setup, privilege and hardware procedures. Before moving
an adapter, finish/reconcile active transactions and preserve the initial state.
Prefer an existing authenticated connection and a non-root forwarding process;
keep the virtual interface visibly identified as a lab transport.

Verify no echo loop, exact IDs/payloads in both directions, real device identity,
correlated replies, unchanged sensor rates, and restoration after one mode round
trip. Keep captures finite and private. Separate kernel/socket drops from adapter
queue-overrun events: zero SocketCAN errors alone does not prove loss-free USB/IP.
Use device-scoped USB traces only to resolve that specific disagreement; follow
`usb-hardware-tracing` rather than broad capture.

Do not weaken product checks to make a virtual adapter appear physical.
Document transport failures and untested reconnect/deadline behaviour explicitly.

## Recovery and external dependency

Keep the actual host installation and recovery record private. This package
contains guidance, not Cannelloni itself. Retain the reviewed immutable
upstream revision and its licence separately; a recorded candidate is not
a tested build or redistribution clearance. No installer is bundled.

Assisted-by: Briar.
