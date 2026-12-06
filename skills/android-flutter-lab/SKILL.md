---
name: android-flutter-lab
description: Prepare a scoped Flutter Android emulator or early Chrome review, distinguishing lab evidence from native-device and store acceptance.
disable-model-invocation: true
metadata:
  agent-skills-exchange-dependencies: dependencies.json
---

# Android Flutter lab

Use the actual private lab profile for SDK/Flutter paths, approved AVD/image,
display session, device identity, app package and release configuration. No
personal laptop defaults, product identifiers, voice presets or account data
are shipped. Read [reference.md](reference.md) and
[dependency-notes.md](dependency-notes.md) before operation.

1. Select the exact emulator or phone and intended finite test. Verify current
   ownership, runtime/tool versions and permitted data. No implicit phone reset.
2. Launch a visible emulator as the main process of the approved durable task;
   a short shell timeout can kill its window. Use headless only when requested.
   The [existing launcher](scripts/start-emulator.sh) now requires explicit AVD,
   log path and ANDROID_HOME; review its remaining limitations before use.
3. Use a bounded boot wait and one startup observation: exact adb serial,
   sys.boot_completed=1, state device and expected visible window. A matching
   process, offline adb entry or launch message is not boot acceptance.
4. Run affected Flutter tests, then the required complete CI gate. Build/install
   only to the exact approved serial. Preserve signer/session/storage identity.
5. For early UI review, use Chrome/JS web where compatible. Native permissions,
   accessibility, performance, real sensors, TTS and store QA still need their
   own device/build evidence. See [mobile release](../mobile-app-release/SKILL.md).

## Boundaries

- One related E2E at a time; no overlapping slice scripts or broker listeners.
- Never silently change DNS, firewall, USB-install security, KVM permissions,
  display access or snapshot/data state to make a test work.
- Emulator sensor injection is not physical sensor evidence. Fault injection,
  wake-state changes, APK installs and signed-in device changes need exact scope.
- Release API configuration must match the actual application contract; there
  is no universal dart-define name. Verify APK signing and final endpoint.
- Do not read production authentication/OTP stores as a lab shortcut. Private
  authentication and signing integrations remain separate qualified workflows.
- Mark acceptance evidence emulator, browser, physical device or both. Preserve
  project permissions and private artifact handling; never infer public-demo
  authority from local review. Loading this guide grants no live operations.

For source-built Android images, use [AOSP CI](../android-aosp-ci/SKILL.md).
