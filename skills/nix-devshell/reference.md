# nix-devshell — reference

Dispatcher: [SKILL.md](SKILL.md).

## Known failure modes (verify against the selected environment)

| Symptom | Cause | Fix |
|---------|-------|-----|
| `Errno 28` during `pip install torch` or action `tar -xzf` | GitHub runner workdir under **`/run` tmpfs (~2G)**; pip/nix caches fill it | Job `env`: `PIP_CACHE_DIR`, `XDG_CACHE_HOME`, `TMPDIR` → `/var/tmp/...`; cleanup needs explicit reviewed scope for exact unused cache data |
| `nix develop` fails in CI after adding train deps | `shellHook` required `torch`/`torchaudio` and pip'd full `requirements.txt` | Keep export CI on lean `requirements.txt`; train stack in `requirements-train.txt` |
| `textgrid/numpy still missing after venv pip install` | Quiet pip into `.venv` on NixOS/tmpfs workdirs is fragile | Prefer packaging export deps into flake `pythonEnv` (build TextGrid from PyPI if missing in nixpkgs); verify imports; keep torch optional |
| `ModuleNotFoundError: numpy` | Train scripts landed before deps listed | Document train install path; don't claim `nix develop` alone installs torch |
| nixpkgs `torch` compiles Triton / pegs laptop | Wrong channel / cache miss → source build | Select the actual reviewed pin with the needed binary-cache coverage; verify cache provenance and avoid unexpected local source builds. Keep the default/CI shell lean; no historical channel/version is current proof |
| Multi-user install succeeds but a running agent cannot find `nix` | Long-lived process retained its pre-install `PATH` | Verify `/nix/var/nix/profiles/default/bin/nix` and `nix-daemon`; source `.../etc/profile.d/nix-daemon.sh` only for the current proof, then use a fresh login/restart for normal work |

## shellHook checklist

```bash
# Prefer: packages in pythonEnv (nixpkgs)
# Then: lean requirements.txt (textgrid, …) into .venv
# Never: torch/CUDA in the default prove path

_project_py_ok() { "$1" -c 'import textgrid, numpy'; }
# After pip: use .venv/bin/python explicitly (not bare python3 ambiguity)
```

Optional: `python3 -m venv --system-site-packages .venv` when flake already
provides numpy and only pure-Python wheels (e.g. textgrid) are missing.

## Self-hosted NixOS runner hygiene

1. `df -h /run` before blaming the workflow.
2. `du -xh /run/github-runner/<name>/.cache | sort -h | tail` — pip/nix caches first.
3. Durable caches on **disk**, not tmpfs.
4. Longer-term: move runner `WORK_FOLDER` off `/run` or use
   `containerized-self-hosted-ci`.

## Ubuntu in an unprivileged Proxmox LXC

Use this when an existing service container needs Nix project environments;
do not turn the service guest into NixOS solely for dev-shell support.

1. Confirm the exact CT, free space, service baseline, and that Proxmox
   existing isolation settings are compatible with the selected
   supported install. Do not enable nesting or relax a control
   merely to make Nix start; any posture change needs its
   specific review and approval. Do not weaken AppArmor or
   make the CT privileged merely to install Nix.
2. Take a named pre-change snapshot, then install a pinned official Nix release
   in multi-user mode with no channels. Keep secrets and service state outside
   `/nix`.
3. Enable `nix-command flakes` in `/etc/nix/nix.conf`; automation should use
   `/nix/var/nix/profiles/default/bin/nix` until a fresh login proves `PATH`.
4. Verify the daemon/socket, a package from a pinned nixpkgs revision, and a
   genuine local derivation build. A cache-only download does not prove builds
   work inside the LXC.
5. Recheck the pre-existing service and failed-unit count. Record the rollback
   snapshot and bound future store growth on small root filesystems.

## Agent-ready project pilot

Use this before proposing a host migration:

1. Add or tighten `flake.nix`; commit `flake.lock`.
2. Put routine build/test tools in the default dev shell. Put CUDA, torch, and
   vendor-heavy stacks in named shells.
3. Prove a clean shell with `nix develop --command true`.
4. Run the repository's real formatter, build, tests, and `nix flake check`.
5. Prove one cold run and one warm run; record unexpected source builds.
6. Run Codex from the host, but make its project commands enter the flake.
7. Confirm no credential, token, `.env`, SSH material, or signing key entered
   the Nix store.

Passing this checklist demonstrates a reproducible project environment. It
does not prove NixOS desktop compatibility or agent-host recovery; use
[`nixos-agent-host`](dependency-notes.md#external-guidance) for those gates.

## Update cadence (TWP)

- **When:** pain repeats, or the principal asks (Hansei — not calendar).
- **What:** agent proposes a normal skill/TWP edit (skill-authoring); bump
  Last reviewed on `nix-devshell-footguns` after signoff.
- **Do not:** dump session narrative into the skill (MemPalace owns that);
  do not treat the skill as self-writing at runtime.

## Anti-patterns

- `pip install -r requirements.txt` in CI when that file grew an optional training stack
- Treating ubuntu-latest success as NixOS runner success
- `shellHook` that exits hard on optional train imports during `nix develop --command true`
- Editing upstream nixpkgs/Yocto instead of overlay/bbappend/flake inputs
