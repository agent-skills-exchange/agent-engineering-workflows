# Renode source coverage and dependencies

This package preserves real reusable platform descriptions, peripheral models,
three generic UART Robot templates and the existing VTOR helper. It is not a
Renode installation, a complete SoC implementation or a newly passing firmware
suite. No Renode process, firmware build, physical board or radio is exercised
by the collection's offline source/model tests.

## Runtime and source closure

The required private project profile supplies selected Renode/runner/source
locks, host and embedded Python dependencies, Robot resources, runtime libraries,
platform support, exact firmware/DTS/ELF/map and expected application assertions.
Check the selected runner's own Python/Robot/package requirements; the historical
Python3.12 and package-version recipe is not a portable compatibility proof.
The stdlib source tests run on Python3.11+. Use project-qualified Python3.10+
for the standalone VTOR helper. Embedded peripheral scripts use Renode's selected
PythonPeripheral API/interpreter, not the host's Python merely because syntax
parses. No new tool versions, download, installer or live runtime support claim.

The bundled `platforms/*.repl` reference `scripts/pydev/*.py`. Their matching
first-party models are bundled under that path, not installed into a user's
Renode directory. The named `scripts/pydev/flipflop.py` resource is an explicit
external dependency of the selected Renode distribution, not supplied or faked
here. Verify its exact upstream version, licence and resolver binding. Likewise
verify the selected runtime's built-in UART/CAN/Timer classes, CANMessageFrame,
Reflection/FrameSent and PythonPeripheral APIs. A filename match or CPython mock
does not prove Renode can load the resource or that its callback ABI matches.

Use only a qualified isolated workspace with exact resource resolution, owned
`model-logs` directory and appropriate code-execution/file/network containment.
Relative log paths intentionally replace private absolute paths and global /tmp
destinations. Scope them to that workspace; the helper does not create, isolate,
bound or rotate them. Model log exceptions can affect execution or be swallowed.
Do not install models into a shared mutable runtime or overwrite an upstream
resource to make lookup pass. Missing resource, private profile or interpreter
support blocks the affected firmware run. No host configuration changes follow.

## Model truth and limitations

- The RT118x ANATOP/CCM models return synthetic ready/frequency values; PFD
  stable bits toggle in response to writes. GPC is a register store, XCACHE
  reads disabled, FlexCAN models selected MCR acknowledgements, and S3MU
  fabricates selected reply headers/status. None proves clock-lock timing,
  cache correctness, CAN transport or real ELE crypto/lifecycle/security.
- MCX clock/power/radio ready bits and fixed sensor values are synthetic. The
  TRNG uses a deterministic arithmetic sequence, never secure entropy. Images
  using it cannot establish production key-generation or security claims.
  REPL `enableTrustZone: false` is a simulation setting, not a device-security
  recommendation or authority to alter production protections.
- MCXW23 I2C supplies selected BMP581/FXLS registers and simplified transfer/IRQ
  state, not a physical sensor or complete protocol. Its IRQ lookup uses the
  first emulated machine: multi-machine IRQ ownership remains unqualified.
  GPIO identification uses a shared interpreter dictionary and conventional
  controller/sensor names, not real wiring. Independently validate reset and
  multi-emulation isolation before any claim based on those paths.
- SPI/TCAN models selected register framing, FIFO and CAN-message extraction,
  not electrical SPI/CAN timing or a complete controller/interrupt/error model.
  The companion CAN wire is placed in an unused emulated hole, not silicon.
  Its fallback machine search/reflection callback may choose the wrong target
  or swallow emission failure. Logging a frame is not proof of receipt.
- Some model initialization preserves existing globals; resets may retain state.
  No wall-time, throughput, RF, analog, PMU, secure-boot or deployment acceptance
  follows from register smoke assertions. Labels printed by loaded firmware
  such as hardware-ready/advertising can describe synthetic responses only.

Record the exact model and image hashes, runtime/configuration, hooks, synthetic
inputs, observed assertions and missing paths with every real run. A boot banner
is only boot-smoke proof. Do not equate emulator success with FRDM/EVK/custom PCB,
real controller features, upstream driver completeness or product acceptance.

## Generic Robot templates and VTOR helper

The three `platforms/*.robot` templates require externally supplied `REPL`,
`ELF`, `VTOR`, `SP` and `PC` values for the exact actual image. No old private
path/register address or dummy artifact is a default. Use the actual selected
runner's validated variable-passing contract and verify resolved paths/values
before execution. Historical private firmware assertions are not generic tests.

`scripts/find-vtor.py` is an advisory ELF32 little-endian heuristic. It chooses
the largest qualifying LOAD segment rather than proving it is flash; it does
not fully validate ELF identity, machine/class/endian, segment bounds or vector
alignment. Broad RAM ranges are heuristics, not the exact board map. Review
candidates against the actual trusted ELF/header/map and board before use;
do not automate programming or register control from its output. Malformed or
untrusted input must remain bounded by the actual source-test environment.

## Private retained integration

Exact-image HCI completion/PC hooks, PHY-wait skipping, automatic sensor spawning,
private mesh/sensor Robot/RESC scripts, logs, snapshots and historical measured
results remain private in full. They contain private firmware addresses, paths,
protocol expectations and injected execution. Their useful behaviour is not
deleted or replaced by an empty public stub; later private integration must keep
explicit image binding and honestly label every hook/patch. A loaded flash ELF
with patched simulated memory or control-flow hooks is not unmodified execution.
No private fixture, pass table or saved simulator state is current public proof.

Use the existing qualified Zephyr, hardware, security and delivery owners for
build location, physical device scope, independent review and publication. Source
availability grants no build, install, hardware action, network endpoint, secret,
security exception or release. MemPalace and host-control redesign remain separate.

Assisted-by: Briar
