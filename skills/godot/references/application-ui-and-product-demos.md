# Godot application UI and product demos

## Project architecture

- Use one obvious main scene/controller. Split reusable features into focused
  scenes; pass configuration down and emit signals up. Avoid brittle parent and
  sibling paths.
- Reserve autoloads for genuinely global isolated state. Prefer Resources/plain
  data for shared configuration; do not use Nodes as hidden data containers.
- Keep feature assets together, use `snake_case` paths, PascalCase node names,
  `addons/` for packages, and `.gdignore` for generated/docs/export trees.
- Use a consistent typed or dynamic GDScript style for the exact engine line.

Typical extension layout: `godot-cpp/`, `src/`, `demo/` or `project/`,
`addons/<name>/`, and `SConstruct`. Keep the demo thin and the addon portable.

## Application UI and performance

- Build interfaces with `Control` nodes, containers, anchors, size flags,
  themes, minimum sizes, reusable scenes, and engine-managed hit testing.
- Limit `_draw()` to bounded visualizations. Route UI via `_gui_input()` and
  signals; use `_unhandled_input()` for actions after GUI consumption.
- Verify target aspect, touch targets, a smaller/larger viewport, and keyboard
  focus. Headless parsing cannot detect overlaps.
- Prefer signals, timers, animations, and callbacks over frame polling. Measure
  on target hardware before optimizing.
- Embedded proof covers renderer, resolution, input, orientation, acceleration,
  and the production launch path.

## Web review and Linux/native parity

- Keep one interaction contract and shared scene/controller logic. Export both
  targets from the same commit and imported resources; runtime templates consume
  an exported PCK, not a raw source tree.
- Exercise tap/click, scroll/drag, keyboard, timers, live/offline data, restart,
  and fullscreen on both targets. Compare outcomes, not event names.
- Native proof uses the real input device and production launcher. For SDL/FRT,
  verify finger events or a tested touch-to-mouse bridge.
- Acceptance includes both exports, packed-artifact smoke, target-size image,
  and a real-touch action trace.

## Live UX in a 3D product twin

- Copy a hidden Godot canvas into the display `CanvasTexture`; avoid relying on
  a throttled iframe. Treat texture and input orientation as one contract.
- A bounded short tap injects normalized LCD input; movement remains orbit/zoom.
- Show download, WASM preparation, first frame, and failure on the product
  display. Track request/local revisions so stale feeds cannot erase actions.
- Prove slow-network readiness, distant control centres, persistence across feed
  refresh, and distinct rotated-model tap/drag behaviour.

## Product-concept producer contract

- Start with a three-minute story, one platform-proving interaction, attract
  mode, and deterministic reset.
- Publish a stable project slug and `embed/<slug>/godot.{js,wasm,pck}` endpoints.
- Instantiate the main scene headlessly and assert visible state; then run a
  delayed browser proof and the enclosure input bridge.
- Merge/deploy the producer before its 3D consumer; consumer CI HEAD-checks each
  stable dependency.
- Record upstream, revision, licence, recipe, and checksums for external assets.
  GPL binaries need a corresponding-source route.

The actual private producer/consumer project supplies its workflow and
endpoint policy. No exemplar implementation is bundled by this guide.
