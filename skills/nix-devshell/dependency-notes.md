# Nix development-shell source and private host contract

This package preserves the existing flake/shell/runner failure methods. It does
not contain a project flake/lockfile, NixOS machine configuration, daemon, cache
or installer. Select the actual approved Nix/nixpkgs revisions, host platform,
project lock, shell outputs, dependencies, trust policy and tests from the
required private project profile. Conditional Python/ML/CUDA or vendor stacks
belong to that project lock, not a universal dependency set.

The software manifest declares dependencies, not qualified versions, binary-cache
coverage, platform support for every dependency or permission to access a cache.
Keep required packages in the selected flake where supported; no silent pip in
shellHook or heavy automatic downloads. An explicitly reviewed non-Nix fallback
must be labelled, bounded and separate from the primary documented path.

`nix develop`, `nix flake check` and derivation builds can execute code and fetch
dependencies. They are not passive inspection commands or automatically safe
because a flake is locked. Use exact reviewed inputs, approved executors, actual
network/cache trust boundaries and live project scope. Build isolation does not
replace the host agent sandbox, approval controls or source review. No Nix
command, install, dependency fetch or workload is executed by these source tests.

Never put credentials, private source accidentally captured by a derivation,
login state, SSH material or signing keys in the Nix store. Keep private caches
and trust levels separate; an untrusted PR must not seed a trusted release cache.
Review exact cache ownership/liveness and explicit cleanup scope before deleting
data. Small tmpfs workdirs and unexpectedly building a large dependency need
diagnosis, not automatic privilege, disk, host or retention changes.

The LXC method is conditional guidance for a separately authorised host task.
This migration does not commission the future headless harness. Do not enable
nesting, make a guest privileged, relax AppArmor/seccomp or remove an inner
hardening control merely to make Nix start. Any posture change needs the existing
specific before/after review, approval, compensating controls and validation.
Existing services and their secrets remain out of scope until properly covered.

Cold/warm proof and measurements apply only to the actual requested environment
change, not autonomous benchmarks or recurring accounting. Shell entry alone
does not prove reproducibility: use the actual pinned repository tests, flake
checks, import/runtime paths and supported host evidence. An Ubuntu-hosted CI
pass cannot establish a NixOS runner or workstation migration/recovery result.

## External guidance

Use qualified working-practices, open-source/standards, LmP/Yocto, container CI,
Foundries, NixOS host, security and collaboration owners where the actual task
needs them. Their complete implementations and private settings remain with
those owners, not duplicated here. Host settings, remembered collaborator
preferences and MemPalace contents grant no installation or execution authority.

Assisted-by: Briar
