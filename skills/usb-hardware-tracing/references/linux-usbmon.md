# Linux USB capture

This is a diagnostic recipe, not standing sudo, module-loading or hardware
authority. Preserve existing device/project/security rules.

## Scope the device before capture

- Resolve the target's `/sys/bus/usb/devices/` entry from its existing device
  interface. Read busnum, devnum, idVendor/idProduct and the required stable
  identity. A vendor/product pair alone does not distinguish identical units.
- Check whether usbmon is already loaded and whether the selected bus capture
  interface is accessible. If unavailable, use existing approved diagnostic
  access; do not change permissions, install a privileged service or weaken
  controls. Record any temporary diagnostic-module setup for later restoration.
- Existing Linux tools: kernel `usbmon` plus `tcpdump`/libpcap or another
  already-supported scoped recorder. Use the project's established SSH route
  and multiplexing for remote capture; do not change global SSH settings.

## Verify the filter and lifetime

Filter syntax depends on the installed libpcap. Check it by compiling the
filter against the chosen interface before launch; do not assume a keyword
supported by another release works here. On a verified Linux usbmon header,
byte11 is the USB device address. For an explicitly selected address42 on
bus1, the illustrative filter is `link[11] = 42` on `usbmon1`. These numbers
are examples, not defaults. Verify the actual link layout first and check
saved packets contain only the selected device. Re-resolve after reconnect.

Use a private, new capture file and adequate snapshot length for the entire
protocol record. A bounded recorder can use an approved `timeout` invocation
with an interrupt deadline AND a kill-after deadline; retain actual exit codes.
Use packet-flushed output where available to preserve evidence on forced stop.
Drop recorder privileges after opening the capture device if supported and
compatible with the existing access policy. Do not expose root credentials.

Validate nonempty target traffic once before running the selected experiment.
Record named action timestamps as well as packet timestamps. Observe finite
jobs through completion rather than model-driven polling. If a recorder cannot
stop normally, enforce its deadline, reap it and report missing final statistics.

## Parse the correct representation

- Classic pcap has a file header and per-packet headers; pcapng has different
  blocks and interface metadata. Do not parse one as the other.
- Linux USB link types189 and220 have different USB header sizes (48 and64
  bytes respectively). Validate the full layout used by the recorder before
  applying offsets. Do not generalise these offsets to USBPcap or other formats.
- Distinguish URB submission/completion and endpoint direction. Avoid counting
  the same transaction twice. Check actual data length, packet truncation,
  transfer status and parser errors. An URB may contain multiple protocol
  records; timestamps/delimiters/record lengths must drive decoding.
- Protocol lengths may omit fields present in another firmware version.
  Validate each optional field against its record length, not the backing
  buffer size. Bytes after a record may be padding, reused memory or the next
  record—not an extra transmitted measurement.

## Concrete field-length failure to guard against

PCAN-USB function5 error events illustrate the risk: ECC is byte0, RX byte1,
TX byte2, but some records declare only TWO bytes. RX is then available; TX
is absent. A host decoder that reads byte2 anyway can display a changing
padding byte as a changing TX counter. PEAK9.3.3 gates RX on length>1 and
TX on length>2. An error-flag overwrite is a separate defect and does not
establish this length error by itself. Derive other devices' layouts afresh.

The useful test fixtures are two-byte versus three-byte events, differing
outside-record bytes, timestamps and interleaved records. Show that a short
record produces unknown TX, not zero or a value taken from padding. Preserve
real RX errors and state changes. Read-only source/trace comparison can prove a
reporting mechanism without changing the driver or waiving product acceptance.

Keep project-specific raw captures and historical claims in their owning test
record, not this skill. No Windows capture procedure is validated here.
