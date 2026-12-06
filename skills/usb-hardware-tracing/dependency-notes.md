# USB tracing dependencies

## External guidance

Use the separately qualified log-analysis, poka-yoke, preferred-tools and
ops-security owners for bounded reduction, target identity, tool selection and
authority. They are canonical external guidance, not duplicated implementations
in this package. The private project supplies its actual host, SSH route,
device/interface identity, protocol source and approved diagnostic access.

Linux usbmon, libpcap and an already-supported scoped recorder are required by
the Linux recipe; tcpdump is one option, not the only recorder. The manifest
marks tcpdump conditional for that reason. Its finite-deadline example uses
coreutils timeout plus forced-stop/reap handling. Validate the installed filter
syntax and full USB link layout before applying the illustrative byte offset.
Do not install/load a module, change permissions or start a bus-wide capture
merely because this guide names the tools.

Protocol-specific reducers and raw traces remain external private project
dependencies, not bundled parser implementations or test fixtures. The PCAN
field-length example is retained as a mechanism to verify against exact source;
no new driver/runtime/device result was established in this migration. Source
tests do not prove filter isolation or packet arrival. No capture, module load,
device operation, driver change or Windows qualification was performed.
