---
name: board-intake
description: >-
  Enclosure board intake: datasheets+STEP SoT, FreeCAD light mesh,
  Inspect registration. Use for PCB/display STEP or pose vs shell.
disable-model-invocation: true
metadata:
  agent-skills-exchange-dependencies: dependencies.json
---

# Board intake (STEP → Inspect)

**Need-band:** safety — correct geometry SoT before plastic freezes.  
**Parent:** [`enclosure-product-loop`](dependency-notes.md#external-guidance)  
**Detail / checklist / hosts:** [reference.md](reference.md)

## Lock PCB first

**Order:** (1) lock PCB pose + handedness vs the hardware owner SoT → (2) lock display
stack dims (cite SoT) → (3) **then** size shell / hatch / I/O. Never move,
scale, mirror, or re-pose the PCB to make plastic look neat.

| Done when | Evidence |
|-----------|----------|
| PCB locked | Light mesh + `rotate_deg`/`translate_mm` only + `handedness_check` PASS |
| Display cited | Cover/LCM/CTP from drawings/STEP AABB — shell grows |
| Shell adapts | Hatch/I/O to **measured jack world positions**; flush mouths; pad contains PCB (`enclosure-flush-connectors`, `physical-no-interpenetrate`) |

Park hatch/pad redesign until PCB (+ display) sign-off
([`enclosure-product-loop`](dependency-notes.md#external-guidance) § Sign-off order).

**Well vs locked PCB (`enclosure-pcb-lock-well-expand`):** after
connector alignment sign-off, if the rear **well** looks off-centre →
**expand/shift the well** for symmetric margins. Do **not** move the locked
PCB to centre plastic. Detail: [`enclosure-cad` reference](dependency-notes.md#external-guidance).

## Non-negotiables

- **SoT rank:** PCB STEP → display STEP → OpenSCAD shell fits around reality.
  [reference § SoT](reference.md#sot-hierarchy).
- **Proper rigid only** on hardware: `rotate_deg` + `translate_mm` +
  `align_aabb_min`. **Never** `flip_x`/`flip_y`/`flip_z`/mirror/scale on PCB /
  display / connectors. [reference](reference.md#physical-assets--proper-rigid-motions-only).
- **Cite dims** — no invented / guessed / silent PLACEHOLDER reuse; WA mm → ask
  for drawings. [reference](reference.md#cite-sot-dims).
- Resolve the actual board/product name from the private profile;
  a legacy STEP filename is evidence identity, not a product name.
- Heavy STEP remesh on **the approved meshing host** (`stp_intake_oneshot.py --remesh`); one remesh
  owner (`host-resource-concurrency`).
- Shared pose in **`review/assembly/pcb_sot.yaml`** — rebuild every
  `pcb_sot: true` concept after pose edit (`pcb-sot-all-concepts`).
- Pierce → grow shell ([`enclosure-cad`](dependency-notes.md#external-guidance)), never warp mesh.
- Post-pose sensor: `handedness_check.py` (`harness-computational-sensors`).

## Flex / connector alignment

- **Measure the visible mating feature** (`enclosure-measure-visible-flex-feature`):
  ΔX/ΔY from the feature the principal annotated (e.g. gray T-stem tip) — not fold-hinge
  CL or an arbitrary stem. Wrong feature → wrong-way PCB moves. Prefer a small
  direction probe when axis/view is ambiguous.
- **Real STEP flex** — prefer LCD/CTP flex + board Molex from STEP; do **not**
  invent thin dress ribbons to “look connected.”
- **Inspect PLACEHOLDER flies** — if you must bake a synthetic FFC, keep it a
  **planar developable strip** (`enclosure-inspect-ribbon-planar`): fixed width
  axis, 1–2 bends in one plane, path length = caliper/photo centreline SoT.
  Use `ribbon_planar` for bows — never a twisted `ribbon_along` V
  (NOTE-flex-ribbon-inspect-rules). Use the actual qualified ribbon helper and measured geometry.
- **Separate levers** — after PCB X is locked for the first connector, align the other FFC
  via FFC pose / LCD-only transforms — never break the CTP lock with another
  PCB X nudge. Fold poses are often cavity-visual; don’t chase Molex by
  re-folding when PCB registration is the lever.

## Workflow (short)

1. [STP receive checklist](reference.md#stp-receive-checklist) (10 checks + **#4b**
   parts-eval artefact — stop if part-named gate + fused-only STL).
2. Stage STEP on the approved meshing host; keep full STEP off public git.
3. Light STL + `*-stack-z.md` + `*-aabb.json` → `intake/derived/`.
4. Rigid pose in `pcb_sot.yaml`; concepts set `pcb_sot: true`.
5. Aim connectors at I/O ([`dfm-assembly`](dependency-notes.md#external-guidance)).
6. Pierce → OpenSCAD clearances from aabb.
7. Republish all `pcb_sot: true` concepts.

One-shot: [reference § One-shot](reference.md#one-shot-driver).

## Does not

- Treat a legacy STEP filename as the current product name.
- Author the enclosure in FreeCAD · import full STEP into OpenSCAD.
- Replace the designated CAD owner production CAD.
