---
name: android-aosp-ci
description: >-
  Builds and debugs AOSP, LineageOS, and Waydroid CI. Use for source locks,
  repo manifests, Soong failures, and self-hosted runners.
disable-model-invocation: true
metadata:
  agent-skills-exchange-dependencies: dependencies.json
---

# Android AOSP CI

**Need-band:** safety — deterministic Android images without corrupting the source cache.

## Source manifests

- Use a complete, reviewed manifest whose project `revision` values are pinned.
- Keep the Android core reproducible under the product owner's control,
  default GPU/media to pinned open source, gate vendor binaries explicitly,
  and inventory the final images. The project's signed-off binary policy
  remains a separate required input, not authority supplied by this skill.
- Give `repo init` a Git-backed manifest repository. A raw standalone XML can
  leave `.repo/manifests` without valid Git metadata and repeatedly emit
  `unparseable HEAD` recovery errors.
- When refreshing manifest state, remove only `.repo/manifests`,
  `.repo/manifests.git`, `.repo/manifest.xml`, and `.repo/local_manifests`;
  retain project objects and checked-out sources.

## Product release identity

- Keep release, architecture and memory-profile lanes explicit. The product
  owner supplies the supported matrix, legacy-support commitments and
  engineering baseline. A selected baseline is not a compliance claim.
- Workflow, job, step, artifact and metadata names must state both release and
  memory profile. Never let an R13 build inherit an R16 label.
- Treat board integration as an explicit product tuple: machine, distro,
  image, manifest pins, Android release, memory profile and build variant.
  Use a stable tuple ID in evidence and CI selection. A hardware-specific
  Foundries build must name the hardware product, not merely `*-host`.
- Keep image-build and physical-board results as separate matrix columns. A
  green image build is not Android boot, UI, acceleration, OTA or CRA proof.

## Detailed build and runner guidance

Read [reference.md](reference.md) for Android shell compatibility, runner
diagnostics, Waydroid patching, host prerequisites, and board-specific vendor
integration.

## Scope split

Keep the vanilla image lane free of framework/core Waydroid patches except
minimal upstream ABI/init compatibility needed for the locked Waydroid vendor
to build and verify. Rebase and runtime-test the broader framework/runtime
stack against the exact lock in a separate integration lane; do not mask patch
conflicts in the vanilla build.

## Non-negotiables

Never ship an unpinned or unregistered vendor binary; build success is not
runtime, redistribution, vulnerability-management, or CRA evidence.
