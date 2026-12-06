# Weston/input dependencies and limits

## Required actual integration

The unchanged Python helper requires Linux evdev/uinput/ioctl, udevadm and
already-approved access to input devices and temporary udev rules. Weston,
libinput, the actual kiosk/browser, device axes/calibration, development image
designation and source-configured launch path belong to the private project.
evtest is conditional for physical traces. Native struct/ioctl layouts and
privileges need qualification on the actual architecture/kernel.

The original SSH/capture shell wrapper is preserved privately, not bundled:
it resolves a private sudo credential, assumes a user/service/compositor layout,
uses fixed temporary capture paths and selects first sockets/config/output
transforms. Its screenshot path can replace prior temporary files; rotation
depends on local tools. No generic safe remote wrapper is fabricated here.
Actual SSH, privilege, capture, ownership, deadlines, temporary storage and
multi-output handling must be supplied by the qualified private integration.
Network/credentials arrays are empty for source-only guidance, not an execution
allowlist or proof that a live remote workflow needs neither.

## Preserved implementation limitations

- Automatic discovery picks the first touchscreen; use exact --source-device
  after actual target/ownership checks. Device names/hostnames are not authority.
- probe-clone changes host state: temporary /run/udev rule creation, rule reload
  and virtual device creation. No read-only claim and no implied posture grant.
- Only min/max, selected axes and allowlisted policy values are copied. Source
  fuzz/flat/resolution, pressure, full slots/capabilities and absent policy keys
  are not comprehensively cloned/compared. Unexpected extra clone properties can
  pass because verification checks expected keys, not exact equality.
- Rule-value quoting covers backslashes/quotes, not a complete untrusted-rule
  grammar. Source properties and local rule directory must be trusted/qualified.
- Rule creation/reload failure can precede cleanup; partial create_device errors
  can leak descriptors. Cleanup/reload errors can mask an earlier failure;
  forced termination can leave rules/devices. No transactional cleanup proof.
- Normalized tap validates after clone creation; an invalid point can still
  perform host mutations. Source axes are not an independent known-good map.
- Swipe duration is bounded, but udev/process operations have no comprehensive
  subprocess timeouts. The helper is not a supervised remote job or kill gate.
- Keyboard/touch operations can activate consequential UI. No built-in consent,
  purchase/authentication policy or exact-control verification is implemented.

Mocked offline tests exercise pure coordinate/event/policy branches with all
device access replaced; they do not prove physical touch, udev cleanup, Weston
mapping, real screenshots or current runtime support. No host controls changed.
