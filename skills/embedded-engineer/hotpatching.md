# Embedded engineer — bench hotpatching

Read this when deciding whether to prove behavior on hardware before burning CI.

## Default policy

Prefer the fastest safe proof path:

- env / compose problem -> bench override
- app/container code problem -> `docker cp` + restart
- kernel / DT / firmware / host `/etc` problem -> BSP change, not hotpatch

Hotpatch proof is not factory proof. OTA-only proof is the sign-off gate.

For LmP platform development, do not jump from every edit to a full image.
Classify the changed layer and use the lowest rung in
[development-speed-ladder.md](development-speed-ladder.md). Escalate only when
the lower rung cannot exercise the changed code or boot phase.

At the end of a useful debugging block, the source version of the fix should be
captured before dispatching slow CI.

## Decision guide

```text
Symptom on bench
├─ Wrong container env / ports / bind paths -> compose override
├─ App bug inside container -> docker cp + restart
├─ Host kernel / DT / ALSA / firmware / /etc -> BSP + image build
└─ Worked on bench override but failed after OTA -> missing bake or state/timing issue
```

## `docker cp` pattern

```bash
scp changed.py fio@BOARD:/tmp/
ssh fio@BOARD 'docker cp /tmp/changed.py CONTAINER:/app/changed.py && docker restart CONTAINER'
```

Use wrapper scripts when the project already provides them.

Standard remote path:

```text
local source -> scp to board -> docker cp / host update -> restart -> verify
```

## Compose override pattern

Typical host path:

```text
/var/sota/compose-apps/<app>/docker-compose.override.yml
```

Recreate only when idle, not in the middle of an active call or live test.

## OTA proof gate

When the intended ship path is containers/compose:

1. Get the CI-built update.
2. Remove bench override artifacts.
3. Apply OTA / update through the real path.
4. Re-check runtime behavior without `docker cp` or local override.
5. Record the target/app SHA as the new baseline.

## Proof-to-commit checklist

- What changed only on the board?
- Which tracked source files must now match that board state?
- What concrete logs/metrics proved the hotpatch helped?
- What still differs between board state and source?
- Is this the end of a meaningful debug block, so we should capture the fix now?

If the board-side change is useful but not reflected in tracked source, the loop
is still open.

## Evidence labels

- `hot-fix session`: bench-only proof
- `CI target NNNN`: built artifact tested
- `OTA-only pass`: ship-path proof

## What hotpatch cannot fix

- kernel drivers, device tree, host-owned `/etc` files
- rootfs package availability on immutable images
- bind-mount source path problems that originate in the image/host setup

## OSTree host binary hotpatch

On LMP boards, `/usr` is often read-only. Do not fight `cp` into `/usr/bin`.

```text
scp binary → board /tmp
stop service
sudo cp /tmp/binary /var/lib/<app>/bin/<binary>
systemd drop-in: ExecStart=/var/lib/<app>/bin/<binary> -f /var/lib/<app>/....conf
daemon-reload && start → verify
```

Separately qualified scheduler/PMU/camera integration:
[display/PMU bench methods](display-pmu-bench.md)

OSTree offers two explicit development modes:

- `ostree admin unlock` gives a writable overlay whose changes disappear on
  reboot; prefer it for throwaway `/usr` experiments.
- `ostree admin unlock --hotfix` survives reboot and creates a rollback
  deployment; use it only when persistence is required and record every file.

Prefer `/var/lib/<feature>` plus a narrow `/etc/systemd/system` drop-in when the
test can avoid changing `/usr`. Always provide a removal command and capture
the successful state in the owning recipe before factory proof.

## Rule of thumb

Use hotpatching to save CI time during iteration, but never confuse it with
factory validation.
