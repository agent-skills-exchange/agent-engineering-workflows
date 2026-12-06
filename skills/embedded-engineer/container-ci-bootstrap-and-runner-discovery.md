## Container CI bootstrap and runner discovery

Use for native C, synthetic-test and Zephyr job-container failures before
attributing a failed workflow to product code.

- Declare dependencies inside the job container; host packages do not satisfy
  its toolchain. On Debian/Ubuntu, `build-essential` supplies the usual C build
  prerequisites. Missing `Scrt1.o`/`crti.o` points to libc development files or
  an incorrect sysroot/target, not evidence of a firmware fault.
- Match sanitizer runtimes to the actual Clang major and target architecture.
  For example, Ubuntu 24.04's Clang 18 needs `libclang-rt-18-dev` for ASan;
  recheck the selected compiler rather than retaining that package forever.
- In minimal containers on persistent runners, bootstrap Git and certificates
  before checkout so the action can use its Git checkout/clean semantics rather
  than archive fallback. Keep cleaning scoped to the job checkout; never delete
  shared paths or install dependencies on the runner host to repair a container.
- If Zephyr uses `find_package(Zephyr REQUIRED HINTS $ENV{ZEPHYR_BASE})`, export
  `ZEPHYR_BASE` to the checked-out Zephyr source before configuring. CMake's
  `-DZEPHYR_BASE=...` alone does not populate that environment hint. Preserve
  the pinned Zephyr revision and distinguish discovery from later build errors.
- The repository `actions/runners` endpoint reports repository registrations,
  not inherited organisation-runner availability. Zero registrations does not
  prove there is no eligible organisation runner. Verify group repository access
  (including public-repository permission), workflow restrictions and live
  scheduling labels with an already authorised API or read-only browser view.
  A 403 means visibility is limited, not that runners are absent; do not expand
  credentials or change group policy as a diagnostic shortcut.
- Containers are not a strong boundary for hostile candidate code. Preserve
  trusted-source triggers, least-privilege tokens, runner-group restrictions,
  no added devices/mounts/privilege, and existing serialization controls.
- Record bootstrap/configure/link failures separately from executed test
  failures. Bind results to the exact head; a pushed repair or local pass is not
  green hosted CI. Use authorised bounded observations/events, not polling.
