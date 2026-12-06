# i.MX8MM (the recorded i.MX8MM variant / the recorded 8MM board) — uuu / SDP flash notes

> Board-specific examples below are historical reference, not ready-to-run
> commands or universal SoC layouts. Verify exact board/storage/artifact/tool
> identities, live authority and recovery through the required private project
> profile. No flash, erase, fuse or service operation is authorised here.


**Scope: i.MX8MM only.** For the recorded i.MX93 board / i.MX93 use
[imx93-uuu-fastboot.md](imx93-uuu-fastboot.md) — different SDP PID (`0134` vs
`014e`), different eMMC boot node (`mmcblk2` vs `mmcblk0`), different `mmcdev`.
For i.MX95 use [imx95-pitfalls.md](imx95-pitfalls.md) + `flash-imx95-foundries.sh`.
**Do not copy commands across families** (pattern `imx-uuu-family-not-interchangeable`).

## Required private lab profile

Obtain the actual operator SOP, board identity, flash host, USB/UART
mapping, power route, factory, artifact fetcher/helper and prior
recovery state from the private project profile. Console banners
are not board identity. Historical sessions remain private; their
useful lessons are family gating, exact mfgtool cwd and separate
console/network proof, not a current qualification claim.

## Do this properly

1. **Confirm family** — SDP must be **`1fc9:0134`**, not `014e` (93) or 95 PIDs.
2. Pin the exact target flash package and WIC SHA256 on the approved
   flash host using the separately qualified project artifact fetcher.
3. Only if the exact board's approved destructive recovery requires it,
   blank its verified boot partitions; confirm **`0134`** on its flash host.
4. **SDP→FB** with **`cd` into mfgtool dir** — see § Working directory below.
   Use the reviewed matched recovery mfgtool from the private profile for SDP. Gate
   **`0152`** (abort **`0151`** — the recorded project CI mfgtool stick).
5. FB: scripts from **flash-pkg root**; `mmcdev`/`emmc_dev` **2**; split erase →
   WIC → bootloaders/sit/partconf/fuse; reconcile/stop only the exact owned job before retry.
6. End FB with stock **`FB: done`** (match the recorded lab factory `full_image.uuu` tail — **no
   `fuse prog`** in split scripts; hangs on already-fused boards). With **OTG
   still on the approved flash host**, the host keeps **`1fc9:0152`** until you **`sudo fastboot
   continue`** — the approved private power route cycle alone does **not** exit fastboot when VBUS
   powers the board. Do **not** use **`FB: acmd boot`** in automation (uuu
   never returns); use **`fastboot continue`** instead.
7. Console (ser2net or minicom) → approved persistent network → then ping/SSH.
8. Wedges: use only the verified board-specific power/USB recovery,
   then restart from the family/identity gate, not a blind erase.

### Working directory (critical — 2026-08-26)

`imx-boot-mfgtool` and `u-boot-mfgtool.itb` live in
`mfgtool-files-<8mm-machine>/`, **not** the flash-pkg root.

| Step | Run from | Script |
|------|----------|--------|
| SDP | **`…/mfgtool-files-<8mm-machine>/`** or **the private profile's matched recovery directory** | `sdps_only.uuu` / `bootloader.uuu` |
| FB erase/WIC/boot | **flash-pkg root** (sibling `.wic.gz`, `imx-boot-*`) | `fb1_erase.uuu`, `fb2_wic.uuu`, `fb3_boot.uuu` |
| Stock one-shot | **`…/mfgtool-files-<8mm-machine>/`** | `full_image.uuu` (uses `../` paths) |

Running `sdps_only.uuu` from the pkg root → **`can't find imx-boot-mfgtool`**.
Agents: prefer **split FB scripts** after alt-mfgtool SDP, not one monolithic run.

### Console vs OTG (2026-08-26)

| Cable | USB on the approved flash host | Purpose |
|-------|------------|---------|
| CP2105 UART | `10c4:ea70` (bench hub) | Console only — the private profile's actual serial endpoint/device |
| OTG data | **`1fc9:0134`** / **`0152`** | **Programming only** — required for `uuu` |

Seeing CP2105 connected does **not** mean programming USB is connected.

### Agent hygiene

| Do | Don’t |
|----|--------|
| `Path.write_text` for `.uuu` beside images | Nested SSH heredocs; scripts only under `/tmp/` |
| Trust console **hostname** | Trust ser2net **banner** text |
| If an existing console owns the actual UART, use that session or ask to quit | Conclude “UART missing / wrong board” from empty nc |
| One gated flash step at a time | Background uuu/power-cycle piles; ping-first |

## SoC cheat-sheet

| Item | i.MX8MM (the recorded i.MX8MM variant) | i.MX93 (the recorded i.MX93 board) |
|------|-----------------|----------------------|
| BootROM SDP | **`1fc9:0134`** | **`1fc9:014e`** |
| Fastboot | `1fc9:0152` | `1fc9:0152` |
| eMMC boot | **`mmcblk2boot*`** | `mmcblk0boot*` |
| Root disk | `/dev/mmcblk2` | `/dev/mmcblk0` |

## What works / fails (2026-07-30)

### Works

| Step | Detail |
|------|--------|
| SDP→`0152` | The matched alternate recovery mfgtool; not the project owner CI until fixed |
| FB payload | the project owner Target WIC + imx-boot + u-boot.itb + sit; `mmcdev` **2** |
| Scripts | Inside flash-pkg; relative names; split FB scripts |
| Hard cut | The approved board-specific power control |
| Bring-up proof | Expected boot-device transition and actual approved board banner on UART (minicom or ser2net) |

**Open debt:** fix the project owner CI mfgtool `0151` stick; until then alt mfgtool for SDP
only. Always sha256-pin Target WIC (a provisional package WIC can differ from the final target artifact).

### Fails / anti-patterns

| Mistake | Result |
|---------|--------|
| the project owner CI mfgtool SDP | Stuck **`0151`** |
| `ucmd reset` as run mode | Back to **`0134`** |
| Banner “the recorded product” while flashing the recorded i.MX8MM variant | Misread — banner ≠ board |
| Ping before console/Wi‑Fi | False “flash failed” |
| the approved private power route cycle only after **`FB: done`** | Stuck **`0152`** — run **`sudo fastboot continue`** |
| Custom **`fuse prog`** in split `fb3_boot` | Hang at fuse / false “flash incomplete” |
| Heredoc / wrong script dir | `fail open file` / missing mfgtool |
| SDP `.uuu` from **flash-pkg root** | `can't find imx-boot-mfgtool` |
| Assume CP2105 = flash ready | No `1fc9`; uuu waits forever |
| Flash the project owner OTA image for the recorded lab factory bench | Wrong factory, missing `vix-apps` |
| `mmc rescan` | Fail on alt mfgtool U-Boot |

### `ucmd` / `acmd` / `reset`

| Command | Meaning |
|---------|---------|
| `FB: ucmd …` | Wait for U-Boot command |
| `FB: acmd …` | Never-return (`boot`, `booti`, `run …`) |
| `FB: ucmd reset` | Chip reset only → BootROM |

## Force SDP from Linux

```bash
echo 0 > /sys/block/mmcblk2boot0/force_ro
echo 0 > /sys/block/mmcblk2boot1/force_ro
dd if=/dev/zero of=/dev/mmcblk2boot0 bs=1M count=4 || true
dd if=/dev/zero of=/dev/mmcblk2boot1 bs=1M count=4 || true
sync
reboot
```

OTG must already be on the hw-lab laptop.

## Script sketches

SDP (alt mfgtool dir):

```text
uuu_version 1.2.39
SDP: boot -f imx-boot-mfgtool
SDPV: delay 1000
SDPV: write -f u-boot-mfgtool.itb
SDPV: jump
```

FB (inside Target flash-pkg; prefer split in practice):

```text
uuu_version 1.2.39
FB: ucmd setenv fastboot_dev mmc
FB: ucmd setenv mmcdev 2
FB: ucmd setenv emmc_dev 2
FB: ucmd mmc dev 2
FB: ucmd mmc dev 2 1; mmc erase 0 0x2000
FB: flash -raw2sparse all lmp-factory-image-<8mm-machine>.wic
FB: flash bootloader imx-boot-<8mm-machine>
FB: flash bootloader2 u-boot-<8mm-machine>.itb
FB: flash bootloader_s imx-boot-<8mm-machine>
FB: flash bootloader2_s u-boot-<8mm-machine>.itb
FB: flash sit sit-<8mm-machine>.bin
FB: ucmd if env exists emmc_ack; then ; else setenv emmc_ack 0; fi;
FB: ucmd mmc partconf 2 0 1 0
FB: done
```

Post-FB (OTG still connected — mandatory on the approved flash host):

```bash
sudo fastboot continue   # Resuming boot OKAY → 1fc9 disappears, Linux starts
```

## Related

- Flash loop: [flash-loop.md](flash-loop.md)
- i.MX93: [imx93-uuu-fastboot.md](imx93-uuu-fastboot.md)
- Actual operator SOP, package layout, registry, named lab overlay
  and previous session evidence remain in the private project profile.
