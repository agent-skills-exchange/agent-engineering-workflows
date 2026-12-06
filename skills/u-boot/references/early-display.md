# U-Boot early display and splash diagnosis

Treat U-Boot video/native scanout, Linux DRM/fbcon handoff, and the
compositor/application coordinate system as independent stages. Do not transfer
rotation or mirroring assumptions between them. Use an asymmetric labelled test
image and verify rotation, X/Y mirroring, colour order, and scaling on hardware.

Prefer one reliable static U-Boot frame handed unchanged to an early Linux DRM
client. Put animation in Linux unless measurements justify U-Boot complexity,
delay, image size, and maintenance cost.

For a boot-partition hotpatch:

- resolve the exact device/filesystem read-only first;
- preserve the old file and verify source and destination checksums;
- write a temporary file, sync, rename, sync, and cleanly unmount;
- record the change and recovery route.

If `bmp display` succeeds without output, inspect bind state, backlight timing,
framebuffer selection, and later clears. If loading fails, inspect the actual
partition and path before changing display code.

On NXP i.MX, framebuffer preservation is not scanout preservation. Audit both
device-model OS-prepare removal and NXP bootm video-link shutdown; keep LCDIF,
display block, DSI, parent domains, and clocks live until Linux DRM replaces
them. See [the full i.MX handoff method](../../bsp-screen-support/references/nxp-imx-display-handoff.md).
