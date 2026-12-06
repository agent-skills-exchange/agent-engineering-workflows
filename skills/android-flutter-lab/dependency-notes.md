# Android lab dependencies

Actual SDK/Flutter/JDK versions, AVD image and data, hardware acceleration,
display session, device serial, app package and release configuration come from
the required private lab profile. The launcher uses Bash, pgrep, Android emulator
and adb. These are real tools, not bundled implementations. Chrome is conditional
for browser review. Linux is the source's declared lab platform, not proof of
all architectures, image combinations, display stacks or physical phones.

The original private session/account/authentication material and historical
baseline are preserved privately. No production OTP lookup, account identifier,
credential resolver or private E2E implementation is shipped. The actual private
secret, UX and authentication owners remain external dependencies; absence is
not permission to invent one or bypass authentication. Store signing/upload
guidance belongs to [mobile release](../mobile-app-release/SKILL.md).

The adapted existing launcher requires explicit AVD, log path and ANDROID_HOME.
It still has regex process-match, log-safety, ownership and supervision limits
described in [reference.md](reference.md). Offline tests check source/shell
contracts without launching emulator/adb. No host configuration, SDK install,
KVM permission, DNS, authentication, web server or phone operation was performed.
