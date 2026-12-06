# Hardware documents, schematics, and register tables

Use this helper when the task depends on interpreting a datasheet, reference
manual, schematic, pin table, register map, or PDF screenshot.

Typical trigger phrases:

- "what does this pin do?"
- "is this GPIO polarity right?"
- "read this datasheet table"
- "check these register settings"
- "does this schematic mean..."
- "is this the right device / driver family?"

## Default posture

- Search existing project rules, code, bench notes, and prior fixes before
  treating the PDF or schematic as a blank-sheet problem.
- Slow down before recommending code.
- Separate **verified fact** from **inference** from **guess**.
- Prefer a short derived table over a long prose explanation.
- If the source is ambiguous enough to change hardware behavior, flag it for
  the principal to decide instead of guessing.

## Prior evidence first

Before spending tokens on a fresh interpretation, check whether we already have
proven local knowledge:

- existing project rules / memories
- working scripts or register-apply tools
- known-good DTS / driver code
- bench notes or prior test write-ups

If prior evidence and the document disagree, do not silently choose one. Show
the conflict in the derived table and explain what would resolve it.

## Derived table first

Before proposing DTS, driver, register, or wiring changes, produce a compact
table like:

| Item | Source | Verified fact | Inference / risk | Needs decision? |
|------|--------|---------------|------------------|-----------------|
| pin / net / register | schematic page, PDF page, code path | what the source literally says | what we think it means in software | yes/no |

Keep it short. The goal is to make the reasoning auditable.

When useful, add one more column:

| Measured or inferred? |
|-----------------------|
| scope / log / live register / guessed from docs |

For polarity / reset / enable questions, prefer this variant:

| Item | Source | Desired physical idle | Logical/software setting | Resulting physical state | Risk |
|------|--------|-----------------------|--------------------------|--------------------------|------|

## PDF confidence gate

- If the PDF text/table is clear, quote the minimum needed and proceed.
- If OCR, scan quality, or table layout is ambiguous, say so explicitly.
- Ask for the page, screenshot, zoomed crop, or exact excerpt rather than
  "reading through" uncertainty.
- Do not invent bit names, reset values, addresses, or table rows from a fuzzy
  render.

## Register-table workflow

When working from register settings or tables:

1. Confirm the **exact device variant** and document family first.
2. Extract only the rows/fields needed for the current change.
3. Record:
   - register address / page / bank if relevant
   - field name and bits
   - stated reset/default value
   - desired programmed value
   - write ordering or sequencing constraints
4. Mark anything inferred from surrounding text as inference, not fact.
5. Call out when a value came from an existing working script/driver rather
   than directly from the PDF.

Do not paraphrase a large table into "basically set these few things" unless the
derivation is shown.

## Schematic review workflow

For nets, GPIOs, resets, enables, clocks, and interrupts:

1. Identify the **real path** end-to-end:
   - source chip/pin
   - intermediate inverters, level shifters, gates, buffers
   - SoC pad / DTS consumer
2. State the **electrical truth** at the wire first, then the software meaning.
3. Derive idle vs asserted level explicitly.
4. Only then map to DTS flags, driver polarity, or reset semantics.
5. For yes/no questions like "does this release reset?", answer in terms of the
   resulting **physical** wire state, not just the DTS property name.

Never let a net name like `nRESET#` or a property name like `output-high`
shortcut the derivation.

## Pre-build electrical sanity check

For a new PCB or electrical revision, review the schematic and exact BOM
against current manufacturer datasheets/errata before recommending fabrication
or assembly release. Reconcile substitutions and as-built changes before first
power-on. If source documents are unavailable, mark the check incomplete;
do not infer a pass from an EVK, a compile, or matching nominal VIO rails.

1. Check **every connected interface pin**, not just bus TX/RX: reset,
   interrupt/status, enable/sleep/wake, boot straps, debug, clocks and analog
   references. Include unused pins with required biasing. Verify exact suffix,
   package and pin numbers on both ends.
2. Trace each pin's actual electrical domain. Look up internal pull-up/down
   rails, open-drain versus push-pull behaviour and reset/default states;
   **VIO does not necessarily govern every pin on a device**. Include external
   resistors, level shifters, protection parts and all shared-net drivers.
3. Compare worst-case VOH/VOL with receiver VIH/VIL at real supply tolerances.
   Separately check absolute maximum voltages and injection-current limits:
   abs-max compliance alone is not functional compatibility. Verify pull-up
   voltage/current and sink capability rather than assuming open-drain is safe.
4. Check power-up/down order, partial-power/unpowered I/O tolerance,
   back-powering through protection diodes, reset assertion/release and debug
   probe reference voltage. Check analog/reference constraints independently
   of the digital VIO rail. Review bus termination/bias and clock requirements.
5. Record a compact pin/net compatibility table with source revision and
   page/section, driver/pull-up rail, receiver rail/limits, worst-case result,
   confidence, and unresolved issue/owner. Distinguish document-derived facts
   from measurements. Missing BOM or unclear limits remain open, not green.

An unresolved potential overvoltage, contention or back-power path blocks a
recommendation to release/build or power the affected hardware until the
hardware owner reviews a remedy and supporting evidence is recorded. Safe,
unrelated software work may continue. Disabling a GPIO in firmware does not
remove a physical pull-up or make an unsafe connection safe. Do not prescribe
cut traces, resistors or level shifters without reviewing the resulting circuit.

Example: TI TCAN11623-Q1 has a VIO supply for logic, but its bidirectional
open-drain nRST is internally pulled to VLDO3 (3.3 V). A direct connection to
a 1.8 V MCU pad can violate that pad's limit despite matching VIO on the bus
pins. Verify the exact part's nRST section and the receiver's pad limits;
do not generalise this rail to all CAN transceivers.
Source: [TI TCAN1162x-Q1 datasheet SLLSF83B](https://www.ti.com/lit/ds/symlink/tcan11623-q1.pdf),
revised July 2025, section 7.3.11 (nRST), PDF page 21; the pin table identifies
VLDO3 as the 3.3 V regulated output. Recheck the current revision for actual design work.

Deliver findings as an engineering review for human hardware sign-off.
An AI sanity check supplements, rather than replaces, schematic peer review,
ERC/DRC and subsequent bench measurements; it is not an automatic release gate
approval or proof that every electrical fault has been excluded.

## Family / part-number disambiguation

Do not merge similar-looking devices or driver families without proving they are
the same thing for this task.

Check explicitly:

- exact part number / suffix
- bus address
- signal role in this design
- Linux driver family
- user-facing ALSA / device / board name

Check distinct bus addresses, roles and driver families separately.
A vendor family download can legitimately support several parts;
prove inclusion from its actual supported-device list.

## Worked polarity example

### 1. GPIO polarity: `GPIO_ACTIVE_LOW` plus `output-high`

Question shape: "Does `output-high` release `nRESET#`?"

| Item | Source | Verified fact | Inference / risk | Needs decision? |
|------|--------|---------------|------------------|-----------------|
| net name | schematic / DTS | net is named `nRESET#` | active-low naming is electrical, not Linux logical polarity | no |
| DTS flag | DTS | `GPIO_ACTIVE_LOW` inverts logical 1 -> physical low | `output-high` may assert reset, not release it | yes |
| confidence | rule + scope/debug gpio | software/logical mapping is known; board idle level may still need measurement | implementing without derivation can hold hardware in reset | yes |

Correct behavior: derive **physical idle** and **physical asserted** first, then map to DTS. Do not read the English word "high" as the electrical wire state.

For register writes, extract the full address, access path, value,
prerequisites and ordering from the exact device documentation.
A matching short register name is not sufficient evidence.

## Private / licensed document handling

- Do not commit private PDFs or large excerpts into repos.
- Quote only the minimum needed for the engineering decision.
- Point to the user's local copy when needed; do not treat a private PDF as a
  repo artifact.
- If the document is licensed/private and the quoting boundary is unclear, flag
  it for the principal to decide before copying more than a minimal excerpt.

## Clock / bitrate maxima

Before raising SPI SCLK, CPU/PLL, CAN bitrate, or similar: read the binding
part’s datasheet max and stay at or below it. Pattern:
`no-overclock-above-datasheet` (see [SKILL.md](SKILL.md) /
[reference.md](reference.md#datasheet-clock--interface-maxima)). Over-spec
needs the principal’s written **lab-only** acceptance — not a silent DT bump.

For bus bring-up / soak ladders (I²C / SPI / CAN): soak at that datasheet
max first, then step down until reliable — pattern
`bus-soak-max-then-step-down`
([reference.md](reference.md#bus-soak-rate-ladder)). Reliability is the goal;
max-first is soak speed only.

## When to stop and ask

Stop and ask the principal before implementation when:

- the PDF evidence is ambiguous
- the part identity is uncertain
- the schematic path includes inversion or gating you cannot fully trace
- the register sequence could damage hardware or leave the board unbootable
- two sources disagree and you cannot resolve the precedence cleanly
- a proposed clock/bitrate exceeds the vendor datasheet max (unless the principal
  already wrote lab-only over-spec acceptance)

In those cases, present the derived table and the smallest set of decision
points.

## Answer shape

For these tasks, prefer:

1. **Outcome / best current read**
2. **Derived fact table**
3. **What is measured vs inferred**
4. **Smallest safe next step**
