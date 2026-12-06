# Foundries one-shot boot testing

Use this for a reversible test that must boot one intended signed FIT and then
return automatically to the persistent product boot flow.

## Resolve the real load path

Inspect the boot script and both `bootcmd_custom_run` and `bootcmd_run`; a
Foundries script may copy or execute either value. Resolve the exact device,
partition, filesystem and path read-only. A development FIT under the OSTree
root is commonly on ext4 even when splash assets live on a FAT boot partition.

Verify the FIT checksum and signature before staging it. Make the explicit FIT
load fail closed with a diagnostic and reset. Never fall through to the normal
production FIT: a successful fallback boot would falsely appear to test the
hotpatch.

## Self-clearing command

Where the board script uses both override variables:

1. write the same bounded command to `bootcmd_custom_run` and `bootcmd_run`;
2. at the start of that command, clear both variables;
3. persist the clearing before loading or booting the test FIT;
4. explicitly load and boot only the verified test FIT; and
5. fail closed if the load or verification fails.

Quote the value so `${...}` expands in U-Boot, not in the host shell. Read both
variables back after staging. After Linux starts, verify they are empty; the
next reset must use the ordinary boot path even if the test kernel fails later.

## Isolation arguments

One-shot boot arguments can isolate a display owner without waiting for a full
image build:

- `initcall_blacklist=` identifies a destructive kernel-driver probe;
- `systemd.mask=` eliminates one userspace owner for one boot; and
- `clk_ignore_unused` / `pd_ignore_unused` distinguish global late cleanup from
  driver-initiated runtime-PM transitions.

Change one causal group at a time and record the physical transition plus boot
log. These arguments are diagnostic only. Replace them with the actual driver,
DT or service fix before release.
