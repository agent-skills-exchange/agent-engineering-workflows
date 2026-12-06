# P0 flash endurance

Flash memory has finite program/erase endurance. Firmware must not continuously
write flash or turn routine operation into persistent traffic. This applies to
internal/external flash, EEPROM emulation, NVS/settings, filesystems, bootloaders
and controller/sensor firmware. A high-level storage API does not remove wear.

## Default: no operational counter writes

Keep samples, telemetry, packet counts, operational/session epochs and transient
state in RAM. Do not save them on every sample, CAN message, rate change,
startup, reset, retry or watchdog reboot. Boot-time writes can be frequent during
testing, unstable power or a reset fault; they are not exempt because they are
outside the main loop. Do not add journal rollover merely to preserve persistence
that the actual product does not require.

## Persistence needs a concrete requirement

Configuration explicitly committed by an operator, firmware installation and
required durable security state can legitimately need flash writes. Before
adding them, state what must survive reset and why. Use the exact memory's
datasheet-guaranteed endurance, erase/program geometry and relevant operating
conditions. Calculate the worst-case service life using the hottest sector's
erase count, write amplification, startup/reset/retry rates and journal capacity.
Record assumptions; nominal traffic or average wear alone is not proof.

Only write genuinely changed durable state. Coalesce/rate-limit/checkpoint when
the requirement permits; use an existing appropriate storage mechanism rather
than inventing one. Wear levelling is a mitigation, not permission for unlimited
writes. Never let a finite append-only record area become an unnoticed lifetime
boot limit. Required persistent storage must have defined full/error behaviour
and power-cut-safe handling without losing the latest acknowledged state.

## Prove the write behaviour

Instrument or intercept the actual flash program/erase boundary for the exact
candidate. Exercise normal startup, streaming, rate changes, reconnects and
reset/retry paths. Require zero writes for RAM-only operational/session state;
separately identify any required configuration, update or security writes and
their frequency. Test capacity/full-storage and interrupted writes where
persistence is required. A successful boot or an API returning unchanged data
does not prove that no flash was programmed or erased.

## Preserve security and compatibility

Removing durable replay/anti-rollback state can change the security guarantee.
Make that change explicit and obtain the principal's required specific, verified action-bound approval before
implementation/deployment; flash endurance is not a bypass. Preserve keys,
calibration, protected regions and supported older-firmware update paths. Do not
clear counters, erase a full journal or disable authentication as an improvised
recovery. Apply [firmware-update compatibility](firmware-update-validation.md#p0-preserve-upgrades-from-supported-older-firmware).
