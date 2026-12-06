# i.MX93 (the recorded i.MX93 board) — uuu / fastboot flashing on the the recorded flash host lab host

> Board-specific examples below are historical reference, not ready-to-run
> commands or universal SoC layouts. Verify exact board/storage/artifact/tool
> identities, live authority and recovery through the required private project
> profile. No flash, erase, fuse or service operation is authorised here.


**Scope: i.MX93 only.** For the recorded i.MX8MM variant / i.MX8MM use
[imx8mm-uuu-fastboot.md](imx8mm-uuu-fastboot.md) — different SDP PID
(`014e` vs **`0134`**), different eMMC boot node (**`mmcblk0`** vs **`mmcblk2`**),
different FB **`mmcdev`** (**0** vs **2**). For i.MX95 use
[imx95-pitfalls.md](imx95-pitfalls.md). **Do not copy commands across families.**

| | i.MX93 the recorded i.MX93 board | i.MX8MM the recorded i.MX8MM variant |
|--|-------------------|---------------|
| SDP | `1fc9:014e` | `1fc9:0134` |
| eMMC boot wipe | `mmcblk0boot*` | `mmcblk2boot*` |
| FB `mmcdev` | **0** | **2** |
| Family note | **this file** | imx8mm-uuu-fastboot.md |

The following historical board procedure requires the actual qualified
private profile for current host/USB topology, board and artifact
identity. Prior targets, operators and measurements remain private.

## TL;DR (the reliable remote path, no physical straps)

1. **Force SDP by blanking the eMMC boot partitions from running Linux** — SSH in
   and zero `mmcblk0boot0` + `mmcblk0boot1`, reboot → BootROM finds no bootloader
   → falls to USB serial-download (`1fc9:014e`). No boot-strap change needed.
2. **SDPS-boot the mfgtool u-boot with uuu** → board becomes `1fc9:0152`.
3. **Flash with uuu using an FB-ONLY script against the already-present gadget**
   (not the SDPS→FB handoff in one run). uuu sends the `UCmd:` mmc-init android
   fastboot can't, reads the `.wic.gz` directly, and needs no alignment/chunking.
4. **`fastboot reboot`** → boots the flashed image (boot area now valid, straps
   were never touched).

This whole loop is doable over SSH + the serial console with **no one at the
bench**, as long as the board is either running Linux (to blank eMMC) or already
in SDP.

## USB identities

- BootROM serial-download (SDP): `1fc9:014e` — "OO Blank 93".
- mfgtool u-boot fastboot gadget: `1fc9:0152` — "USB download gadget" (FSL).
- Serial console: **`/dev/ttyUSB1`** (CP2105 interface 01). `/dev/ttyUSB0`
  (interface 00) is silent. 115200 8N1.

## Getting into programming mode WITHOUT touching the boot strap

The i.MX93 BootROM, when it can't find a valid bootloader in the configured boot
device, falls through to USB serial-download (SDP, `014e`). So if the board can
still boot Linux, you can **blank the eMMC boot area from userspace** and reboot
to land in SDP — no physical strap/DIP change, no bench operator.

This board boots from the eMMC **boot0** hardware partition (`mmc partconf 0 0 1
0` → BOOT_PARTITION_ENABLE=1; `bootloader_s` mirrors into boot1). Both are 4 MB
and hold the imx-boot container (i.MX container header `00 20 02 87 ...` at
offset 0). Zero both:

```bash
# on the board, as root (boot partitions are force_ro by default)
echo 0 > /sys/block/mmcblk0boot0/force_ro
echo 0 > /sys/block/mmcblk0boot1/force_ro
dd if=/dev/zero of=/dev/mmcblk0boot0 bs=1M    # 4 MB
dd if=/dev/zero of=/dev/mmcblk0boot1 bs=1M    # 4 MB
sync
reboot
```

`dd` only zeros the **data** — it does NOT change the extcsd `PARTITION_CONFIG`
register, so partconf stays boot0-enabled and the reflashed bootloader will boot
normally afterwards. On the next reset the BootROM reads boot0, finds zeros (no
valid container), tries boot1 (also zeroed), then drops to SDP. Verified: board
appeared as `1fc9:014e` on the the recorded flash host ~1 s after `reboot`. (This also proved the
USB-C data cable was fine all along — a board sitting in NORMAL Linux boot simply
doesn't expose `1fc9`, which earlier looked like a dead cable.)

Blanking the boot area is destructive and depends on a verified full
reflash/recovery path that rewrites both bootloader slots and partconf.
A historical successful recovery is not authority or proof for this board.

Use the project's trusted credential and privilege route; do not put
secrets in commands or this package. Reflashing can regenerate SSH
host keys: verify the new key through the approved identity/recovery
path before reconnecting. Never disable host-key verification or
discard the known-hosts trust record to suppress the warning.

## Where to get uuu (use the one from the Foundries target)

**uuu ships inside the Foundries target's `mfgtool-files` artifact** — you do
NOT normally need to download it. `fioctl targets artifacts <target>
<machine>/mfgtool-files-<machine>.tar.gz` unpacks to a dir containing `uuu`,
`uuu.exe`, `uuu_mac_x86`, `uuu_mac_arm`, `imx-boot-mfgtool`, and
`full_image.uuu`. Use the bundled `uuu` first — it's the version validated
against that BSP's mfgtool u-boot. (A historical matched target shipped
`uuu 1.5.179`. If a staging dir is missing it, it's just an extraction slip —
re-unpack the tarball; don't reach for github by reflex.)

Version caveats:

- Distro `uuu` (Ubuntu `1.4.193`) is **too old for i.MX93 SDP** — no output,
  can't boot the mfgtool image. Don't use it.
- The bundled `uuu 1.5.179` was previously seen to **segfault** — but that was at
  the SDPS→FB **hotplug handoff** in a single run, which the two-phase flow below
  avoids. So try the **bundled uuu with the two-phase (SDPS-only, then FB-only)
  procedure first.**
- Only if the bundled binary still crashes, grab a newer one from
  `github.com/nxp-imx/mfgtools/releases` (asset `uuu`). `1.5.243` boots SDP
  cleanly (~3 s) and did the the prior same-factory target FB-only flash fine (exit 0). Any replacement must be separately reviewed and pinned; no staged
  binary or current installation is supplied by this package.

## uuu CAN do the flash — the trick is to avoid the hotplug handoff

Earlier notes said "uuu can't attach to `0152` on this host, use android
fastboot". That was **misdiagnosed**. The failure was the SDPS→FB **hotplug
handoff within a single uuu run**: uuu SDPS-boots the mfgtool, the device
re-enumerates from `014e` to `0152`, and libusb hotplug misses the new device →
uuu hangs at `Wait for Known USB Device Appear...`.

Fix: run uuu in **two phases** so it never has to catch the re-enumeration:

1. **SDPS-only** script boots the mfgtool u-boot; let the board settle at `0152`.
   ```
   uuu_version 1.4.149
   SDPS: boot -f imx-boot-mfgtool
   ```
   `sudo ./uuu sdps_only.uuu` (the bundled uuu from `mfgtool-files`; run under
   `timeout 30`; it may sit at "Wait..." after the board flips to `0152` — that's
   fine).
2. **FB-only** script, run as a fresh uuu invocation while `0152` is already
   present, so uuu attaches to the live gadget immediately:
   ```
   uuu_version 1.4.149
   FB: ucmd setenv fastboot_dev mmc
   FB: ucmd setenv mmcdev 0
   FB: ucmd mmc dev 0 1; mmc erase 0 0x3C00
   FB: flash -raw2sparse all lmp-factory-image-...wic.gz/*
   FB: flash bootloader imx-boot-<93-machine>
   FB: flash bootloader2 u-boot-<93-machine>.itb
   FB: flash bootloader_s imx-boot-<93-machine>
   FB: flash bootloader2_s u-boot-<93-machine>.itb
   FB: ucmd mmc partconf 0 0 1 0
   FB: done
   ```
   `sudo ./uuu fb_only.uuu` from the dir holding the artifacts. This is
   just `full_image.uuu` minus the `SDPS: boot` line, with paths relative to the
   script. Verified: a prior same-factory target, `flash all` from the `.wic.gz` (~2.6 GB) +
   4 bootloader slots + partconf, **exit 0 in ~247 s**.

Advantages over android fastboot: uuu sends the `UCmd:` mmc-init, reads the
`.wic.gz` directly (no decompress, no 4096-alignment, no `-S` chunking), and
does `mmc partconf` / boot-partition erase. **Prefer this.**

## Fallback: android `fastboot` (has real limitations here)

`android fastboot` attaches to `0152` instantly, but the mfgtool `bootcmd_mfg`
runs `fastboot auto` with **no mmc init**, and stock fastboot can't send the uuu
`UCmd:` commands, so:

- `flash all` fails: serial shows **`Not support flash command for current
  device 255`** (device 255 = `fastboot_dev`/`mmcdev` unset).
- `fastboot oem run "setenv fastboot_dev mmc"` → `command oem not recognized`
  (this u-boot has no OEM handler). `flashing unlock` also unrecognized. There is
  **no way to send the mmc-init via android fastboot** on this image.

So android fastboot alone **cannot** flash this mfgtool u-boot. Use uuu (above).
If you must use fastboot for a partition after uuu has already run the mmc-init
in the same u-boot session, note `.wic.gz` is unreadable (decompress first) and
Foundries `*.wic` is only 512-aligned — `fastboot flash all *.wic` then spams
`write_sparse_skip_chunk: don't care size N is not a multiple of the block size
4096`; pad with `truncate -s %1M ...wic` and use `-S 64M` (512 MB default can
reset the board mid-write over the USB2 hub).

## Reboot behaviour (updated)

- **`fastboot reboot` boots the flashed image** once the eMMC boot area is valid
  and the boot strap is NORMAL. Verified on a prior same-factory target: `Rebooting OKAY`, no `1fc9`
  reappears (correct — Linux doesn't expose the gadget), clean boot to `login:`.
- The earlier "board never came back on USB after `fastboot reboot`" was a
  *different* failure: the eMMC image was broken/misaligned **and** the strap was
  in programming mode, so it had nothing to boot and no SDP fallback path. With a
  valid boot area (or blanked boot area, which forces SDP) this is a non-issue.
- BootROM SDP (`014e`) is silent on the console; only `resetting ...` prints.

## Serial console gotchas

- **`bootdelay=0`** on the mfgtool u-boot → autoboot **cannot** be interrupted by
  serial key-flooding (and serial RX into the board is unreliable). Don't burn
  time trying to break into its prompt — use the uuu `FB: ucmd` path instead.
- Read the mfgtool u-boot's error output on `ttyUSB1` while a flash runs — that's
  how the `device 255` root cause was found. `sudo stty -F /dev/ttyUSB1 115200
  raw -echo; sudo timeout N cat /dev/ttyUSB1 > log &`. The log is binary; read it
  with `strings` / `cat -v`.
- **`pkill -f "cat /dev/ttyUSB1"` / `pgrep -f "uuu ..."` run inline over SSH
  matches your own remote shell** (the pattern is in the command line) and kills
  the session (exit 255). Put such helpers in a script file, or use `pkill -x` /
  kill by PID.

## Confirming success

On the actual booted board, verify the expected factory, target/image
identity and successful FIT signature checks against its enrolled
signing policy. Tool exit0 or flash OKAY is not boot/identity proof.
Retain the complete serial/USB/tool evidence privately. Historical
same-factory success and cross-factory signature failures are not
current qualification or permission to move factories.
