# board-intake — reference

Use the actual qualified enclosure workflow, host policy and
tool-selection owner. Private project manifests, CAD, pose
measurements and host paths are not supplied by this package.

## One-shot driver and approved meshing host

The actual private enclosure profile supplies the intake, STEP
export, handedness, assembly and iteration helpers and their
reviewed manifests. They are external implementations, not
bundled or replaced with synthetic stubs. Use its dry-run and
pose-only path first where appropriate. Remesh only changed
STEP input on the approved host under exact ownership; no
root SSH route or shared worker entitlement is implied.

Verify the actual FreeCAD runtime/exporter and headless GUI
requirements. An AppImage wrapper and its command binary can
differ; use the selected tool's documented entrypoint and
qualified virtual display. Historical version/host paths and
mesh tolerances are not current defaults. Filter actual part
bodies rather than tessellating every feature indiscriminately.

## Derived artefacts → the project's private derived-artifact directory

| File | Git? | Role |
|------|------|------|
| `<board>-light.stl` | **no** | Inspect mesh (board SoT) |
| `<board>-stack-z.md` | yes | Populated Z → shell constraints |
| `<board>-aabb.json` | yes | Overall + tallest bodies |
| Display stack notes | yes | actual selected display/glass source when present |

## Register (proper rigid only)

Use `rotate_deg`, `align_aabb_min` and `translate_mm` from the
actual approved pose. Never mirror or scale hardware to make
the shell fit. Derive XY/Z from the STEP AABB and real board
plane; an outline ghost is only an aid. Re-key the shell I/O
from world-space connector features after a valid pose change.

Run the actual blocking handedness checker on the selected
board manifest. A front view through the board can appear
left/right reversed; compare the correct component/rear view
against the hardware owner's actual drawing/photo. No old
numeric pose, filename or check result is inherited here.

## Anti-patterns

| Don't | Why |
|-------|-----|
| `flip_z` / `flip_x` / mirror PCB mesh | Improper isometry — not a physical board motion |
| Heavy remesh on an unapproved workstation | Use the approved meshing host |
| Tessellate every feature indiscriminately | Filter the actual required part bodies |
| STEP into OpenSCAD | Light mesh only |
| Clip / scale / hollow the board mesh | Board is SoT — fix shell |
| Translate-only “hide the pierce” | Cosmetic lie |
| Prefer `pcb_ghost` over STEP mesh | Ghost is aid, not intake |
| Invent thin dress ribbons for “connected” look | Prefer real STEP LCD/CTP flex + board Molex |
| Measure fold-hinge CL / arbitrary stem for ΔX | Use the principal-annotated **visible** mating feature |
| Nudge locked PCB X to centre a well or chase LCD FFC | Well expands; separate LCD levers |
| Commit full STEP to Pages repo | Keep binary off public git |

Builder: `prepare_external_stl` — proper rigid transforms only.

## Pose-fast vs full beauty

| Change | Prefer |
|--------|--------|
| Rigid pose / hatch seeds / Inspect YAML only | `assembly_explorer.py … --publish-dir …` or `iterate_gate.py --skip-beauty --publish` |
| OpenSCAD silhouette / cutouts / hatch geometry | Full `iterate_gate.py --publish` (+ beauty pack PNG read) |
| New or replaced STEP binary | Remesh on the approved meshing host → derived → pose checklist → Inspect before beauty |

Do **not** re-key hatch/`io_*` to mid-board magjack blobs from identity-local
`SHELL__`/`HOUSING__` facets — use world App::Part AABBs
(actual private connector-pose record). Remesh policy for compounds is a separate lane.

## SoT hierarchy

| Rank | Artefact | Role |
|------|----------|------|
| 1 | PCB STEP (exact board revision) → light mesh + aabb/stack-z | **Board geometry SoT** |
| 2 | Display STEP (exact selected module) → Inspect glass/stack | **Bonded LCD+CTP+cover SoT** |
| 3 | OpenSCAD shell | Plastic that **fits around** that reality |

Legacy STEP filenames are board-geometry identity, **not** the product name.
Do **not** drop a STEP as “wrong board” when Inspect orientation is wrong —
fix the rigid pose against the hardware owner's verified drawing/photo.

## Physical assets — proper rigid motions only

PCB STEP, display modules, connectors, and other **imported hardware SoT** may
only use **proper rigid motions** — `rotate_deg` + `translate_mm`, optionally
`align_aabb_min`. **Never** `flip_x` / `flip_y` / `flip_z` / `mirror` / `scale`.

Mirrors are improper isometries (det −1). A real board is only turned with SO(3)
rotations (e.g. 180° about X or Y). If L→R and jack-edge both disagree after a
proper flip, **re-key hatch / io seeds** or MCQ the axis — do **not** “fix”
with `flip_z`.

Shell OpenSCAD may mirror decorative text; that does not extend
to imported physical hardware meshes.

## Cite SoT dims

Never invent, guess, or silently reuse PLACEHOLDER / old shell dims for physical
parts. Every critical XY/Z must **cite** datasheet / design drawing, STEP AABB,
or the hardware owner/the principal **explicit** measure — stay `PLACEHOLDER` until drawings confirm.

WA text/photos → PLACEHOLDER only; **ask for** official drawings/datasheets
(+ STEP) before locking outer shell. Chat vs STEP conflict → **stop and ask** —
no average / nicer pick / keep-old-outer.

## STP receive checklist

When the principal drops a STEP (+ datasheet/PDF), run before shell/beauty work:

| # | Check | Pass looks like |
|---|--------|-----------------|
| 1 | **Identity** | Legacy STEP filename or display P/N matches; product name follows the actual private product profile |
| 2 | **Companion SoT** | the hardware owner orientation PDF / datasheet / closed-intake notes |
| 3 | **Stage** | Full STEP on **the approved meshing host**; lab `intake/step/` if needed; **not** public git |
| 4 | **Light mesh** | Body-filtered → `intake/derived/*-light.stl` + aabb + stack-z |
| 4b | **Parts eval artefact** | For connector/pose/FPC gates: multi-STL dir **or** coloured PLY **or** defer to Inspect publish — **stop-the-line** if gate names a part but only fused `*-light.stl` exists ([parts-evaluation contract](dependency-notes.md#parts-evaluation)) |
| 5 | **World connector seeds** | Jack XY from FreeCAD **world** AABBs → hatch / `io_*` |
| 6 | **Rigid pose** | `rotate_deg` + `align_aabb_min` + `translate_mm` only in **`pcb_sot.yaml`** |
| 7 | **Handedness** | `handedness_check.py` — reject any `flip_*`; verify the actual connector landmarks |
| 8 | **Inspect publish** | `assembly_explorer` merges `pcb_sot`; pierce → grow OpenSCAD |
| 9 | **Verify lean** | Pose-only → `iterate_gate.py --skip-beauty`; full beauty if silhouette changed |
| 10 | **pcb-sot-all-concepts** | Rebuild every `pcb_sot: true` concept after pose change |

The actual project helper performs reviewed intake → derived
mesh → pose/parts checks → Inspect proof. Use the complete
beauty pass when shell silhouette changes; pose-only evidence
does not prove a changed enclosure. Publication requires its
own actual visibility, privacy and approval gates.
