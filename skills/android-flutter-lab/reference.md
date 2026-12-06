# Android and Flutter lab reference

## Environment and emulator

Resolve the exact Flutter and Android SDK paths from the private lab profile;
check flutter doctor, the chosen JDK, installed emulator/adb and AVD image pin.
On Wayland, an emulator using XWayland may require the actual DISPLAY and
QT_QPA_PLATFORM=xcb. Do not invent :0/wayland-0 or widen display permissions.
Use only already-approved KVM access; presence of /dev/kvm is not permission.

Historical source observations found a Google APIs API35 image more reliable
than an API36 Play cold boot and found 1536MB too small for that test. These are
not universal current image/RAM defaults. Inspect the actual image, resource
limits and workload. Snapshot DNS trouble is a diagnostic hypothesis, not a
reason to substitute a public DNS server. Wipe/reset/snapshot removal requires
explicit selection and recovery/data-loss review.

The source launcher requires explicit arguments:

```sh
ANDROID_HOME=/approved/android-sdk bash scripts/start-emulator.sh approved-avd /approved/private/emulator.log
```

It uses existing PATH/display settings and invokes the real emulator with
swiftshader_indirect and no boot animation. Its inherited pgrep check is a
regular-expression substring match, not stable AVD identity: a false match can
skip launch. adb devices lists attached devices, not proof this AVD booted.
The helper does not create a durable supervisor, enforce a boot deadline,
validate log symlinks/permissions, lock the AVD or qualify host GPU/display flags.
Use a new private log path and exact owned task; do not infer operational safety
from shell syntax tests. No emulator or AVD was launched during migration.

Use the existing host's finite task/timeout mechanism for a bounded adb wait,
then query the exact selected adb serial once for sys.boot_completed=1 and
device state, and confirm the visible window. No model-driven polling, broad
qemu kill or automatic relaunch. Reconcile the actual owned process after a
launch failure before retrying. Keep startup failure distinct from test failure.

## Flutter test and install

Run only changed tests during a repair cycle where selection is trustworthy;
config/lock/import-graph changes may require the full suite. Required CI remains
complete. The original project-specific test selector and slice E2E scripts are
external private implementations, not bundled here or replaced with stubs.

Choose debug/release intentionally. Build the matching APK before flutter install
and select the exact emulator/phone serial. An AAB is not an adb-installable APK.
A release build flag does not prove a release signer; inspect the actual APK.
Changing signer or uninstalling can destroy secure storage and sign-in state.
Prefer an authorised same-signer in-place update when appropriate; do not
uninstall, sideload or change device security as a troubleshooting default.

For MIUI INSTALL_FAILED_USER_RESTRICTED, inspect the actual device policy. An
Install via USB toggle or alternate sideload route changes the security boundary
and needs review/authority; it is not an automatically approved recovery path.
Verify the app's required release endpoint/config from actual code and final
artifact rather than copying a private product's dart-define or server address.
Secrets in dart-defines can enter APKs, process arguments and logs; they are not
secret storage. Use the existing qualified private authentication/signing owner.

For bounded sensor/UI tests, verify actual app semantics and baseline. Emulator
acceleration injection is not a real shake. uiautomator content-desc/bounds can
help target controls, but Flutter may omit row values. OCR/screenshot evidence
can reveal input corruption; keep codes/screenshots private and do not claim
OCR equals secure authentication. Do not read or consume production OTP records
or repeatedly send sign-in requests to improve a test.

## Browser review

Only add web scaffolding when the project authorises those source changes.
Run flutter devices, then the approved Chrome target or build web. If a local
static server is needed, bind explicitly to 127.0.0.1 and choose an approved
port; the default all-interface http.server command is not a safe lab default.
Sharing a URL, opening a firewall or publishing assets needs separate approval.

JS web is an early-feedback option, not a universal target. Wasm is conditional
on the exact Flutter/browser/plugin versions and WasmGC support; a plugin dry-run
warning does not necessarily mean the JS build failed. Do not repeat historical
browser compatibility claims as current facts without actual version evidence.
Review phone-width layout and interactions under the qualified UX owner. Browser
success does not establish TalkBack/VoiceOver, device permissions, sensors, TTS
fidelity, performance, signing, TestFlight/Play or real phone acceptance.

Official starting point: https://docs.flutter.dev/platform-integration/web/wasm
The migration did not install tools, alter a phone, authenticate or serve a demo.
