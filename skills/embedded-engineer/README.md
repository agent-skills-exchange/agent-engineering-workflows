# Embedded engineer

This optional skill is the reusable engineering router for embedded work across RTOS, embedded
Linux, bringup, bench debugging, and hardware interpretation tasks.

Use `SKILL.md` as the agent-facing router. Use this README as the human-facing
map of what lives here and when each helper matters.

## What this skill now covers

- Zephyr / MCUboot engineering work
- Yocto / LmP / Foundries engineering work
- Board bringup and bench-debug loops
- Datasheet, schematic, pin-table, register-map, and PDF-driven hardware
  interpretation

The hardware-document path exists because this is an easy place for an agent to
get confused: electrical truth vs software meaning, fuzzy PDF tables, similar
part numbers, and register sequences that look obvious until they brick
something.

## Files in this directory

| File | Role |
|------|------|
| `SKILL.md` | Main router: defaults, intake, dispatch, and helper links |
| `repo-policy.md` | Repo/layer/MACHINE boundaries |
| `foundries-ci.md` | Build timing, CI discipline, and when not to burn factory rounds |
| `github-ci.md` | GitHub Actions `paths-ignore` — do not burn CI on doc-only commits |
| `remote-debugging.md` | SSH-first debug loop and bounded evidence gathering |
| `hotpatching.md` | Bench hotpatch vs OTA/factory proof discipline |
| `hardware-doc-reading.md` | Datasheet/schematic/register interpretation method |
| `workflow-templates.md` | Reusable checklists and close-out shapes |
| `session-tuning.md` | Learnings captured from real usage |

## When to use which

- Generic embedded code/review question -> stay in `embedded-engineer`
- "Which repo/layer should this change live in?" -> `repo-policy.md`
- "Should we trigger a build / how long / how many rounds?" -> `foundries-ci.md`
- "Doc commit triggered Android/iOS CI — fix workflow filters" -> `github-ci.md`
- "Can we prove this with docker cp / override before CI?" -> `hotpatching.md`
- "Can we trust this datasheet/PDF/table/schematic interpretation?" ->
  `hardware-doc-reading.md`
- Board-specific audio/remote-console/Foundries trigger procedures ->
  [network/audio bench methods](network-audio-bench.md)
- Project-specific e-paper / PMU / lab-camera / local-demo procedures ->
  [display/PMU bench methods](display-pmu-bench.md)
- SSH, board aliases, repeated remote commands, bounded log pulls ->
  the separately qualified board-transport owner (see dependency-notes.md)
- IMX95 FRDM / new MACHINE / flash / boot-test / mfgtool ->
  `../lmp-board-bringup/SKILL.md`

## Hardware-document reading approach

The new hardware-reading helper should push the agent toward:

1. Searching prior local rules, code, and proven fixes first
2. Producing a short derived fact table before changing code or DTS
3. Separating verified fact, inference, and ambiguity explicitly
4. Stopping for the principal when PDF quality, part identity, polarity, or register
   sequencing is too risky to guess

Worked examples currently captured there:

- `GPIO_ACTIVE_LOW` plus `output-high` on `nRESET#`
- `TAA5412 @ 0x51` vs `TAC5301 @ 0x50`
- NTA5332 reset register addressing and sequencing

## Documentation posture

Documentation in this area should help a reasonably skilled engineer solve a
real problem, verify a workflow, or continue a handoff.

- Prefer updating the existing canonical README, helper, or project doc over
  creating a parallel explanation.
- Keep the writing practical: commands, failure modes, assumptions, boundaries,
  and proof matter more than academic background.
- If something is not yet bench-proved or code-proved, say so explicitly rather
  than smoothing the uncertainty away.

## Maintenance notes

- Keep `SKILL.md` short and routing-focused.
- Put detailed method in named helper files, not back into the main skill.
- Prefer updating this README when the directory structure or intent changes.
- If the hardware-document helper proves out in real use, fold the next set of
  misses into `hardware-doc-reading.md` rather than scattering advice across
  unrelated rules.
- Preserve durable bringup/debug learnings, but do not let the directory fill up
  with overlapping notes or stale scratch that make the active workflow harder
  to understand.
