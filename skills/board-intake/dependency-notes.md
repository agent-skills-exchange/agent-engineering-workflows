# Board-intake dependencies and private geometry

This package preserves the STEP/pose/handedness/parts-evaluation procedure, not
private boards, product dimensions, drawings, numeric poses, production CAD or
an installed intake pipeline. The actual private profile supplies document and
board identity, revision/source permissions, approved meshing host, workspace,
FreeCAD runtime/exporter, Inspect schema and the real intake/assembly/handedness/
iteration/ribbon helpers. Those helpers are external implementations, not empty
stubs or functionality supplied by these two guidance documents.

Select compatible FreeCAD, OpenSCAD, Python and optional Xvfb from that qualified
profile. The manifest declares tools, not exact versions or a portable AppImage
installer. Verify actual STEP units, body filtering, tessellation tolerances,
world-space App::Part transforms, mesh/export formats and source hashes. A light
fused mesh may be useful for layout but cannot answer every component question.

## Parts evaluation

A gate naming a connector, FPC, body or mating feature requires separable part
evidence: actual multi-part mesh/coloured geometry or a qualified Inspect view
that preserves identity. Stop that gate if only a fused mesh exists. Do not
invent a synthetic ribbon, infer internal coordinates from housing facets or
guess a critical dimension. Use actual measured visible mating features and
proper rigid motion; never mirror/scale hardware to make a shell look right.
Keep the locked PCB fixed and expand/adjust the well or other independent lever.

Field names and helper commands in the source describe an existing external
pipeline, not a newly installed contract. Resolve the actual approved manifest,
output layout, pose/handedness checker and all dependent concepts. A pose-only
pass is appropriate only when its input/geometry boundaries are unchanged;
changed shell geometry needs the real full verification path.

Source STEP, mesh derivatives, AABB/stack notes and product labels may themselves
be proprietary. A table saying an artifact belongs in Git means the actual
project's approved repository, not automatic publication to a public marketplace
or Pages site. Preserve actual permissions/visibility and sign-off order.

## External guidance

Use the separately qualified enclosure-product-loop, enclosure-cad, dfm-assembly,
tool-selection and host-concurrency owners. Their existing implementations and
complete references are not duplicated in this engineering collection. Missing
qualified owners or private helpers block the affected workflow; loading this
skill does not provision them, create workers or grant publication authority.
No STEP rendering, remesh, host access, pose update or external publication runs
in this package's source tests.

Assisted-by: Briar
