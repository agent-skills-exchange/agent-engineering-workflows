# SystemView/J-Link dependencies and private bench boundary

The original reusable capture/analysis methods are preserved as guidance. Actual
probe serials, addresses, lab hosts, licence entitlements, tool paths, firmware
commands and dated product measurements stay in the required private lab profile.
No SEGGER binary, target firmware, probe model implementation or installer is
bundled. Vendor URLs are provenance pointers, not verified version pins.

Select compatible licensed SystemView and J-Link software for the actual host,
probe and target. Use matching ELF binutils (`nm`) and the exact traced image
for RTT lookup. Confirm supported target, interface, speed, RTT channel/control
block, event filters and trace-buffer budget. Project flags such as `-S`/`-L`,
shell commands/counters such as `mems spiprof`, and a diagnostic mute knob are
external project features, not supplied by this package. The private profile
must define their actual existence, semantics, source pin and restore path.

The manifest declares Linux-lab workflow dependencies, not runtime support or
coverage of every SEGGER host. A licence dialog is not authority to bypass a
licence. Do not claim a commercial-use entitlement from a lab recipe.

## Capture and proof limits

Verify actual hardware authority and exact session ownership before touching
SWD, tracing, reset or flash. One client at a time; stop only exact owned jobs,
never unknown sessions by broad process-name matching. Remote debug access needs
the actual approved protected route and authentication. No raw listening port,
device-presence check, captured probe serial or source publication grants access.
This migration starts no server and changes no host firewall, socket or service.

Trace instrumentation changes timing and memory. Keep trace, Thread Analyzer,
quiet-soak and shipping configurations separate; do not stack backends and call
the result product proof. Match sample rates/windows for CPU-duty comparisons;
use actual counters for throughput/wall time and physical instruments for wire
timing. Scheduling traces alone do not prove heap/stack capacity, real bus edges,
production hardware behaviour or reliability of another device family.

Overflow invalidates trace completeness. Trim/filter events or adjust a reviewed
buffer budget; a slower diagnostic capture must be labelled and cannot replace
required-rate acceptance. A temporary diagnostic mute must have explicit scope,
preserved original configuration and undo; it cannot conceal a required fault or
turn missing events into a pass. Exact first-fault evidence and the independent
stack/update/review/release gates remain mandatory where applicable.

## External guidance

Resolve qualified lab access, protected transport and live authority through
their existing optional/private owners. The local embedded-engineer references
retain resource/stack proof. Absent tools or an unqualified private profile block
the affected live operation; guidance availability is not operational acceptance.

Assisted-by: Briar
