---
name: godot
description: >-
  Godot 3/4 project architecture, UI, scenes, GDExtension, VCS, export, and
  smoke/CI. Use for Godot projects, godot-cpp, addons, or interactive demos.
disable-model-invocation: true
metadata:
  agent-skills-exchange-dependencies: dependencies.json
---

# Godot projects and extensions

**Need-band:** freedom — ship extensions the engine expects, not ad-hoc loaders.
Detail + links: [reference.md](reference.md).

## When to read this

Any Godot 3.x/4.x project work, especially application UI, reusable scenes,
C++ **GDExtension**, addon packaging, headless smoke, or native libraries.

## Non-negotiables

1. **Match godot-cpp to Godot** — same minor line (4.5 ↔ `godot-cpp` 4.5).
2. **Ignore `.godot/`** — official VCS practice; never commit editor cache.
3. **`.gdextension` is the manifest** — `entry_symbol`, `compatibility_minimum`,
   `[libraries]` per platform/feature; prefer **relative** paths (portable addon).
4. **Third-party `.so`/`.dll` → `[dependencies]`** — Godot’s export/pack path for
   native deps. Do not invent a parallel “only env vars / hand-copied” story
   without also declaring deps for export.
5. **Build targets** — `template_debug` / `template_release` for runtime; editor
   target only for editor-only code.
6. **Evidence** — headless scene smoke or CI before “works on Godot X”.
7. **Review/export parity** — a web export may be the review surface, but the
   shipped Linux/native export must preserve the same controls, state changes,
   timing, assets, layout and input behaviour. Browser clicks are not evidence
   that a physical touchscreen works.

## Architecture, UI, and product demos

Read [application UI and product demos](references/application-ui-and-product-demos.md)
for scene ownership, project layout, `Control`-based UI, runtime performance,
web/native parity, 3D product twins, and the producer/consumer release contract.

## Third-party native libraries

| Do | Don’t |
|----|--------|
| List libs under `.gdextension` `[dependencies]` for the platforms you ship | Rely only on `LD_LIBRARY_PATH` / undocumented side paths for export |
| Keep deps next to the extension binary (`bin/`) with `$ORIGIN`-friendly layout | Link ORT into the GDExtension `.so` if that creates dual instances / teardown hell — document why |
| Resolve runtime load beside the loaded extension (`dladdr`) as fallback | Assume first headless run has `.godot/extension_list.cfg` |

**Headless / CI:** Godot may not scan new extensions until `extension_list.cfg`
exists ([engine issue](https://github.com/godotengine/godot/issues/53163)).
Recreate that one file in smoke scripts; still **do not** commit `.godot/`.

## Design smell checklist

Before “fixing” loaders with more env vars, ask:

- Is this declared in `[libraries]` / `[dependencies]`?
- Are paths relative so the addon relocates?
- Does export include the native deps?
- Is godot-cpp ABI aligned with the Godot under test?
- Is `.godot/` still untracked?

## Smokes

1. Host unit (no Godot) if the C API allows it.
2. Run the exact engine line: Godot 4 can use `godot --headless --path <demo>
   --quit-after 1`; Godot 3 commonly uses its headless/server binary plus a
   bounded quit path. Require a clear ready/OK token and fail on parse errors.
3. Export with the exact pinned templates, then assert the expected executable,
   PCK/WASM, or package exists and is non-empty.
4. Separate engine-minor jobs when ABI, FHS, renderer, or libstdc++ differs.
5. UI changes require a rendered screenshot/touch smoke at target dimensions;
   parse and export success are necessary but not sufficient.

## GDScript ≠ C++ (lightweight footguns)

C++ / godot-cpp muscle memory bites in `.gd`. Prefer typed float/int helpers:

| Want | GDScript | Not this |
|------|----------|----------|
| min/max **float** | `minf` / `maxf` | `mini` / `maxi` (cast→**int**, truncates) |
| clamp **float** | `clampf` | `clampi` |
| abs / sign float | `absf` / `signf` | bare C++ habits |
| int sizes / indices | `mini` / `maxi` / `clampi` | fine on `Array.size()` etc. |

**Observed failure pattern:** `mini(sel_t0, sel_t1)` snapped selection to whole seconds — silent float→int truncate. CI smoke/export does **not** catch this; if reviewing timeline/UI math, `rg '\bmini\('` / `maxi` on float args.

Other traps vs C++: `5 / 2` is int division; use `5.0 / 2` or `float()`. `==` on floats → prefer `is_equal_approx`. GDExtension C++ still uses normal `std::min` / templates — the `mini`/`minf` split is **GDScript GlobalScope only**.

More: [reference.md § GDScript vs C++](reference.md#gdscript-vs-c).

## Libraries and dependencies

1. **Prefer maintained libs already in the project** (Godot `JSON` / `FileAccess`, ORT, std) over hand-rolled parsers or one-off codecs — especially JSON. A custom sidecar parser will not match real JSON edge cases.
2. **If you reinvent something that already exists**, say so explicitly in the PR/chat (why, and what would replace it).
3. **Do not pile dependencies** for trivial helpers (JS-style dependency sprawl). New deps need a clear case and **obtain the project owner approval first**.
4. **Keep deps under review** — remove or consolidate when the used surface is small enough to live in-tree.

For model metadata, parse JSON with the engine/library implementation and
pass typed fields into the actual application. A separately reviewed build
helper may emit a simpler C-facing format; no private helper is bundled.

## Pointers

[reference.md](reference.md) ·
[Best practices](https://docs.godotengine.org/en/stable/tutorials/best_practices/index.html) ·
[Scene organization](https://docs.godotengine.org/en/stable/tutorials/best_practices/scene_organization.html) ·
[UI containers](https://docs.godotengine.org/en/stable/tutorials/ui/gui_containers.html) ·
[Input events](https://docs.godotengine.org/en/stable/tutorials/inputs/inputevent.html) ·
[`.gdextension` file](https://docs.godotengine.org/en/stable/engine_details/engine_api/gdextension/gdextension_file.html) ·
[VCS](https://docs.godotengine.org/en/stable/tutorials/best_practices/version_control_systems.html) ·
[godot-cpp template](https://github.com/godotengine/godot-cpp-template) ·
[C++ example](https://docs.godotengine.org/en/4.6/tutorials/scripting/cpp/gdextension_cpp_example.html)

See [dependency-notes.md](dependency-notes.md). Exact engine, templates, ABI,
renderer and device qualification remain project-specific. No Godot run
or asset publication was performed during source migration.
