---
name: zephyr-imx-rt-project
description: >-
  Zephyr project practice for i.MX RT and Nordic: isolated west workspaces,
  pinned versions, simulation, Bluetooth LE Audio, builds and CI.
disable-model-invocation: true
metadata:
  agent-skills-exchange-dependencies: dependencies.json
---

# Zephyr projects: i.MX RT and Nordic

Reusable Zephyr process: private customer source, stable lane/
project identity, isolated west workspaces and honest proof classes.
Actual customer registry, memory integration and helper commands
belong to the [required private profile](dependency-notes.md).

**Need-band:** freedom — maintain several board products without checkout
contamination or dishonest proof.

[qualified lane/worktree guidance](dependency-notes.md#external-guidance) ·
[embedded-engineer](../embedded-engineer/SKILL.md) ·
[renode](../renode/SKILL.md) ·
[qualified update-host integration](dependency-notes.md#external-guidance) ·
[qualified lab access](dependency-notes.md#external-guidance) ·
[reference.md](reference.md).

## Nordic and host Bluetooth projects

Apply this section to Nordic or board-independent Bluetooth work. The i.MX RT
product matrix, Renode-first order, ELE/Mender requirements and private matrix-helper
examples are specific to their named i.MX RT products; do not impose them
on a Nordic or host-only project. Use the user-selected simulation and acceptance
boundary. Do not choose or purchase a board merely because a sample supports it.

- Research current upstream Zephyr releases and relevant source before choosing
  a baseline. Prefer the newest usable release or user-requested development
  revision; pin its exact SHA in `west.yml` and record the SDK/toolchain version.
  Keep each different manifest pin in its own west workspace. Do not update an
  existing product's Zephyr checkout to bootstrap a new product.
- Distinguish upstream Zephyr from nRF Connect SDK. NCS supplies its own Zephyr
  revision, controller/codec dependencies and release-specific support. Verify the
  exact host/controller combination; never call upstream and NCS interchangeable.
- Confirm Nordic PCA number, revision and target SoC before build/flash claims.
  Distinguish application USB from debugger/interface USB. PCA10040/nRF52832
  has no native USB; do not propose interface MCU reflashing as an implicit fix.
  Do not generalise a sample's nRF52 support to every nRF52 part or memory size.
- `native_sim/native/64` is appropriate for portable host/application tests. With
  `CONFIG_BT_USERCHAN`, Linux HCI user-channel can connect Zephyr to a real USB
  controller. This is simulated host plus real radio, not simulated Nordic silicon.
  Check actual controller features/commands (periodic sync, BIG/BIS and ISO data)
  for Auracast; a Bluetooth version label alone proves none of them. HCI ownership
  requires the chosen adapter down and normally CAP_NET_ADMIN/root. Select by
  verified USB/controller identity and leave the laptop's other adapters alone.
- BabbleSim multi-device source/sink tests exercise a simulated controller and
  radio path. Codec roundtrip tests prove encode/decode only. Report those
  separately from real RF BIS reception, audible decoded output, USB enumeration
  and eventual phone/app acceptance. Never claim any of these from a compile.
- Keep selection/control separate from audio transport. Start with one selected
  broadcast. Preserve codec configuration, sample counts, loss flags and timing;
  document unsupported formats. Handle silence/loss and clock adaptation at the
  actual output boundary. Treat metadata as hints, not universal priority policy.
- CI should pin the same manifest/toolchain, build the host target and run bounded
  deterministic codec/application tests. Add BabbleSim integration where installed
  and supported; physical-radio tests belong on an explicitly admitted lab runner.
  Do not make ordinary hosted CI depend on a developer's USB adapter, sudo, or
  unverified radio availability. Retain the shared GitHub/Preloop delivery gates.

Primary references: [native_sim](https://docs.zephyrproject.org/latest/boards/native/native_sim/doc/index.html),
[BabbleSim](https://docs.zephyrproject.org/latest/develop/test/bsim.html),
[Zephyr broadcast sink](https://github.com/zephyrproject-rtos/zephyr/tree/main/samples/bluetooth/bap_broadcast_sink),
[Nordic SDK manifest](https://github.com/nrfconnect/sdk-nrf/blob/main/west.yml).
Use release-pinned source when implementing. Assisted-by: Briar.

## Project-selected lifecycle

```text
Private repo → Renode UART smoke (same ARM ELF) → EVK/FRDM in hwlab → develop ∥ custom HW → custom board
```

Do not claim EVK/FRDM before **`renode`** green (or documented `native_sim`
fallback). Custom HW design does not block EVK firmware.
Pattern `renode-before-native-sim`.

## Private product registry

Resolve the actual products, manifests, module pins, workspace
owners and lab targets from the private registry. Keep primary
and parallel work separate under the qualified worktree policy.
No customer paths, hosts or active product inventory are bundled.

## Non-negotiables

- Private customer repos · stable `LANE.id` + `PROJECT.wing` (not folder names)
- Proof class honesty — see table below; never promote sim → EVK/FRDM
- MCU tests: **Renode on the flash ELF** ([renode](../renode/SKILL.md)).
  `native_sim/native/64` only when Renode cannot boot that board
- Apply the qualified project's entropy/ELE policy per
  [reference.md](reference.md#cra--edgelock-ele-imx-rt);
  fuse/AHAB needs exact separately verified authority, not a chat or CLI flag
- One writer per checkout; parallel = separate worktrees (actual project workspace root)
- Primary stays clean of multi-day WIP (`primary-main-stays-clean`) — worktree/stash same day
- Shared pins: use the actual project's reviewed module pin
  policy, including any required entropy/crypto driver fork.
  Do not silently substitute stock drivers for qualified ones.
- Pin bump **DONE** only after the actual named smoke matrix,
  with each proof class reported honestly. A manifest edit alone
  is not completed integration or permission to update consumers.
- Do **not** share one `zephyr/` tree across products with different west pins
- **Field reliability:** dual-slot + confirm and self-recovery Plan Bs
  (watchdog, safe mode, transport re-init). Lab SWD/USB recovery ≠ field
  path (`field-device-self-recovery`;
  [embedded-engineer](../embedded-engineer/SKILL.md))
- **Resource headroom:** project-approved FLASH/RAM/CPU warning/stop thresholds before limits
  (`embedded-resource-headroom`;
  [embedded-engineer](../embedded-engineer/SKILL.md)) — update lane SoT when
  features grow

## Updater validation

For MCUboot/MCUmgr/Mender bring-up, apply
[firmware-update validation](../embedded-engineer/firmware-update-validation.md)
before live writes. Include the pinned Zephyr wire formats, worker stack and
transport buffers; keep Linux, Windows, rollback and product-runtime proof
separate. Preserve required independent review and live-authority gates.

## Resource analysis on request

For memory or storage usage requests, use
[resource usage analysis](../embedded-engineer/resource-usage-analysis.md)
alongside the lane performance profile. Include flash partitions/write activity,
RAM banks and allocations, each heap, and thread/IRQ stacks. Keep measured
footprint, runtime peaks and performance effects distinct.

## Stack acceptance

Apply [stack usage and overflow control](../embedded-engineer/stack-safety.md)
to each Zephyr image and its interrupt/workqueue stacks. Use static estimates
and bounded runtime high-water measurements on the target; retain evidence
for firmware update, crypto, flash, network and failure paths. Treat overflow
as a release blocker and include stack headroom in the resource report.

## Proof class (when DONE is honest)

| Class | Means | Does **not** prove |
|-------|--------|---------------------|
| `renode` | Same ARM ELF as flash + UART/Robot in Renode | Silicon, ELE, FlexSPI, RF, analog |
| `native_sim` | Host build + sim smoke / Hosted noop | Flash ELF, ARM, clocks, buses |
| `EVK` | Named EVK flashed + console proof | Custom PCB |
| `FRDM` | Named FRDM (e.g. FRDM-IMXRT1186) | Other FRDM / EVK / product PCB |
| `custom` | Product PCB bring-up | — |

## Roles

Use the actual charter for firmware, lab/hardware and peer-lane
owners. A role label or memory handoff is not an authority grant.

## Session start (device lane)

1. Read `LANE.id` / `PROJECT.wing` · confirm you are in **your** worktree path  
2. `git status -sb` — abort if branch/dir belongs to another lane  
3. Note phase + proof class for the ticket  
4. Retrieve relevant existing handoffs when the task needs them; no polling  
5. Run the actual project's deterministic pin check when touching manifests  
6. Stay in Owns/Never (cloud peer ≠ this agent on mender/device split)

Board matrix + lab + west cache: [reference.md](reference.md).
Helpers are external project dependencies, not bundled implementations.

## Manifest consistency check

After changing west manifests or pin files, run the actual
qualified project pin checker. Failure blocks the pin-complete
claim; it is not a reason to bypass the gate. This deterministic
check is separate from Renode/host/board proof and does not
start monitoring or create a computational-sensor service.

## Bootstrap (order)

1. the principal charter (customer, SoC/EVK, wing, peers)
2. Private GitHub + skeleton ([reference.md](reference.md))
3. Use existing lane ownership/status records; create a chat or
   memory record only under the principal's actual instruction
4. Phase A Renode UART (`native_sim` fallback) → B REQUEST hwlab → C EVK∥HW design → D custom board
