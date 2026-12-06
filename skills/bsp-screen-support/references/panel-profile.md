# Panel profile record

Record enough evidence to reuse the module without rediscovering its bring-up.

## Required fields

- Profile name and exact manufacturer/module part number
- Controller count and arrangement (single, cascaded/multidrop, dual-link)
- Specific DTS compatible plus controller-family fallback
- Native active area and physical dimensions
- Pixel clock; front porch, sync width, and back porch on both axes
- Lane count, pixel format, traffic mode, continuous/non-continuous clock
- LP/HS command state and generic-versus-DCS packet requirements
- Power rails, GPIO meaning, reset/power sequence, and delays
- Initialization sequence source and revision
- Backlight implementation
- Native touch geometry and required transform
- Physical mounting orientation and fbcon rotation
- Source documents and human/vendor guidance
- First known-good build/target, observed test pattern, and limitations

## Module-specific reference evidence

Keep the actual selected module, controller descriptors, timing/init
values, carrier GPIO meaning, product mounting/touch transforms,
known-good build identity and dated bench results in the private
project profile. Fill every required field above from primary
module/controller evidence and the actual board schematic.

An upstream panel with a similar controller may inform timing/link
diagnosis but is not the same glass, vendor init or power sequence.
Do not promote a nearly working historical setting to the current
reference or transfer one product's acceptance to another.
