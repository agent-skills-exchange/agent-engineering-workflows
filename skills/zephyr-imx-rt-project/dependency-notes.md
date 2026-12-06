# Zephyr project dependencies and private integration

This is general project, manifest, proof-class and Bluetooth guidance. It does
not create repositories, chats, MemPalace records, worktrees, CI runners or lab
bookings. The existing private profile supplies the actual customer registry,
ownership, qualified memory integration, board/project/module pins, helper
implementations, paths, workspace policy, credentials, security requirements,
release acceptance and current authority. Private people, customer mappings,
legal policy and historical fork/release comparisons are not public defaults.

MemPalace templates describe an existing integration boundary only. They are
not an instruction to redesign memory or start periodic handoff reads/writes.
The principal's separate post-migration MemPalace review remains separate.
No memory record, lane label or helper name grants authority or access.

## Actual selected toolchain

Select west, CMake/Ninja, Python and the appropriate Zephyr SDK/toolchain from
the actual source lock. These are external tools, not bundled or installed.
The manifest is a declared workflow contract, not a fully pinned installation.
Upstream Zephyr, Nordic NCS and their controller/codec dependencies are different
source/runtime combinations; qualify the selected release and actual board.
The Nordic SDK is conditional, not a new requirement for every i.MX project.
BabbleSim is optional where supported; Renode is a separately reviewed local
skill/tool integration and cannot be replaced by a compile-only smoke claim.

Different west manifest pins require separate topdirs/module state. A Git
worktree alone does not populate west dependencies. Match full SHAs and selected
SDKs, use the actual approved build executor and trust-separated caches, and
run the real project's complete affected pin/smoke matrix. Project matrix/lab/
pin/worktree helpers named in historical private recipes are not bundled code.
Do not invent replacements or claim pin checks ran because guidance is present.

## Hardware, radio and security boundaries

Use the principal-selected simulation/acceptance boundary for the actual stack.
Renode on the target flash ELF, host native_sim, simulated radio, real HCI/radio,
EVK/FRDM and custom PCB evidence remain different classes. Controller labels
alone do not prove BIG/BIS/ISO support, actual RF reception or audible output.
Keep controller ownership exclusive and verify the exact USB adapter before an
authorised HCI user-channel operation. No implicit root/CAP_NET_ADMIN grant,
interface-MCU reflashing, board purchase or hosted-CI USB access follows.

Apply the actual qualified project's entropy/key-lifecycle requirements. Enclave
entropy, opaque identity keys, MCUboot image signing and hosted tenant secrets
are separate concerns. Timer entropy is not production security evidence. A
compile or successful hosted auth does not establish regulatory compliance.
Retain required enclave-backed paths where that project requires them; do not
silently replace its reviewed crypto-driver fork with stock or drop required
RAM staging. Fuse/AHAB/manufacturing changes retain exact separately verified
authority, pre/post-state evidence and their irreversible-operation controls.

## External guidance

Use the actual qualified collaboration/worktree, lab access, update-host,
security and PR/review owners only for the task phase needing them. Follow the
host's approved Git route and preserve real CI/review/signing gates. Direct
user-authored development-device designation applies narrowly to the requested
device operations, not repository publication or unrelated resources.
Missing private integration blocks live work, not read-only source review.

Assisted-by: Briar
