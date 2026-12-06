# Zephyr i.MX RT customer project — reference

## Worktrees / agent lanes

Use the actual approved workspace root and worktree manager.
Keep one writer per checkout, separate product west topdirs
and separately owned module-only worktrees where needed. A new
Git worktree does not contain west-fetched modules: populate
the exact reviewed manifest on the approved build executor.
Do not switch another lane's checkout or share dirty modules.

Record actual layout/ownership in the project's existing
integration contract. Use its already-qualified memory boundary
only when requested/needed; no new MemPalace design or automatic
record writes follow from source migration. Keep caches separate
from source and qualify toolchain/trust boundaries before reuse.

## West layout / update hygiene

```text
<approved-workspace>/<repo>/          # west topdir + git primary
  .west/config                  # manifest path
  <manifest-dir>/west.yml
  zephyr/                       # west-managed — pin from west.yml
  modules/                      # mender-mcu, psa_crypto_driver, …
  bootloader/                   # MCUboot when sysbuild
  build*/                       # local; do not commit
```

- After pulling manifest pin changes: `west update` (or named projects only).
- CI / shallow: **full 40-char SHAs** in `west.yml` (abbreviations break
  `west update -o=--depth=1`).
- Confirm pin: `git -C modules/mender-mcu rev-parse HEAD` (etc.).

## Shared pins and lab registry

The actual private registry supplies product consumers, module
pins, required vendor/fork deltas, selected Zephyr/SDK versions,
pin-file layout and deterministic drift checker. Keep products
sharing a pin consistent in one reviewed change; never assume
another project shares that policy. Run its complete actual
pin-bump smoke matrix before calling integration complete.
Retain required RAM staging and qualified entropy/crypto driver
paths until equivalent FlexSPI/security proof is reviewed.
Historical upstream-versus-fork comparisons are not current
evidence; do not make a new rebase or pin bump from this guide.

Resolve exact board/probe/console/USB-host ownership and approved
flash helper from that registry. Port numbers and server aliases
are not permanent board identity. Verify the actual unit before
flash, use the no-mass-erase path when protected NVM must survive,
and preserve ELE/security state. An absent board or a successful
host build cannot produce EVK/FRDM evidence. Project matrix/lab/
pin helpers are external implementations, not provided here.

## West pin files (CI)

Use actual committed pin files and manifest checks for the
selected product set, including crypto-driver pins where needed.
Update all affected manifest/pin records together and run the
real project checker before publication. No example filename
or historical version here is an installed gate.

## Lifecycle phases (detail)

### Phase 0 — Private repo + identity

- Create **private** GitHub repo (customer firmware is not public by default).
- Commit `LANE.id`, `PROJECT.wing`, `AGENTS.md`, minimal README/SECURITY.
- Seed MemPalace `LANE_DIRECTORY` in **that** wing only.
- Cursor chat title = `LANE_ID`.

### Phase A — Renode UART smoke (`renode`; `native_sim` fallback)

**Goal:** firmware loop that does not need lab hardware, on the **same ARM ELF**
as flash. Skill: [renode](../renode/SKILL.md). Pattern `renode-before-native-sim`.

- Build `-b` the real EVK/FRDM target. `dts2repl` + Robot UART
  `Booting Zephyr OS`. Set NXP XIP VTOR (boot header ≠ vector table).
- Proof class for DONE: **`renode`**.
- If Renode cannot boot (for example: a target's unsupported `clock_init` / ANATOP PLL):
  fall back to **`native_sim/native/64`** and name the gap. Do not tag PLL
  lock bits one-by-one. Proof class stays **`native_sim`**.
- Host-only TAP/unit tests may still use `native_sim` — label them honestly.
- Keep a short `docs/HW-BRINGUP-CHECKLIST.md` **parked** for later EVK.

**Exit:** the principal accepts UART smoke; charter names the **EVK/FRDM**.

### Phase B — EVK in hwlab (the hardware owner)

**Goal:** physical NXP EVK available for firmware.

- Device lane files MemPalace REQUEST → hwlab / the hardware owner: which EVK, power,
  serial/debug, network, booking.
- the hardware owner stands up the board in the lab (access notes → handoff DONE).
- Do not claim EVK firmware DONE until board is reachable and a flash/boot
  smoke exists.

**Exit:** EVK serial/SSH/J-Link path documented; first image boots.

### Phase C — Parallel develop (the principal) + custom HW design (the hardware owner)

**Goal:** product firmware advances on EVK **while** custom PCB is designed
from that EVK as reference.

| Track | Owner | Notes |
|-------|-------|--------|
| Firmware features on EVK | the principal + device agent | Proof class **EVK**; keep sim regression green |
| Custom hardware design | the hardware owner | Schematics/PCB from EVK; not a gate on firmware tickets |

Anti-pattern: blocking firmware on unfinished custom PCB, or designing custom
HW without an EVK firmware baseline.

### Phase D — Custom board bring-up

- New board DTS/overlay/shield derived from EVK baseline.
- Re-run Phase A-equivalent smokes on custom HW; new proof class **custom
  board** / lab.
- Update `LANE_DIRECTORY` owns/never and HW checklist; park obsolete EVK-only
  steps only when custom is SoT.

## Naming

| Token | Rule | Example |
|-------|------|---------|
| `PROJECT.wing` | Existing qualified memory boundary per customer | project-defined |
| `LANE_ID` | Stable channel in `LANE.id` | project-defined lane |
| Folder path | Mutable, not authority | actual approved workspace |
| GitHub repo | **Private** unless explicitly approved otherwise | actual scoped repository |
| Chat title | Match `LANE_ID` | same |

## Committed identity files

```text
LANE.id          # one line
PROJECT.wing     # one line
```

Optional: `docs/LANE-CHANNEL.md`, `docs/HW-BRINGUP-CHECKLIST.md` (phase B/C).

## Suggested repo layout (firmware overlay)

```text
README.md
AGENTS.md
LANE.id
PROJECT.wing
SECURITY.md
.github/workflows/          # dependency-aware filters; preserve required checks
docs/
  LANE-CHANNEL.md
  HW-BRINGUP-CHECKLIST.md   # EVK park → unpark
  … contracts / CRA as needed
<app or mender-mcu-integration>/
scripts/                    # native_sim build / network / prove
```

West-managed trees stay out of the overlay repo when applicable.

## MemPalace seed

```text
LANE_DIRECTORY
STATUS: canonical
PROJECT: <customer> / <product>
UPDATED: <ISO-8601>
WING: <PROJECT.wing>
PHASE: native_sim | evk | custom   # advisory; update when phase changes

## Rule
LANE_ID from LANE.id. PROJECT.wing isolates customers. path: advisory.
Private repo. Tickets in room handoffs.

## Lanes
### <device-lane-id>
- path: …
- repo: … (private)
- phase: native_sim
- channels: …
- owns: …
- never: …
```

## Multi-agent split (typical)

| Lane | Owns | Never |
|------|------|-------|
| Device / Zephyr | Firmware, native_sim, EVK flash scripts | Peer cloud UI/deploy |
| Cloud | Backend / device APIs | Firmware west builds |
| Hwlab (the hardware owner) | EVK setup, later custom PCB | Merging firmware without the principal |

## Status command

Use the project's existing qualified status interface. Report
current phase and whether EVK is parked/live or custom is the
accepted baseline; source migration installs no editor commands.

## New-customer checklist

- [ ] Private GitHub repo + local path
- [ ] `LANE.id` / `PROJECT.wing` committed
- [ ] `LANE_DIRECTORY` in **new** wing
- [ ] Peer `LANE.id` files before cross-tree work
- [ ] Cursor chats named to `LANE_ID`
- [ ] `/<wing>-status` command
- [ ] Phase A: Renode UART smoke (proof class `renode`; `native_sim` only if Renode cannot boot)
- [ ] Phase B: the hardware owner EVK setup handoff
- [ ] Phase C: EVK develop ∥ custom HW design
- [ ] Phase D: custom board when PCB ready

## Anti-patterns

- Public customer firmware repos without the principal say-so
- Reusing one customer's memory boundary for another
- Basename-as-identity after folder rename
- EVK or custom-HW DONE from `renode`/`native_sim`-only evidence
- Blocking firmware on unfinished custom PCB
- Custom HW with no EVK firmware baseline
- Shared dirty checkout across lanes
- Claiming CRA / production crypto while Mender still uses timer RNG on an
  ELE-capable i.MX RT (see [CRA / EdgeLock](#cra--edgelock-ele-imx-rt))

## CRA / EdgeLock ELE (i.MX RT)

Where the actual qualified project requires enclave-backed entropy on
i.MX RT parts with EdgeLock Secure Enclave, preserve that path for TLS and
device-auth key generation. Timer RNG is lab-only, not production security
evidence. This method does not define legal policy or establish CRA compliance.

Apply the actual qualified policy to customer firmware on ELE-capable parts. RT1170 without ELE follows a different RoT story — do not pretend.

### Security evidence ladder (project labels may differ)

Illustrative evidence categories only: actual project requirements and live
authority decide each operation. A lab label supplies no operation permission.

| Step | Requirement | Lab OK? |
|------|-------------|---------|
| **S0** | Mender Hosted works; ELE ping/status; timer RNG | Yes |
| **S1** | ELE get-random → Zephyr `entropy` → MbedTLS/PSA; **drop timer RNG** on ELE boards | Required before CRA entropy claims |
| **S2/S3** | PSA/ELE opaque device-auth keys (not plaintext DER in NVS) | Production identity |
| **S4** | AHAB / fuse / manufacturing — exact separately verified authority and pre/post-state evidence | Manufacturing |

MCUboot **image** signing keys and Hosted **tenant token** stay separate from
ELE device identity.

### Implementation notes

- Prefer upstream `nxp,ele-trng` + `zephyr,entropy` when NXP/Zephyr support the
  SoC; otherwise evaluate a non-fusing S3MU entropy implementation against
  current source, protocol and the actual project security requirements. It
  needs review and hardware qualification, not an assumed temporary exception.
- Do **not** vendor full `ele_crypto` keystore/lifecycle into apps without a
  reviewed deny-list (no `ForwardLifecycle` / fuse from lab images).
- Proof: EVK shell or entropy selftest showing ELE-backed bytes; rebuild Mender
  image **without** `CONFIG_TIMER_RANDOM_GENERATOR`; Hosted auth still green.

