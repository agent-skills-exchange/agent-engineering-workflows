# Splashscreen dependencies and evidence boundary

This package is the complete existing guidance and agent-display metadata, not
a renderer implementation, target recipe, firmware image or service installer.
The actual private project profile supplies selected panel/controller/BSP,
U-Boot/kernel source pins, exact display mode and ownership chain, approved build
executor/toolchain, artwork rights/brand assets, image conversion tooling,
service hardening, target access, recovery and release acceptance.

The minimal renderer method needs target-compatible libdrm/KMS and its headers,
a matching C toolchain and actual connector/CRTC/dumb-buffer capabilities. Yocto
BitBake is conditional on the selected BSP. Actual compiler, runtime, DRM driver,
systemd and image-format contracts come from that selected build. Manifest
entries are declared dependencies, not verified support or an installer. No
code library or brand asset is vendored; previews are not target execution.

Use the real local screen-support and U-Boot owners for panel, electrical,
scanout and boot-firmware proof. Customer branding remains private; no generic
asset should overwrite tracked source artwork. Keep canonical source orientation
separate from generated bootloader derivatives and prove actual pixel mapping.

CRTC/connector observation in the implementation notes means an actual bounded
program using the selected DRM contract, not model-driven polling or a request
to start monitoring. Define its real startup/exit/error/no-display behaviour;
prefer appropriate events and never let a missing display delay headless boot.
A compositor taking ownership must end the splash without an animation delay.

The suggested one-shot kernel/service isolation tests, fbdev configuration,
power-domain changes and service hardening need their exact approved target
scope, recovery and security review. They are diagnostic/source methods, not
authority to disable a control, retain a blacklist or change a production image.
No live sysfs, kernel argument, service, video, firmware or display test runs here.

A host compile, preview or decoded BMP does not prove a lit pixel stream or a
seamless handoff. Preserve cold/warm/recovery/disconnected-display and complete
U-Boot→Linux→UX observation with real frame/mode/timestamp evidence. Physical
display, touch alignment, runtime power state and customer-perception acceptance
remain required where applicable; no boot-speed project is started by migration.

Assisted-by: Briar
