# LmP board bringup — flash loop

Use this to reach the OTA boundary safely. Flash, boot, prove persistent network
and updater enrolment, then stop reflashing routine application/BSP iterations.

## STOP — pick family before any command

**i.MX8MM, i.MX93, and i.MX95 are not interchangeable.** One wrong `mmcdev`, boot
partition, SDP script, or flash script can wedge USB or brick eMMC.

| Check | i.MX8MM (the recorded i.MX8MM variant) | i.MX93 (the recorded i.MX93 board) | i.MX95 |
|-------|-----------------|----------------------|--------|
| MACHINE | `<8mm-machine>` | `<93-machine>` | `imx95-*` |
| Family note | [imx8mm-uuu-fastboot.md](imx8mm-uuu-fastboot.md) | [imx93-uuu-fastboot.md](imx93-uuu-fastboot.md) | [imx95-pitfalls.md](imx95-pitfalls.md) |
| BootROM SDP | **`1fc9:0134`** | **`1fc9:014e`** | (see 95 note) |
| Fastboot gadget | `1fc9:0152` | `1fc9:0152` | `1fc9:0152` |
| eMMC boot HW part | **`/dev/mmcblk2boot*`** | **`/dev/mmcblk0boot*`** | (see 95 note) |
| FB `mmcdev` | **2** | **0** | (see 95 script) |
| Lab flash host | Required private board profile | Required private board profile | Required private board profile |
| Helper interface | Qualified private 8MM helper | Qualified private two-phase uuu | Qualified private 95 helper |

If `lsusb` shows **`0134`** → 8MM path only. **`014e`** → 93 path only. Do not
guess from ser2net banner text (“the recorded i.MX93 board” on the CP2105 cable ≠ board identity).

## Pick the right family note first

| MACHINE / SoC | Flash / SDP notes |
|---------------|-------------------|
| `<8mm-machine>` (8MM) | [imx8mm-uuu-fastboot.md](imx8mm-uuu-fastboot.md) — SDP `1fc9:0134`, boot `mmcblk2boot*`, `mmcdev 2` |
| `<93-machine>` (93) | [imx93-uuu-fastboot.md](imx93-uuu-fastboot.md) — SDP `1fc9:014e`, boot `mmcblk0boot*`, `mmcdev 0` |
| `imx95-*` | [imx95-pitfalls.md](imx95-pitfalls.md) + `flash-imx95-foundries.sh` |

Shared rules across **8MM/93 only** (not 95): two-phase uuu (SDPS-only script,
then FB-only while `0152` is already up); wedged `0152` requires the approved board-specific recovery;
**programming OTG** is separate from the CP2105 **console UART**.

## Common mistakes (agents)

| Mistake | Symptom | Fix |
|---------|---------|-----|
| Run SDP `.uuu` from **flash-pkg root** | `can't find … imx-boot-mfgtool` | **`cd` into the exact board's mfgtool directory** first; paths are relative |
| Use the recorded i.MX93 board eMMC wipe on the recorded i.MX8MM variant | Wrong boot part / no SDP | Wipe **`mmcblk2boot*`** only (8MM) |
| Use the recorded i.MX8MM variant wipe on the recorded i.MX93 board | Wrong boot part | Wipe **`mmcblk0boot*`** only (93) |
| Trust CP2105 on USB = programming OK | No `1fc9` during flash | Console UART ≠ OTG data port |
| Single monolithic uuu SDPS+FB | Hang at `Wait for Known USB Device` | **Two phases**: SDPS-only, then FB-only |
| the recorded project CI mfgtool SDP on 8MM | Stuck **`1fc9:0151`** | Use the qualified matched SDP recovery payload; gate **`0152`** |
| `FB: ucmd reset` as “boot Linux” | Back to **`0134`** with OTG | Stock **`FB: done`**, then **`sudo fastboot continue`** |
| the approved private power route only after **`FB: done`** | Stuck **`0152`** (VBUS) | **the authorised host's `fastboot continue`** |
| **`fuse prog`** in split fb3 | Hang / false retry loops | Match stock **`full_image.uuu`** — partconf + **`FB: done`** only |
| `flash-imx95-foundries.sh` on the recorded i.MX8MM variant | Wrong artifacts / mmc layout | Open [imx8mm-uuu-fastboot.md](imx8mm-uuu-fastboot.md) instead |
| Ping before console after flash | False “flash failed” | Console hostname → Wi‑Fi → ping |

## Core commands

**i.MX95 only** (not the recorded i.MX8MM variant / not the recorded i.MX93 board):

```bash
./scripts/flash-imx95-foundries.sh prep TARGET
./scripts/flash-imx95-foundries.sh check TARGET
./scripts/flash-imx95-foundries.sh run TARGET
./scripts/flash-imx95-foundries.sh run-bootloader TARGET
./scripts/flash-imx95-foundries.sh boot-test TARGET
```

**i.MX8MM:** invoke only the qualified private board-specific helper
with the exact approved target after reading the family note. Its
implementation, artifact fetcher and host paths are not bundled.

Use `boot-test` (95 script) after flashing if you want proof without another full flash.

## When a new target is needed

| Change | New Foundries target? |
|--------|------------------------|
| Reuse existing artifacts for flash/retest | No |
| Bootloader-only retest with existing artifacts | No |
| New WIC / boot layout / mfgtool / rootfs | Yes |

## Lab loop

```text
identify family -> pin target artifacts -> wipe boot / SDP
-> SDPS-only (cwd correct!) -> gate 0152 -> FB erase -> FB WIC -> FB boot
-> console hostname -> Wi-Fi -> ping/SSH
```

## Flash → OTA transition gate

Do not keep flashing merely because the board began life on the bench. Cross the
gate once all pass signals exist:

1. Boot reaches the expected shell over serial/`ser2net`.
2. Network survives reconnect/reboot and resolves the update service.
3. The device is enrolled in the intended factory and tag.
4. `aktualizr-lite`/`aklite` is active, checks TUF successfully, and the portal
   records a recent device check-in.

After the gate, the normal Linux/LmP loop is:

```text
source fix -> Foundries target -> device OTA download/apply -> reboot/finalize
-> serial proof -> next fix
```

Use full WIC/mfgtool flashing again only for blank storage, recovery, a broken
boot/updater/network path, or bootloader/partition/layout changes that OTA does
not safely cover. Never call an OTA complete from “applied” alone: require the
post-reboot target/hash and successful finalization.

## Useful env

- `IMX95_MFGTOOL_TARGET`: mfg_tools artifact target if separate from SOTA target
- `WIC_FLASH_MODE=partitions`: when sparse flashing leaves empty GPT / zeroed p1
- `WIC_MODE=uncompressed`: IMX95 fastboot path

## Evidence to keep

- `uuu` log
- serial log
- target number + exact intended **factory** from the project profile
- `lsusb` SDP/FB IDs
- what was flashed: full image vs bootloader only vs boot test only

## Rules

- Do not assume SW1 automation exists.
- Prefer the smallest flash/probe path that answers the question.
- Keep serial proof in the loop; a "successful flash" alone is not enough.
- Before retrying a wedged phase, reconcile and stop only the exact
  owned job/process under its approved recovery procedure; never
  issue a broad process-name kill against unrelated lab sessions.

## Related refs

- BSP completeness: [bsp-checklist.md](bsp-checklist.md)
- IMX95-specific weirdness: [imx95-pitfalls.md](imx95-pitfalls.md)
- IMX8MM the recorded i.MX8MM variant: [imx8mm-uuu-fastboot.md](imx8mm-uuu-fastboot.md)
- IMX93 the recorded product: [imx93-uuu-fastboot.md](imx93-uuu-fastboot.md)
