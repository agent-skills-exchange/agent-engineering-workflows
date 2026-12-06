# Required board-power profile

The private project profile must supply the actual board schematic/power contract,
SoC reference manual and silicon revision, firmware/source lock, sleep-entry helper,
allowed wake sources, probe/console ownership, measurement equipment and approved
flash/recovery operations. Source guidance is not an implementation of the helper
or evidence that any board can switch its rails as described.

Keep dated lab samples, product helper commands, power-contract documents and
recovery state with their private project owners. Their complete original source
is retained privately by this migration, not turned into public acceptance data.
The reusable IRQ/counter, RTC field/W1C and GPC wake-mask traps remain in the
reference, but register semantics and APIs must be checked against the exact
SoC/SDK/Zephyr revision. A historical implementation observation is not universal.

The FRDM/RT118x examples distinguish an always-on BBSM supply, main regulator
control and full-POR wake from WFI resume. Do not transfer a product rail design
to another board or claim datasheet current while debug/USB holds supplies up.
Use the actual current/hold-time/wake measurements, not archived UART success.

Board transport and embedded-engineering skills are separate optional workflow
dependencies, loaded only when the task needs them. No board, probe, power rail,
firmware operation, installer or privileged helper is exercised by package tests.
