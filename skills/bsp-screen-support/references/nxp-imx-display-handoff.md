# NXP i.MX firmware-to-Linux display handoff

Use this reference for an NXP i.MX display that works in U-Boot but blanks,
flashes, or resets while Linux starts. It is particularly relevant to i.MX8M
LCDIF + MIPI DSI systems using an `imx8m-blk-ctrl` power-domain provider.

## Preserve pixels and the live pipeline

A seamless handoff has two independent requirements:

1. preserve and describe the framebuffer memory; and
2. preserve the hardware that is scanning it out.

The second requirement includes LCDIF, the DSI bridge/host, panel state,
display block controller, parent power domains, resets and every clock in the
active path. An unchanged framebuffer can produce a perfectly black panel when
one of those owners gates a clock, asserts reset, powers down a domain or
reprograms the live clock tree.

Map the ownership chain explicitly:

```text
reserved framebuffer -> LCDIF -> display block controller -> SEC DSIM -> panel
                              \-> parent power domains, resets and clocks
```

Do not infer framebuffer corruption from a clean black frame. Read back the
buffer or compare its hash, then inspect pipeline state separately.

## U-Boot side

- Match the native Linux mode, pixel format, DSI lanes, panel initialization
  and enable ordering. A successful `bmp display` proves decoding/copying, not
  necessarily a working pixel stream.
- Reserve the live framebuffer and publish a valid `simple-framebuffer` node
  with address, size, stride, dimensions and format before booting Linux.
- Audit every OS-prepare teardown path. On NXP-derived trees this includes
  device-model removal such as `DM_FLAG_OS_PREPARE` and may also include an
  unconditional `video_link_shut_down()` in `arch/arm/lib/bootm.c` that
  bypasses the standard `CONFIG_VIDEO_REMOVE` policy. Gate teardown with the
  intended preserve/remove configuration rather than patching relocated RAM.
- Keep the U-Boot and Linux parent clock plans compatible. A Linux root-clock
  assignment can retune a live video PLL before DRM probes, blanking the panel
  even though the simple framebuffer and LCDIF registers remain intact.
- Advance and verify the deployed boot-firmware marker whenever U-Boot proper,
  its control DT or boot script changes. A new root filesystem does not prove
  that new boot firmware is running.

## Linux side

Registering `simpledrm` is necessary but not sufficient. Native drivers must
adopt firmware-active hardware instead of initially modelling it as suspended
or powered off.

Audit these transitions together:

- LCDIF probe/runtime-resume paths that reset control registers because a
  private runtime state starts as suspended;
- SEC DSIM probe and register reads performed while its power domain is not
  actually accessible;
- display block-controller setup, especially `pm_genpd_init(..., true)`, which
  declares a domain initially off even when firmware left it active;
- attach/detach and runtime-PM reference changes on upstream domains that can
  assert resets or remove clocks after probe; and
- root assigned clocks and unused clock/domain cleanup before native DRM owns
  the complete pipeline.

The production fix must hold or adopt the inherited resources until the first
native atomic commit has installed a replacement framebuffer. Only then may
the firmware framebuffer and inherited ownership be released. Do not solve
this by permanently blacklisting native DRM: the Linux splash and product UI
need it.

## One-shot isolation ladder

Use a signed development FIT and self-clearing U-Boot overrides so each test
boots once and returns to the normal path. Load the exact FIT from its proven
filesystem; do not assume that the artwork partition also contains the kernel.

1. Stop U-Boot OS-prepare/video-link teardown and prove the frame survives the
   jump into the kernel.
2. Align the Linux and U-Boot video PLL/pixel clocks.
3. Prove the reserved-memory and `simple-framebuffer` nodes in the DT passed by
   U-Boot.
4. Temporarily add `clk_ignore_unused pd_ignore_unused` to isolate automatic
   unused-resource cleanup.
5. Temporarily blacklist the complete native ownership chain: i.MX DRM/LCDIF,
   SEC DSIM and `imx8m-blk-ctrl` where present.
6. Mask the Linux splash service for one boot to distinguish kernel/domain
   events from userspace modesets.
7. Re-enable owners one at a time and record the exact event that blanks the
   panel, including late events after the real root filesystem is mounted.

If adding the block-controller blacklist is the difference between a stable
frame and a delayed blackout, the defect is inherited power-domain state, not
the BMP or splash client. The blacklists and ignore arguments are diagnostic
evidence only; remove them from the product kernel command line.

## Evidence and acceptance

Record:

- cold and warm boot observations with serial timestamps;
- U-Boot version/firmware marker, video bind chain and shutdown configuration;
- BMP size, format and checksum plus LCDIF current/next buffer registers;
- the final DT's simple-framebuffer, reserved-memory, clock and power-domain
  data;
- Linux initcall/probe order, PM/domain messages and live clock rates;
- native DRM connector/mode and the framebuffer ID before and after takeover;
- proof that the framebuffer bytes remain unchanged when a blackout occurs.

Accept only a cold boot in which the U-Boot frame remains visible until the
pixel-identical Linux frame or product UI replaces it, with no console text,
black interval, reset-colour flash, clock change or orientation change.
