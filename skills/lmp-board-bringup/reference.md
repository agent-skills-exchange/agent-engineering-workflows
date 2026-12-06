# LmP board bringup — reference map

Use this as a short directory, not a long field manual.

## Topical refs

- New machine / BSP checklist:
  [bsp-checklist.md](bsp-checklist.md)
- Fast flash / boot / serial iteration loop:
  [flash-loop.md](flash-loop.md)
- IMX95-specific pitfalls, layout, and mfgtool caveats:
  [imx95-pitfalls.md](imx95-pitfalls.md)

## Shared policy

- Repo/layer/MACHINE scoping:
  [embedded-engineer repo policy](../embedded-engineer/repo-policy.md)
- Foundries CI spend and batching:
  [embedded-engineer Foundries CI](../embedded-engineer/foundries-ci.md)
- Device-tree source of truth: identify the actual canonical BSP DTS
  and any kernel compatibility symlink in the private project profile.
  Edit the canonical file, not its symlinked view.

## When to use which

- "What files and layers do I need for a new MACHINE?" -> `bsp-checklist.md`
- "How do I iterate without reflashing everything?" -> `flash-loop.md`
- "Why is IMX95 / FRDM doing something weird?" -> `imx95-pitfalls.md`
- "How do I USB-flash **the recorded i.MX8MM variant** (8MM)?" -> [imx8mm-uuu-fastboot.md](imx8mm-uuu-fastboot.md) — **`0134`**, `mmcblk2`, `mmcdev 2`
- "How do I USB-flash **the recorded i.MX93 board** (93)?" -> [imx93-uuu-fastboot.md](imx93-uuu-fastboot.md) — **`014e`**, `mmcblk0`, `mmcdev 0`
- "Which family am I on?" -> [flash-loop.md](flash-loop.md) § STOP — pick family first

If this file starts growing again, split by topic instead of rebuilding another
omnibus reference.

## Factory moves (hard gate)

Never change a board’s Foundries **factory** without the principal's
explicit, verified action-bound authorisation (re-registration,
cross-factory OTA or another factory's image). Signing and TUF roots
are factory-bound; cross-factory moves can boot-loop. Historical
incidents remain private. Staying in one factory does not waive
the authority required for the actual update or flash.

## uuu / SoC family notes

- [imx8mm-uuu-fastboot.md](imx8mm-uuu-fastboot.md) — the recorded i.MX8MM variant / 8MM (`0134`, often `mmcblk2`)
- [imx93-uuu-fastboot.md](imx93-uuu-fastboot.md) — the recorded i.MX93 board / 93 (`014e`/`0152`, `mmcblk0`); the recorded flash host two-phase uuu
- Do not copy 93 flash notes onto 8MM (pattern `imx-uuu-family-not-interchangeable`)
