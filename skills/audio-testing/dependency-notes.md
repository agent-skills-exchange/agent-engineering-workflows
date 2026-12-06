# Audio dependencies

The bundled assembler requires Python and real NumPy, plus explicit already-
approved signed 16-bit PCM WAVs. It does not generate voices, resample inputs,
play audio or place calls. The private voice wrapper and host presets are not
bundled; do not invent a replacement backend from another communication skill.

Offline tests use NumPy 2.3.5 and Python 3.11+ on Linux x86_64. The collection's
hash-pinned test requirements cover CPython 3.11–3.14 manylinux wheels only;
other runtimes/platforms require their own qualification. Dependency declaration
is not an installation or universal support claim. No package is installed by
the helper. Review the [implementation limits](reference.md) before use.

Actual voice consent, provider credentials, private scripts and artifact custody
remain with the qualified private project. Public tests contain synthetic tones
only and do not establish perceptual quality, real hardware or call acceptance.
