# DRM handoff implementation notes

Read this when implementing or reviewing the early-Linux splash client.

## Minimal renderer

A small `libdrm` client can:

1. poll `/dev/dri/card*` for a connected connector and mode;
2. resolve a compatible CRTC;
3. allocate and map a 32-bpp dumb buffer;
4. composite the source over the exact brand background;
5. rotate logical coordinates into native scanout coordinates when required;
6. call `drmModeSetCrtc` once for the pixel-identical static frame;
7. call `drmDropMaster` before starting motion;
8. update only the mapped animation region; and
9. exit after `drmModeGetCrtc` reports a different framebuffer ID.

Do not remove the dumb framebuffer while it is still scanned out. Closing the
client after the UX modesets releases its resources naturally.

## Rotation mapping

Validate coordinate transforms with asymmetric labelled test material. For a
clockwise mapping from logical landscape `source_width x source_height` to
portrait scanout, a typical destination-to-source lookup is:

```c
source_x = destination_y;
source_y = source_height - 1 - destination_x;
```

The opposite physical mounting needs the inverse mapping. Prove it against the
actual mounted display and keep touch transformation as a separate UX concern.

## Animation details

- Use `CLOCK_MONOTONIC`; wall-clock changes must not disturb the loop.
- A 20 fps subtle highlight is often sufficient for boot branding.
- Restore each changed pixel from the canonical source before applying the
  current frame's effect; otherwise errors accumulate.
- Bound work to the animated mark. At 1200x1920, rewriting a 300x380 region is
  far cheaper than touching all 2.3 million pixels every frame.
- Make the loop return mathematically and pixel-wise to the base image, then
  hold a static rest interval to hide the loop boundary.

## Ownership and ordering pitfalls

- Retaining DRM master throughout the animation can delay or fail compositor
  startup.
- Repeated systemd restart on failure can fight a compositor that already owns
  DRM; prefer one bounded early attempt unless the product requires otherwise.
- `Type=simple` should not block boot while the splash process remains alive.
- Security hardening such as `NoNewPrivileges`, `ProtectSystem`, `ProtectHome`
  and `PrivateTmp` is appropriate when compatible with the target systemd.
- `fbcon=rotate` rotates console text only. Mapping fbcon away from the product
  framebuffer is the relevant protection for a pristine splash.

## Firmware-active power state on i.MX8M

The canonical NXP ownership model and one-shot isolation ladder are in
[the screen-support i.MX handoff reference](../../bsp-screen-support/references/nxp-imx-display-handoff.md).
This section records the implications for the Linux splash client.

Treat the whole live display pipeline as inherited state. Preserving the
framebuffer allocation alone is insufficient: LCDIF, the DSI host, the display
block controller, parent power domains and their clocks must remain enabled
until native DRM commits its replacement frame.

NXP-derived drivers may initialise runtime-PM or generic power-domain state as
"off" even though firmware left the hardware running. The resulting probe or
late power-domain transition can assert display resets after Linux has already
registered `simpledrm`. A later blackout therefore does not imply that the
framebuffer was overwritten.

For diagnosis, use a reversible one-shot `initcall_blacklist=` test and include
all three i.MX8M owners where present:

- native LCDIF;
- SEC MIPI DSI / native DRM component binding; and
- `imx8m-blk-ctrl`, whose probe can occur later after rootfs/udev startup.

If adding the block-controller initcall is what makes an inherited frame remain
stable, fix the firmware-active PM/domain state in the native path. Do not ship
the blacklist: the product compositor still needs native DRM. Likewise,
`clk_ignore_unused` and `pd_ignore_unused` are useful isolation arguments, not a
handoff implementation; they do not prevent driver-initiated runtime suspend.

Keep a Linux splash client away from the firmware DRM card. It should wait for
a connected native connector and must not allocate, clear or modeset
`simpledrm` while native DRM is unavailable. Use a one-shot `systemd.mask=` to
prove whether a late blackout belongs to the client or to kernel power-domain
initialisation.

Also distinguish native DRM registration from its optional fbdev client. A
native driver can adopt every inherited clock and power domain correctly, then
`drm_fbdev_*_setup()` can allocate a zero-filled framebuffer and issue the
first atomic commit before the userspace splash is available. Correlate the
physical blank with `fbN` registration, the first atomic enable and the splash
service's monotonic start time. On an OSTree OTA target, inspect both
`/proc/cmdline` and the live `fbdev_emulation` module parameter: an update can
preserve the installed deployment's old kernel arguments even when the image
recipe changed them. If the product has no fbdev consumer, compile
`CONFIG_DRM_FBDEV_EMULATION=n` in its machine-specific kernel configuration;
do not rely solely on `drm_kms_helper.fbdev_emulation=0` reaching deployed
devices.

## U-Boot LCDIF/DSI precursor

On i.MX8MM LCDIF plus SEC DSIM, a successful `bmp display` only proves that
U-Boot decoded and copied the BMP. A lit panel showing its uniform reset colour
can still mean that no valid pixel stream reached the glass.

Mirror the known-good Linux enable lifecycle rather than comparing only mode
timings and framebuffer addresses:

1. establish the panel rail/reset sequence and command-mode DSIM state;
2. send the complete panel DCS initialization while video output is disabled;
3. configure and start LCDIF scanout, including underflow recovery and the
   Linux-proven sync polarities; and
4. enable DSIM standby/video output only after LCDIF is running.

For diagnosis, record the boot-firmware marker, video bind chain, BMP metadata
and checksum, `bmp display` return value, LCDIF current/next buffer registers,
and a cold-boot observation. If the call succeeds but the panel remains at its
uniform reset colour, inspect lifecycle ordering before changing the artwork.
Prove the automatic boot-script path separately after the manual command works.

Linux DRM normally allocates a new framebuffer and performs a modeset; it does
not automatically inherit the U-Boot scanout buffer. Preventing fbcon damage is
necessary but does not by itself preserve the picture. The early DRM client's
first committed frame must reproduce the U-Boot pixels.

## Evidence

Keep previews, hashes/pixel comparisons, target mode/connector data and a cold
boot recording near the BSP documentation. Preview media does not prove DRM
ownership behaviour; only target observation proves the complete handoff.
