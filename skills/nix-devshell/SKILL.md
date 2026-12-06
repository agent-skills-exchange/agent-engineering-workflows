---
name: nix-devshell
description: >-
  Builds reproducible flake dev shells and Nix CI. Use for nix develop,
  pinned project tools, Python-on-Nix, or Nix runner failures.
disable-model-invocation: true
metadata:
  agent-skills-exchange-dependencies: dependencies.json
---

# Nix / flake dev shells

**Need-band:** freedom — unstick collab/CI without reinventing Foundries/Yocto.
**TWP:** pattern `nix-devshell-footguns` (signed-off). New footguns go
through skill-authoring + TWP amend (not runtime self-edit). Cluster:
[toyota-way-practices](dependency-notes.md#external-guidance).

Detail + checklists: [reference.md](reference.md).

For dependency or tool selection, use [open-source-standards](dependency-notes.md#external-guidance) to assess useful open-standard/open-source reuse before custom work.

## When

| Use | Else |
|-----|------|
| `flake.nix` / `nix develop` / NixOS guest CI | Yocto layers → [lmp-board-bringup](dependency-notes.md#external-guidance) + yocto bbappend rule |
| pip/venv beside a flake pythonEnv | Foundries SaaS/self-host → [foundries-self-hosted](dependency-notes.md#external-guidance) |
| Self-hosted runner on NixOS fills disk | Prefer [containerized-self-hosted-ci](dependency-notes.md#external-guidance) when image fits |
| Provisioning/migrating the agent OS | [nixos-agent-host](dependency-notes.md#external-guidance) |

## Do (short)

1. **Nix first, not venv** — put deps in the flake `pythonEnv` / `buildInputs` (nixpkgs or
   flake inputs). Document **`nix develop` / `nix develop .#train`** as the SoT command.
   Do **not** default NixOS instructions to `python -m venv` + `pip` when the
   package exists (or can be added) in nixpkgs. Prefer Nix mechanisms
   where the project uses Nix, not an undeclared venv side channel.
2. Prefer **nixpkgs** packages in `pythonEnv` over silent `pip install` in `shellHook`.
3. Split **heavy** deps (`torch`, CUDA wheels) into a **train flake shell** (or
   `requirements-train.txt` only as a non-Nix fallback) — never auto-pip them in CI /
   `nix develop` prove steps.
4. On NixOS GHA: assume runner workdir may be **`/run` tmpfs** — set `PIP_CACHE_DIR` /
   `XDG_CACHE_HOME` / `TMPDIR` to **disk** (`/var/tmp/...`).
5. Measure CI step timings and keep immutable Nix/package/tool caches on durable
   disk for persistent self-hosted runners. Key them by lock/dependency hash,
   tool version, and architecture; prove both cold and warm runs. Never put a
   growing cache back on `/run` merely to make one job faster.
6. If a **temporary** pip/venv fallback is unavoidable (package missing upstream), say so
   explicitly, keep it out of the happy-path docs, and file a flake follow-up.
7. Commit **`flake.lock`** for CI reproducibility when the flake is CI-owned.
8. After a new footgun: propose an amend to [reference.md](reference.md) + TWP detail
   (the principal/Hansei if it repeats).

## Codex / agent use

- Default to **Nix on the current OS first**. A flake can prove the project
  environment without making a workstation migration part of the experiment.
- Start repo work through `nix develop` (or `nix develop --command ...`) so the
  agent uses declared tools. Verify with `nix flake check` plus the repo's real
  tests; shell entry alone proves little.
- Keep Codex itself and host controls at the host layer; keep compilers, SDKs,
  formatters, test tools, and runtime libraries in the project flake.
- Nix build isolation is **not** the Codex runtime sandbox. Preserve Codex
  sandbox and approval controls independently.
- Never place API keys, login state, private material, or generated secret files
  in a derivation or the Nix store. Inject secrets only at runtime.

## Non-negotiables

- Do **not** overwrite tracked sources from automation (`>` / `cat >` on DTS/`prj.conf`) — global P0.
- Do **not** edit upstream Yocto layers — bbappend in the actual project-owned layers only.
- Do **not** treat “CI green on ubuntu-latest” as proof of NixOS self-hosted.
- Do **not** tell collaborators to use **venv/pip as the primary path** on NixOS when a
  flake shell can carry the dependency (actual Nix project contract).
- Do **not** claim project reproducibility from an unlocked flake or an
  unverified shellHook.
- Skill = *how*; MemPalace = *what happened* this session.

## Related

Use qualified working-practices and host/runner owners for
collaboration, CI trust boundaries and host changes; see
[dependency notes](dependency-notes.md).
