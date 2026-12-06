# Godot project dependencies

The actual project must pin the engine, templates and native runtime. GDExtension
and godot-cpp guidance applies to Godot4; Godot3/FRT has a different native API
and launch/input contract. Do not copy Godot4 APIs or GDScript helpers to Godot3
without checking the exact version. The manifest's any-host declaration is a
planning placeholder, not a claim every renderer/platform works.

godot-cpp and SCons are conditional for native extensions; a pure GDScript
project does not need them. Match the engine minor/ABI, platform feature tags,
compiler/runtime, export templates and external library licences. Project-local
model metadata, producer/consumer workflows and private product assets are not
bundled. Relative library/dependency declarations do not alone prove export or
runtime dynamic loading.

All guidance remains unqualified for a running engine here. Migration tests
check source boundaries and references only, not parsing a real project,
compiling godot-cpp, exporting, rendering, EGL compatibility or physical touch.
Use actual engine smoke, packed/export parity, target rendering and touch evidence
before claiming support. Deployment, external asset publication and production
launch changes require their own authority and licence/source obligations.
