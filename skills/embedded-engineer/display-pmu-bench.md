# Display and PMU bench methods

Use for a display scheduler, power-management MCU and application processor on
a qualified bench. This guide contains general lessons extracted from an
existing private bring-up record, not that product's configuration, measured
results, acceptance targets or current operational state. Actual schematic,
firmware/tool pins, GPIOs, console ownership, service names, power limits and
recovery procedures come from the required private project profile.

## Identify the complete path

Confirm the AP board, panel/controller/variant, PMU, transports, image identities
and exact physical cabling. A USB-host alias, TCP serial port or remembered TTY
is not permanent board identity. A shared serial cable may now reach a different
product. Check the actual board/probe/banner before writes. Do not copy GPIO
numbers, pin polarity, serial parameters or display commands between boards.

Use the approved serial concentrator when that host already owns the UART;
opening the raw TTY can contend with it. If silent, check exact ownership and
existing sessions before blaming firmware or killing processes. AP console and
AP-to-PMU UART may be different paths. An instrument host may not have the
workspace mounted: transfer only the exact reviewed artifact/helper to its
approved location and verify identity rather than assuming a shared tree.

## Offline display mode

For an explicitly requested offline demonstration, use the actual scheduler's
supported local-image mode rather than inventing API credentials or assuming
cloud access. Confirm the configured image directory, supported formats,
ordering, interval, service selection and persistence across reboot. Stop only
the exact owned conflicting service under current authority. No contact with
cloud APIs/telemetry may be intentional in this mode, not a network regression.

Validate full-frame content changes visually with the actual qualified camera
or capture workflow, timestamps, scheduler events and image identity. A rotated
content asset is different from a panel-update failure. Distinguish configured
interval from observed update cadence: refresh duration may add to each cycle.
Report partial/blank frames, rejected images and failed PMU operations; do not
turn best-effort continuation into a claim that the rail transition succeeded.

Turn off WiFi/display rails only at the actual successful-update boundary when
the design requires it, not automatically at service startup. Preserve the
necessary control/diagnostic route and intended sleep/wake sequence. A lab
override leaving WiFi or sleep disabled must be explicit, bounded and restored
before claiming the normal power state. A finite offline soak is not fleet,
radio, deep-sleep, customer-demo or production reliability acceptance.

## PMU and CLI health

Confirm PMU communication and exact firmware version before claiming rail,
WiFi-off or sleep behaviour. If a command prints shell help or times out,
inspect the actual CLI-to-wire command and firmware grammar; a wrapper can
send the wrong verb while appearing to request the right operation. Check
state/response and physical measurements, not merely exit status. Keep the
AP-side wrapper and PMU image source versions paired in the private record.

A silent UART is not automatic permission to reflash. Resolve power/reference,
cabling, session ownership, reset/debugger state and exact target first. If
authorised recovery needs programming, use an explicit reviewed image path and
hash, never `find | head -1` as a release selector. A zero probe reference voltage
is a wiring/power blocker, not evidence that a different image will fix SWD.
Stop only exact owned debugger processes. After programming, verify PMU health,
version and the affected function; a successful transfer is not runtime proof.

## Power evidence

Record meter identity, range, sample timing and placement: panel-only current
and full-board current are not comparable quantities. Establish a matched
baseline, change one actual rail/state at a time, then measure suspend/deep
sleep and timed wake separately. Include AP, PMU, regulators, radios and other
always-on loads. A rail GPIO transition alone does not establish system sleep.

Preserve actual logs, measurement scope, min/mean/peak/window and uncertainty
privately. Do not reuse another unit's historic floor or target. Distinguish a
prepared image, measured sleep floor, configured wake source and a successful
end-to-end timed wake. Repeated failure is a reason to retain evidence and
diagnose, not to replay stress or loosen acceptance. The actual project defines
required resource/current thresholds and production conditions.

## Reachability and recovery are separate decisions

For a status request, report current reachability, last actual contact with
UTC/local timestamp and source, expected schedule/duty cycle, confidence and
remaining unknowns. An intentionally sleeping board may not answer ping/SSH;
that alone does not prove a fault. Prefer existing telemetry and an already
awake board. Do not wake/reset over SWD solely to get a status result without
the principal's explicit instruction. Use events or an authorised heartbeat,
not an autonomous monitoring loop.

For read-only-root deployments, follow the existing
[hotpatch/clean deployment method](hotpatching.md): approved mutable-path binary,
scoped service override, undo and exact source parity. Do not treat temporary
bench state as the next released image. For i.MX93 recovery, use the complete
[two-phase programming method](../lmp-board-bringup/imx93-uuu-fastboot.md).
Blanking eMMC boot regions is destructive recovery, not an unattended convenience;
it needs exact board/storage scope, recoverable artifacts, actual power/transport
and separately verified authority. Availability of a Linux shell grants none.

A camera interface reported unauthorised is a security-policy boundary. Do not
enable USB interfaces, bind a driver, relax security or change sudo policy as a
capture prerequisite without the specific required review and approval. Use the
actual qualified capture owner; this source creates no webcam implementation.
Resolve credentials through the existing approved secret owner. Never copy
hardcoded passwords, pipe secrets through commands or put them in a repository.

These methods grant no lab operation, external status post, service change,
firmware installation, security exception or release approval.

Assisted-by: Briar
