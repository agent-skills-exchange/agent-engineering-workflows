# Display BSP prerequisites

The mandatory private display-lab profile supplies the actual module/controller
documents and permitted vendor init data, carrier schematic/power/reset wiring,
BSP/kernel/bootloader source locks, compositor/touch policy, target access, build
tools, signed images, approved operations and recovery. No complete implementation
of the named DISPLAY_* layer pattern is bundled with this guidance.

Use the real deployed DT/driver binding and physical display/touch measurements;
evtest is a separately provisioned input diagnostic, not proof of the complete
hardware/IRQ/controller path. Actual systemd/Yocto/Foundries tools and access are
part of the required project profile, not an installer inferred from examples.

The public profile schema preserves the required fields, but a private product's
module timings, mounting, GPIO meanings and dated known-good build/bench evidence
are not public acceptance. Similar upstream glass is not an interchangeable module.
Keep the complete private original available to its project owner.

This source intentionally retains references to embedded-engineer and
lmp-board-bringup; their complete useful source is still being reviewed for this
collection. They are unresolved publication prerequisites, not fabricated stubs.
Weston screenshot/injection work is a separate task-scoped workflow. No flashing,
OTA, input injection, register changes, service operation or hardware test follows
from reading or checking this source.
