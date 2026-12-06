# Store-release dependencies

The private project supplies actual build/signing/upload/distribution helpers,
workflow files, app/store/team identities, profiles, runner admission, deployment
configuration and qualified secret owner. These implementations are external,
not replaced with stubs or bundled through their historical private paths.
The separately qualified android-flutter-lab and product UX owners provide early
web/emulator/UX evidence; neither is a native-store acceptance substitute.

Flutter is required by this workflow; Xcode on a qualified macOS host is needed
for iOS and the Android SDK for Android. The manifest's any-host declaration
describes choosing the actual target, not support for Xcode on Linux. Resolve
platform/tool/action pins and app-specific dependency locks before operation.
No package installation or change to a runner group is implied.

The source-only manifest deliberately supplies no credential values, network
allowlist or installed integration. The project must qualify actual Apple/
Google/GitHub destinations, account scope, signing material and upload APIs.
Secret identifier consistency never authorises credential-value sharing.
Upload, internal/external distribution, tester communication and production
changes are separate consequential actions requiring exact current authority.
No build, signing, upload, distribution or store API request ran in migration.
