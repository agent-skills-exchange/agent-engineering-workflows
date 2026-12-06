---
name: bsp-splashscreen
description: Design and verify seamless U-Boot-to-Linux splashscreens and lightweight DRM boot animations for embedded display products.
disable-model-invocation: true
metadata:
  agent-skills-exchange-dependencies: dependencies.json
---

# BSP splashscreen

**Need-band:** freedom — make boot feel like one owned product surface.

Use with `bsp-screen-support` for panel profile, mounting orientation and
console rotation. Use the actual approved private brand/artwork profile for
product assets; this package ships no customer branding.

## Outcome

Preserve one intentional visual from bootloader through early Linux until the
product UX replaces it. Avoid black clears, orientation flips, console damage,
decoder startup and compositor ownership races.

## Product display boot contract

- Treat boot display as a customer-perception surface: an unexplained black
  interval, console text, wrong orientation, stale frame or mode flash is a
  product-quality defect even when the system eventually reaches the UI.
- Record time to first intentional pixel and the longest unintended blank
  interval, alongside the existing boot milestones. Verify cold boot, warm
  reboot, update/recovery boots and boot with the display disconnected.
- A missing or late-plugged display must not delay headless boot. Connector
  discovery is board policy; branded composition and takeover behavior remain
  common across HDMI, MIPI-DSI, LVDS and future product panels.
- Show reliable branded proof-of-life as soon as the bootloader can initialize
  the panel.
- Default to a static U-Boot frame. Bootloader animation is optional only when
  it does not delay first light or materially enlarge trusted-boot, recovery,
  image-size and multi-panel maintenance work.
- Linux must first reproduce the exact static U-Boot frame, then add lightweight
  deterministic animation in the early DRM client.
- Preserve mode, scanout orientation, background and composition through
  U-Boot -> Linux -> compositor/application. Reject black frames, flashes,
  clears, rotation changes and visible mode resets.
- Optimise for fullscreen kiosks owned by Godot, Qt or Flutter. A desktop is a
  supported exception and must meet the same handoff contract.
- Preserve power-on, first U-Boot frame, first Linux frame, compositor-ready and
  application-first-frame timestamps. Defer broad boot-speed optimisation until
  requested, then optimise from measurements rather than perception.

## Source and scanout model

Keep these concepts separate:

```text
canonical artwork (product orientation)
  -> bootloader derivative (native panel scanout orientation/format)
  -> early-Linux renderer (maps canonical artwork to native scanout)
  -> product UX (uses compositor/touch transforms)
```

- Canonical artwork follows the product's logical orientation. A landscape
  product therefore owns a landscape source even when panel scanout is
  portrait.
- Treat bootloader BMPs and other pre-rotated files as generated deployment
  derivatives, not design sources.
- DTS `rotation` is orientation metadata; it does not promise rotated scanout.
- Record the transform direction and prove the derivative against the source
  with a pixel comparison. Do not infer direction from `90` alone.

## Seamless handoff

1. Keep U-Boot text on serial and show the bootloader derivative at the panel's
   exact native mode.
2. Keep Linux printk/getty/fbcon away from the product framebuffer. A quiet
   kernel alone does not prevent framebuffer-console damage.
3. Start a minimal DRM client as soon as the connector is usable. Its first
   frame must reproduce the bootloader pixels before introducing motion.
4. Drop DRM master immediately after the initial modeset. Animate only the
   already-scanned-out mapped dumb buffer so the product compositor can take
   ownership at any time.
5. Poll the CRTC framebuffer ID. Exit when the UX replaces the splash buffer;
   never impose a fixed animation completion delay on UX startup.

For implementation detail and failure modes, read
[references/drm-handoff.md](references/drm-handoff.md).

## Animation policy

- Keep animation out of U-Boot by default; prefer immediate static proof-of-life
  and spend the animation budget once Linux DRM is ready.
- Prefer deterministic code over MP4/GIF playback on target: no decoder,
  media framework, filesystem timing or extra compositor dependency.
- Animate a small bounded region and restore it from the canonical pixels each
  frame. Avoid rewriting a full high-resolution framebuffer for a small mark.
- Use subtle brand-safe motion, a short loop and a static rest. Frame zero and
  the rest phase must exactly equal the static splash.
- Keep typography and background static unless the product brief says otherwise.
- Preview MP4/GIF files are review artefacts only and use logical product
  orientation. Generate them from the same routine as the target effect.

## Verification gates

- Strict host compile and Yocto recipe/config inspection.
- Customer-perception review from power application through application first
  frame, including slow-motion playback where a short black flash is otherwise
  easy to miss.
- Dimensions, pixel format, rotation direction and source/derivative pixel
  equality.
- Preview start/rest equality plus a visibly changed mid-frame.
- Cold boot: no blank flash, mode reset, console overwrite or orientation flip.
- UX takeover at several points in the loop; splash must release promptly.
- CPU/memory traffic observation on target, then touch alignment in final UX.
- Do not claim seamless or fixed until a cold-boot recording or direct bench
  observation proves the complete U-Boot -> Linux -> UX sequence.

## Non-negotiables

- Target seamless U-Boot→Linux splash; verify on hardware.
- Never overwrite tracked splash assets from scripts without intent.
