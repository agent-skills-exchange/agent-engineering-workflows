---
name: mobile-app-release
description: Prepare Flutter iOS TestFlight and Google Play release CI with explicit signing, artifact and distribution gates.
disable-model-invocation: true
metadata:
  agent-skills-exchange-dependencies: dependencies.json
---

# Mobile app release CI

Reusable Flutter release guidance, not a workflow implementation or store-upload
grant. The private project supplies actual workflow files, build/signing/upload
helpers, app IDs, runner groups, profiles, entitlement and distribution policy.
Read [dependency-notes.md](dependency-notes.md) before operation.

## Build and signing boundary

- Pin the Flutter/toolchain versions and reviewed GitHub Actions by immutable
  source identity. Check each action's actual runtime and runner compatibility;
  do not infer a supported Node version from an action's major number.
- Use a qualified project-owned macOS runner for iOS. Check repository admission
  to its runner group rather than assuming a queued job will run or fall back.
  Changing runner access needs its own authority. Android builds can use a
  separately qualified Linux runner. Keep lint/tests off scarce macOS capacity.
- Inject the approved production API endpoint at build time. An emulator-loopback
  default is not a production endpoint; verify the exact final artifact config.
- Separate build and upload/distribution gates. A manual workflow, tag or commit
  marker selects work; it does not itself establish publication authority.
- Secret names may be consistent across repositories; never infer permission
  to share credential values. Use app/team-scoped least privilege. iOS profiles
  and Android upload keystores must match the exact app and account.

Example secret identifiers (no values supplied):

- IOS_DISTRIBUTION_CERTIFICATE_P12 and its password;
  IOS_APPSTORE_PROVISIONING_PROFILE; APPSTORE_CONNECT_ISSUER_ID,
  APPSTORE_CONNECT_KEY_ID and APPSTORE_CONNECT_PRIVATE_KEY.
- PLAY_SERVICE_ACCOUNT_JSON; ANDROID_UPLOAD_KEYSTORE_BASE64;
  ANDROID_KEYSTORE_PASSWORD, ANDROID_KEY_PASSWORD and ANDROID_KEY_ALIAS.

Keep the recoverable source in the qualified secret manager; GitHub Actions
secrets are write-only. Use the existing qualified private secret-capture and
deployment workflow, never chat, MCQ freeform, logs or command-line values.
Never commit *.jks, *.p12, *.p8, key.properties or service-account JSON.
Treat retention and access to signed artifacts as sensitive project decisions.

## iOS

CFBundleVersion must increase relative to the app's uploaded history; a CI run
number alone is not proof after workflow resets or multiple release sources.
Verify profile, certificate, bundle ID, entitlements and actual signed archive.
Upload acceptance does not mean testers can install it: group assignment is
separate. Use the actual reviewed App Store Connect distribution helper only
under explicit distribution authority. Internal/external groups have different
eligibility/review requirements; do not infer a review waiver or auto-distribute.

## Android

Increase versionCode relative to actual Play history before every upload.
Play App Signing holds the release key; the AAB uses the approved upload key.
Retain the exact AAB and rejection evidence under project retention policy even
if Play rejects a duplicate versionCode. A commit-marker implementation must
define whether it scans all commits or only the head: a squash or earlier marker
can select an unexpected upload. It still cannot bypass release approval.

## Review and acceptance

Use the qualified product UX owner before polish claims. Early Chrome/Flutter
web click-through can shorten feedback, but does not prove native permissions,
signing, device input, store acceptance or customer quality. The separately
qualified android-flutter-lab owner handles local emulator/web evidence.

Record exact source/manifest/tool pins, app/account/channel identity, artifact
hash, signing validation, store response and authorised tester-group evidence.
Do not record secrets, signed URLs or personal tester data. Publication, tester
notification, runner admission and production changes require their own gates.
Source migration and offline checks do not constitute a real store release.
