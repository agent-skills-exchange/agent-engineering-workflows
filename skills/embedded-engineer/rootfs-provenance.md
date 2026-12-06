# Yocto rootfs provenance

Use this workflow to explain a file or package in a specific image. Keep
package runtime provenance separate from recipe build dependencies.

## Evidence order

1. Start with the built image, not every package in `PKGDATA_DIR`:
   - `${IMAGE_MANIFEST}` lists packages actually installed in the image.
   - With `buildhistory`, use the image's `files-in-image.txt`,
     `installed-package-names.txt`, `installed-package-sizes.txt`, and runtime
     dependency `.dot` files.
   - On a target retaining package-manager metadata, query ownership with
     `rpm -qf`, `opkg search`, or `dpkg-query -S`.
2. Map file to package:
   - `oe-pkgdata-util find-path <path>`
   - `oe-pkgdata-util list-pkg-files <package>`
   - Confirm the returned package is present in the image manifest; pkgdata
     includes built packages that need not be installed.
3. Map package to recipe and active metadata:
   - `oe-pkgdata-util lookup-recipe <package>`
   - `bitbake-layers show-recipes <recipe>`
   - `bitbake-layers show-appends`
4. Explain inclusion using the final package runtime graph: direct
   `IMAGE_INSTALL`, packagegroups, `RDEPENDS`, `RRECOMMENDS`, image features,
   and machine/distro runtime additions. Remember that recommendations install
   by default unless policy excludes them.
5. If the file has no package owner, inspect `update-alternatives`, package
   postinsts, `ROOTFS_POSTPROCESS_COMMAND`, Wic/partition sources, overlays,
   and runtime-generated state.

## Dependency rule

- `DEPENDS` and `task-depends.dot` describe recipe build ordering and sysroot
  availability. They do **not** prove why a package entered the rootfs.
- Shared-library requirements found during packaging are converted by
  `shlibdeps` into package-level runtime dependencies. Inspect final pkgdata or
  buildhistory; use `readelf -d` / `objdump -p` only to confirm the ELF edge.
- Use `oe-depends-dot` only as a secondary build-graph clue, never as evidence
  of final image inclusion.

## Practical defaults

- For a one-off investigation, `BUILDHISTORY_COMMIT = "0"` is sufficient;
  automatic buildhistory commits are optional.
- Compare manifests and `installed-package-sizes.txt` across revisions when
  controlling rootfs growth.
- Prefer removing the package or feature that owns unwanted files. Avoid
  deleting packaged files in a rootfs post-process step because that hides the
  dependency and can leave inconsistent package metadata.

## Release supply-chain evidence

- Apply pattern `cra-controlled-build-binary-evidence` to customer images.
- Generate SPDX/CycloneDX from the completed image/package manifest. A recipe,
  layer SBOM, or source manifest cannot prove what the delivered rootfs contains.
- Diff the final component/file inventory against the approved binary risk
  register. Fail the release gate on an unknown closed/prebuilt component or a
  changed binary hash until purpose, licence, update route, risk and mitigation
  are reviewed by the actual private project compliance owner.
- Archive the image hash, manifest, SBOM, binary register revision, build inputs
  and signing provenance together so the customer release can be reproduced.

## Feature-based image composition

- Keep the base image limited to policy shared by every variant. Put optional
  stacks in `lmp-feature-*.inc` files selected by `DISTRO_FEATURES`,
  `MACHINE_FEATURES`, or `IMAGE_FEATURES`.
- Product runtime belongs to its capability feature: compositor policy and GPU
  access under a display feature; an engine and its shipped smoke app under the
  engine feature.
- Bring-up tools such as `mesa-demos`, `glmark2`, `v4l-utils`, and `media-ctl`
  belong under the development feature selected by `debug-tweaks`/`DEV_MODE`,
  not in the production machine base install.
- Machine overrides inside a feature are appropriate for hardware-specific
  packages or rootfs policy. Confirm the machine actually enables that feature
  before moving code into it.
- Validate both compositions: `bitbake -e <image>` with development enabled and
  disabled, then compare the resulting package list or image manifest.
