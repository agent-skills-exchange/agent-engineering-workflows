# Engineering workflows

Optional task-scoped Briar engineering guidance. Each skill can be read separately;
loading one does not install tools, authorise hardware/network operations or add
it to the always-loaded core.

- [Cannelloni](skills/cannelloni/SKILL.md): CAN-over-IP transport limitations,
  authenticated connection boundaries and correlated real-device acceptance.
- [Android AOSP CI](skills/android-aosp-ci/SKILL.md): pinned manifests, build/runner
  diagnosis, vendor gates and separate image-build versus board-runtime proof.
- [Embedded boot profiling](skills/embedded-boot-profiling/SKILL.md): comparable
  readiness milestones, report template and risk-ranked optimisation evidence.
- [i.MX low-power core](skills/imx-low-power-core/SKILL.md): explicit project BSP
  remoteproc/RPMsg and peripheral-ownership contracts, not an installed BSP.
- [MCU low power](skills/mcu-low-power/SKILL.md): board rails, IRQ/wake auditing
  and honest separation of bench behaviour from field-current proof.
- [U-Boot](skills/u-boot/SKILL.md): real boot-chain identity, guarded environment
  changes, signed one-shot tests and boot-firmware rollout evidence.
- [BSP screen support](skills/bsp-screen-support/SKILL.md): reusable panel profiles,
  display/touch validation and firmware-to-Linux display handoff.
- [LmP board bringup](skills/lmp-board-bringup/SKILL.md): separate i.MX family
  workflows, matched programming artifacts and the flash-to-OTA boundary.
- [Embedded engineer](skills/embedded-engineer/SKILL.md): all21 original guidance
  documents prepared, plus merged [display/PMU bench methods](skills/embedded-engineer/display-pmu-bench.md);
  coupled-skill reference closure remains unfinished.
- [Bus Pirate lab](skills/bus-pirate-lab/SKILL.md): original serial helper and
  bench methods, with private bindings separated and known unattended-use
  limitations explicitly unqualified.
- [Zephyr SystemView/J-Link](skills/zephyr-systemview-jlink/SKILL.md): matched-rate
  trace analysis, capture ownership and separate stack/wire/runtime evidence.
- [Zephyr i.MX RT/Nordic projects](skills/zephyr-imx-rt-project/SKILL.md): isolated
  west state, exact pins and distinct simulation/radio/board proof classes.
- [Renode](skills/renode/SKILL.md): actual reusable platform/peripheral source,
  advisory VTOR helper and generic Robot templates; exact-image private hooks
  and historical results are not public acceptance evidence.
- [Board intake](skills/board-intake/SKILL.md): source-derived geometry, locked
  PCB pose, handedness and component-level evaluation before enclosure changes.
- [BSP splashscreen](skills/bsp-splashscreen/SKILL.md): scanout/artwork mapping,
  firmware-active display ownership and verified complete UX handoff.
- [Nix development shells](skills/nix-devshell/SKILL.md): pinned project tooling,
  separate heavy dependencies and bounded host/runner integration.

- [Audio testing](skills/audio-testing/SKILL.md): preserved WAV assembler with
  synthetic timing tests; no private voice wrapper or new generation backend.
- [Video streaming](skills/video-streaming/SKILL.md): signed playback and verified
  webhook guidance, with separately approved access-control changes.
- [Network/audio bench](skills/embedded-engineer/network-audio-bench.md): reusable
  board methods merged into embedded-engineer; private product profile excluded.

- [Cursor SDK](skills/cursor-sdk/SKILL.md): inherited lifecycle/runtime/MCP
  guidance; exact SDK/API and provider operation remain unqualified.
- [Godot](skills/godot/SKILL.md): native extension/export and UI/input parity
  guidance with explicit engine-version and project dependencies.
- [Mobile release](skills/mobile-app-release/SKILL.md): build/signing/store
  boundary; no bundled private CI helpers or automatic distribution authority.

- [Android/Flutter lab](skills/android-flutter-lab/SKILL.md): visible emulator
  helper and scoped lab/web methods; personal authentication stays private.
- [USB tracing](skills/usb-hardware-tracing/SKILL.md): scoped Linux usbmon and
  protocol-length evidence guidance, not a bundled capture/decoder runtime.

- [Weston browser lab](skills/weston-browser-lab/SKILL.md): real Linux input
  helper with mocked tests; private remote/capture integration remains external.

[Dependency index](dependencies.json) declares the per-skill manifests. See each
skill's dependency notes before attempting the workflow. Host/project profiles,
credentials, access routes and actual tool revisions are deliberately not shipped.
Their absence blocks live use; these packages are not qualified installations.

Initial source preparation is complete, but the static scanner gate did not pass.
Read [qualification and known limits](QUALIFICATION.md) before considering use.
Required source-publication, protected delivery and runtime/adoption gates remain;
do not publish or adopt merely because local source references resolve.
This does not claim the entire engineering family is delivered or installed.
No third-party tool implementation, build output or private lab record is bundled;
the existing first-party Bus Pirate serial helper is included as source only.

Local checks use Python3.11+ and real NumPy for synthetic WAV tests. The pinned
wheel contract covers Linux x86_64 CPython3.11–3.14 only; CI installs into a
job-local virtual environment. Hashes are artifact identity, not advisory proof.

```sh
python3 -m venv .venv-tests
.venv-tests/bin/python -m pip install --only-binary=:all: --require-hashes -r requirements-test.txt
.venv-tests/bin/python -B -I -m unittest discover -s tests -v
python3 -B -I scripts/validate-marketplace.py /path/to/pinned/briar-harness
```

The second command requires the exact separately maintained validator source
identified in the adapter and CI workflow; it does not fetch or install it.

Assisted-by: Briar
