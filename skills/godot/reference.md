# Godot skill — reference

Inherited source notes cite stable / 4.6 docs and godot-cpp-template;
not revalidated against current upstream or a running engine in migration.

## Official docs (SoT)

| Topic | URL |
|-------|-----|
| `.gdextension` file | https://docs.godotengine.org/en/stable/engine_details/engine_api/gdextension/gdextension_file.html |
| C++ GDExtension example | https://docs.godotengine.org/en/4.6/tutorials/scripting/cpp/gdextension_cpp_example.html |
| VCS ignore (`.godot/`) | https://docs.godotengine.org/en/stable/tutorials/best_practices/version_control_systems.html |
| godot-cpp template | https://github.com/godotengine/godot-cpp-template |

## `.gdextension` sections

### `[configuration]`

- `entry_symbol` — must match the C++ register entry.
- `compatibility_minimum` (and optional `compatibility_maximum`).
- `reloadable=true` useful while iterating debug builds.

### `[libraries]`

Map feature tags → binary path. Prefer **relative** paths (`./bin/...`) so the
addon works when moved under another project’s `addons/`.

Common tags: `linux.debug.x86_64`, `linux.release.x86_64`, `windows.*`,
`macos.*`, plus `editor` when needed.

### `[dependencies]`

Dictionary of native dependency path → optional export subdirectory.
Used so **export** packs third-party libs with the game. Empty subdirectory
string = next to the executable (macOS often needs `Contents/Frameworks`).

This is the Godot-native answer to “how do I ship `libonnxruntime.so` / other
vendor libs?” — declare them here; keep files under the addon `bin/`.

Runtime loading may still use the dynamic linker / explicit `dlopen` beside
the extension; do not treat `[dependencies]` as magic auto-`dlopen` on every
platform. Still: undeclared deps = broken exports and “works on my machine”.

## VCS

Ignore entire `.godot/` (project cache). Generate editor metadata via
Project → Version Control → Generate Version Control Metadata when useful.

### `extension_list.cfg`

Headless first run can miss GDExtensions until
`.godot/extension_list.cfg` lists them
(https://github.com/godotengine/godot/issues/53163). CI workaround: write that
file in the smoke script; do not commit the folder.

## Layout variants

| Style | When |
|-------|------|
| `demo/` + `src/` + `godot-cpp/` (docs example) | Learning / single-extension repos |
| `project/addons/<name>/` (cpp-template / Asset Library) | Distributable addon |
| Repo-root `addons/<name>/` + thin `demo/` symlink | Portable addon layout — keep the demo thin |

## Export pitfalls

- Native `.so`/`.dll` are not “imported resources”; `[libraries]` /
  `[dependencies]` + export filters matter.
- Build `template_*` for exported games, not only `editor`.
- Wrong feature keys in `.gdextension` → silent load failure.

## Native runtime compatibility

Vendor runtime, FHS and libstdc++ constraints may require a reviewed
loader/layout correction. Document exact known issues rather than treating
leaks or skipped teardown as acceptance. Keep relative manifests, native
dependency declarations, untracked cache, matched godot-cpp and clear
headless readiness evidence.

## Embedded Wayland / Vivante bring-up

- Separate compositor acceleration from application acceleration. Weston
  loading `g2d-renderer.so`, `libg2d-viv`, and `libGAL` proves the compositor's
  G2D path; it does not prove a Godot EGL context can be created.
- Godot 4 Compatibility on embedded Linux requires an OpenGL ES 3-capable EGL
  path. A successful `weston-simple-egl` or GLES2 client is useful evidence but
  is not sufficient proof for Godot 4.
- Prefer native Wayland plus `gl_compatibility`/`opengl3_es` on a constrained
  display appliance. Avoid XWayland unless a Godot 3 fallback experiment
  specifically requires its X11/GLX platform.
- On strict vendor EGL implementations, request a window-capable config with
  `EGL_SURFACE_TYPE=EGL_WINDOW_BIT` and an API-compatible
  `EGL_RENDERABLE_TYPE` before creating the context. A loosely selected colour
  config can make `eglCreateContext` fail with `EGL_BAD_MATCH`.
- Proof order: query EGL/GLES capabilities, run a native Wayland EGL sample,
  run an ES3-capable diagnostic, then launch an actual Godot scene with the
  target renderer. Headless smoke only proves the binary and project load.
- Audit Yocto diagnostic recipes before adding them to GLES-only images. In
  OE-Core 8.5.0, `mesa-demos`' Wayland PACKAGECONFIG depends on
  `virtual/libgl` and its X11 path pulls `libglu`; use a dedicated GLES flavour
  such as `glmark2`'s `wayland-gles2`/`drm-gles2` unless desktop GL is provided.

### Review parity and FRT touch

For demos reviewed through HTML5 but shipped through Godot 3 FRT, use one
acceptance table covering both outputs: control activation, scrolling/dragging,
clock and data refresh, offline/restart behaviour, imported branding assets,
and target fullscreen geometry. Web `MouseButton` success does not cover a
Wayland touchscreen.

An inspected FRT 3.6.3 SDL2 adapter handled keyboard, mouse and joystick
events without dispatching finger events; inspect the actual project pin
rather than assuming this limitation applies to all FRT releases.
First verify kernel `evdev`, libinput and Weston; then test an explicit
`SDL_TOUCH_MOUSE_EVENTS=1` compatibility bridge. The durable platform fix is to
map finger down/motion/up in FRT and add a board touch smoke. Avoid compensating
for a backend omission with per-button application hacks.

## GDScript vs C++

Godot has **two** coding surfaces that look similar and are not:

| Layer | Language | Math min/max |
|-------|----------|--------------|
| Demo / UI scripts (`.gd`) | GDScript | GlobalScope `mini`/`maxi` (int) vs `minf`/`maxf` (float); also `min`/`max` Variant |
| GDExtension native | C++ (godot-cpp) | `std::min` / templates — no `mini`/`minf` split |

### Silent truncate (real bug)

```gdscript
# BAD — mini casts args to int → 1.87 becomes 1
var x0 := _t_to_x(mini(sel_t0, sel_t1))

# GOOD
var x0 := _t_to_x(minf(sel_t0, sel_t1))
```

Same family: `clampi` vs `clampf`, `absi` vs `absf`. Prefer the `*f` / `*i`
suffix that matches the domain. Indices and `Array.size()` → int helpers are
correct.

### Other C++→GDScript traps

- **Integer division:** `5 / 2 == 2` in GDScript; use a float operand.
- **Float equality:** prefer `is_equal_approx(a, b)`.
- **Typed arrays:** element type on both sides when you care about analysis.
- **Signals / `call`:** duck-typed; C++ static checks do not apply in `.gd`.

### Why CI often misses it

Headless smoke / ONNX export jobs do not typecheck GDScript GlobalScope
int-vs-float helpers. Review UI time/pixel math with
`rg '\bmini\(|\bmaxi\(|\bclampi\('` on `.gd` float paths, or a tiny lint
script in the demo CI.

Docs: [GlobalScope](https://docs.godotengine.org/en/stable/classes/class_%40globalscope.html)
(`minf`, `mini`, …).
