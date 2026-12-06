# Source qualification and known limits

This is reusable engineering source, not a released or installed harness.
Source preparation covers24 public skill entries, including reusable methods
merged from two additional private/mixed owners. Private project profiles,
credentials, people, host controls and historical baselines are not supplied.

The2026-12-06 local source review used82 passing offline tests and24 dependency
manifests/72 rejection cases against the pinned real checker. Tests use synthetic
WAVs, real NumPy, shell/source checks and mocked helper/device contexts. They
do not prove SDK/provider, firmware, physical hardware, engine or store behaviour.

## The static scanner gate did not pass

Across24 exact skill snapshots, recommendations were8 passed-static-checks,
11 needs-review and5 blocked. The scanner reported9 HIGH and27 MEDIUM findings.
All findings were locally triaged; this is not independent/Preloop approval.
Several matches negate unsafe behaviour or use ordinary technical terms, but
the retained inspection gaps and privileged-helper limits are real. No scanner
suppression, baseline, threshold change or complete-inspection claim is made.
Raw source/findings evidence remains in private custody to avoid disclosing
private host paths. A source-publication exception, if approved, does not turn
this result into a pass or authorise installation/runtime use.

Known gaps include external/runtime files not bundled and a bounded-parser
limitation on a documented runtime compiler expression. Dependency hashes are
artifact identities, not vulnerability/advisory clearance or universal support.

## Runtime limitations to qualify before use

- Bus Pirate: device-selection, parser-override, response/drain and teardown
  limitations; not a qualified unattended hardware controller.
- Renode: synthetic peripheral/models and actual-image templates, not proof of
  unmodified firmware, physical RF, security or realistic entropy.
- Audio: assumed PCM format, energy-detection/fit limitations, clipping, files
  written before overlap failure and48k filenames without resampling.
- Android: explicit AVD/log/SDK but inherited regex process discovery, ownership,
  log and supervision limitations; browser/emulator success is not phone QA.
- Weston: even clone verification creates uinput/udev state; incomplete policy/
  capability cloning, trusted-rule input, timeout and cleanup limitations remain.
- SDK/engine/store/provider guides: actual versions, credentials, signing,
  deployment, permissions, licences and end-to-end acceptance remain external.
- Flashing, fuses, sudo, debug servers, capture, input and access-control changes
  require their own exact scope, target identity, safeguards and authority.

Read each skill's dependency notes before use. Availability in a repository is
not permission to operate a device, contact a provider, relax a control or publish
media. Release, catalogue distribution and whole-harness caller adoption remain
separate work. Preserve required review, CI, signing and security gates.

Assisted-by: Briar
