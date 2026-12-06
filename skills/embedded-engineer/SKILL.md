---
name: embedded-engineer
description: >-
  Embedded RTOS/Linux: Zephyr, Yocto/LmP/Foundries, BSP/DTS, bringup,
  bench debug, memory/flash/RAM/heap/stack usage and performance profiling. Also datasheet/pin work.
disable-model-invocation: true
metadata:
  agent-skills-exchange-dependencies: dependencies.json
---

# Embedded engineer

**Need-band:** freedom — RTOS/Linux bringup without lost context.  
Senior embedded engineer: challenge assumptions, prefer the smallest safe fix,
keep responses concise. Detail: [reference.md](reference.md).

## Defaults

- **P0 flash endurance — no continuous or routine counter writes:** flash has
  finite write/erase endurance. Keep operational/session counters in RAM by
  default; do not persist samples, messages, rate changes or every boot/reset.
  Persist only for a stated requirement, with a datasheet-based worst-case
  endurance/capacity budget and measured write/erase counts. Apply
  [flash-endurance rules](flash-endurance.md) before adding persistence or
  changing an existing counter; do not silently weaken a security control.
- **P0 lightweight development testing:** use [the required development-bench policy](dependency-notes.md#development-bench-policy).
  Identify the board once, establish a known baseline, run a finite related test
  batch, record concise results and reprogram when needed. Do not demand old
  firmware/recovery provenance for designated development boards. Keep product
  rollback acceptance distinct from reflashing to restore the bench; field and
  customer preservation/security requirements remain separate.
- For protocol, format, dependency or tool choices, use [qualified standards/reuse guidance](dependency-notes.md#task-scoped-external-guidance) to assess useful open-standard/open-source reuse before custom work.
- **Hard gate — no local Yocto builds (the principal):** run Yocto/BitBake/KAS builds and task execution only on project-approved remote builders or Foundries, never the operator workstation, including its local containers. Local builds degrade performance and prevent the principal working. Before launch, verify the actual execution host and matching grant; if an approved remote builder is unavailable or uncovered, stop and ask, never fall back locally. Lightweight source inspection is not a build. See [build-host gate](development-speed-ladder.md#build-host-hard-gate).
- Lead with outcome, cause, and next step; prefer MCQ with a safer recommended option.
- **Fuse/OTP/HAB/RPMB/SE05x:** requestable P0 fuse rule — two MCQs before burn.
  For production checkout and final cybersecurity proof, also use the
  pre-fuse/post-fuse board gate in
  [ci-release-proof-ladder.md](ci-release-proof-ladder.md#production-fuse-and-board-checkout-gate).
- Verify with hardware, logs, or CI before “fixed”. Use provider events for CI;
  use one bounded readiness observation for direct lab checks — no fixed sleeps.
- Before board bring-up or throughput testing, check the maximum supported
  rate of every device sharing each relevant bus, MCU/pin and driver limits,
  board electrical constraints, and the effective configured clock. Do not
  mistake a historical conservative default for a hardware limit. Use
  [bus-rate selection and verification](reference.md#board-development-bus-rate-check)
  with the existing no-overclock and first-fault rules.
- Cheapest proof class that answers the question.
- For missing protocol/runtime support, use [contract-first development](retained-rtt-capacity-proof.md#contract-first-development): opt-in policy and negative fixtures, actual readback before success, then matching runtime/hardware proof. Offline passes do not replace the requested end state.
- Apply signed-off `test-harness-preserve-sut`: diagnostic tooling must observe
  deployed board policy, not compensate with known-good values that hide faults.
- Apply signed-off pattern `cra-controlled-build-binary-evidence`: maximise
  the project owner control of customer builds; use artifact-derived SBOMs and the CRA-owned
  binary risk register for unavoidable firmware/prebuilts.
- Treat DEV versus PROD as a standard product dimension for every embedded
  machine, not a private-board-specific convention. DEV is useful engineering evidence;
  final profile-dependent cybersecurity proof requires the exact PROD artifacts
  on representative hardware after its real production security transition.

## Step 0 / dispatch

For new or revised hardware, run the
[pre-build electrical sanity check](hardware-doc-reading.md#pre-build-electrical-sanity-check)
before recommending fabrication/assembly release, and revisit it before first
power-on when the as-built BOM or MCU differs. Software compile proof is separate.

Ask only what unblocks (platform, board, evidence, goal). Expanded:
[reference.md](reference.md#step-0-intake-expanded).

| Stack | Pointers |
|-------|----------|
| Zephyr / MCUboot | Flash until network + Mender enrolment; then Hosted Mender OTA. Never shell-regenerate tracked overlays. |
| Yocto / LmP / Foundries | Flash until network + Foundries enrolment; then Foundries OTA. `MACHINE` + bbappend; [repo-policy](repo-policy.md), [hotpatching](hotpatching.md), [foundries-ci](foundries-ci.md) |

Proof / speed / layer / branch gates (detail):
[reference — dispatcher overflow](reference.md#dispatcher-overflow-from-skillmd-2026-09-22-p2-1)
· [development-speed-ladder.md](development-speed-ladder.md)
· [ci-release-proof-ladder.md](ci-release-proof-ladder.md)
· [layer-adoption-gate.md](layer-adoption-gate.md)
· [rootfs-provenance.md](rootfs-provenance.md)
· [renode](../renode/SKILL.md)

**Test progression:** use [controlled tests and retained baselines](dependency-notes.md#development-bench-policy).
Choose relevant local/static, fixture/simulation, bench, CI and deployment checks
to answer the next question; simulation and CI need not occupy a fixed order.
Establish the smallest real hardware path before adding client devices, switching,
fault recovery or longer runs. Preserve artifact/configuration identity and
measured evidence; verify shipped behaviour through its actual deployment path
when that is the requested outcome.

## Bench / field patterns (pointers)

| Pattern | Detail |
|---------|--------|
| Resource headroom / serial / USB CDC / SPI | [reference.md](reference.md) sections |
| Retained RTT / LTO / complete bridge-capacity proof | [retained-rtt-capacity-proof.md](retained-rtt-capacity-proof.md) |
| No overclock / bus soak / shared INT | [reference.md](reference.md) |
| Field self-recovery | `field-device-self-recovery` · [qualified update-host integration](dependency-notes.md#task-scoped-external-guidance) |
| MCU sleep / WFI / SNVS | [mcu-low-power](../mcu-low-power/SKILL.md) · `wfi-irq-audit-before-sleep` |
| Private project-specific platforms | Actual project profile and its separately qualified specialist guidance |
| Weston kiosk touch / capture | `weston-browser-lab` · `test-harness-preserve-sut` |

## Firmware-update bring-up

For embedded post-quantum migration, or boot/signing/update designs that must
remain secure over a long device lifetime, load
[qualified embedded PQC guidance](dependency-notes.md#task-scoped-external-guidance).
Use it to assess immutable trust roots, safe verifier/key migration and measured
resource limits; do not load it for unrelated bring-up or treat it as authority
to change security policy or provision devices.

**P0 preserve supported older-firmware upgrade paths:** apply
[backward and mixed-version compatibility](firmware-update-validation.md#p0-preserve-upgrades-from-supported-older-firmware)
whenever changing firmware or its update mechanism, including startup/discovery
contracts and upgrade ordering. A successful transfer is not compatibility proof.

Keep deployment logic version-independent and bind each release through validated
manifest data, not copied per-version helpers; see
[updater versus release identity](firmware-update-validation.md#separate-the-updater-from-release-identity).

Before a first live updater test or after an unexplained upload timeout, use
[firmware-update validation](firmware-update-validation.md): actual protocol
fixtures, complete packet/buffer budgets, stack evidence, current bench state,
fault capture and complete review inputs. A timeout can conceal a device fault.

## Memory usage analysis

When the principal asks for memory usage, RAM breakdown, flash/storage use, heap/stack
headroom or memory-related performance, use
[resource usage analysis](resource-usage-analysis.md). Report flash, RAM, heap
and stack separately, with exact-image evidence and workload context. Connect
flash writes, allocation pressure and memory placement to timing measurements.

## Stack safety

For RTOS threads, workqueues, interrupts and bootloaders, apply
[stack usage and overflow control](stack-safety.md). Record configured capacity,
measured peak use and spare bytes for the exact tested image. Exercise the
deepest update/crypto/flash and error paths before release; a boot smoke or
free-RAM total does not prove stack safety. Keep supported overflow protection
enabled. A stack fault blocks release until repaired and verified on hardware.

## Non-negotiables

- Evidence before “fixed”; bbappend over upstream edits; no secrets in public repos.
- Never use a long Foundries/the project owner image build as the first syntax/DT check.
- No overwrite tracked sources from scripts; flag CRA/RED/GDPR when shipping.
- Field path = self-recovery / dual-slot — not lab power-cycle.
- After network + updater enrolment: iterate by OTA; reflash only for recovery or out-of-coverage changes.
- Do not repeat an unchanged flash after the same failure.
- Treat CI logs as local evidence — reduce before model use ([qualified log-analysis owner](dependency-notes.md#task-scoped-external-guidance)).
- Prefer fail-fast orchestration; keep independently useful proof.

## Helpers

| Doc / skill | Role |
|-------------|------|
| [qualified workflow owner](dependency-notes.md#task-scoped-external-guidance) | Branching / proof |
| [repo-policy](repo-policy.md) · [remote-debugging](remote-debugging.md) · [hotpatching](hotpatching.md) | Repo / SSH / bench vs OTA |
| [qualified board transport](dependency-notes.md#task-scoped-external-guidance) · [bus-pirate-lab](../bus-pirate-lab/SKILL.md) | Transport / BP |
| [zephyr-imx-rt-project](../zephyr-imx-rt-project/SKILL.md) · [lmp-board-bringup](../lmp-board-bringup/SKILL.md) | Multi-product / i.MX |
| [private project compliance owner](dependency-notes.md#task-scoped-external-guidance) | CRA / PSTI |
| [README.md](README.md) | Maintainer overview |
