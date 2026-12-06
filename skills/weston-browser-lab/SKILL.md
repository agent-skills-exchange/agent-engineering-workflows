---
name: weston-browser-lab
description: Diagnose a qualified development Weston kiosk using deployed touch policy, physical traces and scoped screenshots.
disable-model-invocation: true
metadata:
  agent-skills-exchange-dependencies: dependencies.json
---

# Weston browser lab

Preserve the deployed system under test: do not encode a known-good rotation,
range, inversion or calibration that conceals a product fault. Resolve actual
board/host/service/socket/display ownership, SSH identity and recovery in the
private project. No board address or credential default is supplied.

The real [input helper](scripts/remote_input.py) is bundled unchanged as source.
It is not a complete remote lab installation. The existing private SSH/capture
wrapper is retained privately: it uses a private sudo credential, service/user
bindings and shared capture paths. No generic fake replacement is provided.
Read [dependency-notes.md](dependency-notes.md) before any attempted use.

## Evidence boundary

1. Establish exact authorised development target and one concrete test. Preserve
   the active product configuration and independent physical acceptance.
2. Resolve exact touchscreen event, kernel axes and allowlisted udev policy.
   Prefer an explicit --source-device, not first-device discovery.
3. If specifically approved, verify a virtual clone and inject one selected
   action. probe-clone is not read-only: it creates a uinput device, writes a
   temporary udev rule and reloads rules. Host-policy changes need exact scope.
4. Compare one physical corner/centre trace with the synthetic event and a
   privacy-scoped screenshot/bench observation. Never poll screenshots.

The helper starts at Linux input. It exercises udev/libinput/Weston/application
behaviour but not the physical controller, bus, IRQ or kernel-driver path.
A synthetic pass plus physical failure narrows the boundary, not the root cause.
Do not claim fixed until the source-configured image and physical touch pass.

## Input and capture

The source provides probe-clone, tap-raw, tap-normalized (0..1000 per kernel
axis), swipe-raw (0.05..5 seconds) and key. It uses actual min/max and clones
WL_OUTPUT, LIBINPUT_CALIBRATION_MATRIX and ID_SEAT when present, without adding
a known-good transform. Raw and normalized input do not mean physical display
coordinates; actual compositor mapping still applies. Read the limitations.

Input mutates the UI. No purchases, authentication, consent or unseen activation
without the exact authority. Before an uncertain/consequential control, capture,
identify, act once and capture once to verify using the qualified capture owner.
Keyboard navigation is not a fallback for blindly activating an unseen control.

Weston screenshot debugging requires an already-qualified development image and
the actual debug protocol. Never enable debug-tweaks, hotpatch --debug, expose
DevTools/uinput/screenshot ports or weaken production controls for convenience.
An existing --debug argument alone does not establish development designation.
Use the approved SSH route, compositor-owned capture and exact output/config
identity. A global last transform or first socket cannot prove multi-output
orientation. Captures/physical traces remain private unless separately approved.

Preserve linker isolation when a separately approved hotpatch is involved:
never redirect global libraries to another deployment. Use the existing
[hotpatching guidance](../embedded-engineer/hotpatching.md) and actual loader/
process evidence. This source migration performed no SSH, sudo, capture,
device creation, rule reload, key/touch injection or physical test.
