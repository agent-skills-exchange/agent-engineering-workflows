# Dependencies and limits

Reading this guidance needs no build or network access. Real builds require the
private project profile: signed-off product/release/memory matrix, complete pinned
repo manifest, source/binary/vendor policy, runner access/storage/service identity,
resource limits and recovery authority. These are mandatory, unqualified external
inputs, not configuration inferred from this package.

The pinned Android distribution supplies its full build dependency contract.
Git and Android's repo tool manage sources; Bash runs envsetup/lunch/m. Python
compatibility, pinned Clang and its host ABI libraries, Soong/Ninja and the chosen
Waydroid/Mesa toolchain must match that exact source lock. The reference's Mesa
prerequisites (meson, glslangValidator, bison, flex, mako, pycparser) apply to the
recorded version, not all builds. Preserve upstream and vendor licences separately.

Source hosts, credentials, vendor download rights and runner transport are
project-specific. Their endpoints are not invented here, and declared tools are
not an exhaustive installer recipe for an unspecified product. The required
qualified-project-build-environment host contract covers the actual complete lock
and platform dependency checks before live use. No current source-to-image,
runner-resource, board, OTA, UI or redistribution qualification is claimed.

This package does not download tools, initialize manifests, clean caches, repair
ownership, restart services, run builds or access hardware. Described recovery
steps require the existing project authority and exact target validation.
