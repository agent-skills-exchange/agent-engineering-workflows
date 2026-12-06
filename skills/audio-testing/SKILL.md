---
name: audio-testing
description: Assemble already-approved WAV inputs into a timed two-sided audio test and inspect timing limitations.
disable-model-invocation: true
metadata:
  agent-skills-exchange-dependencies: dependencies.json
---

# Audio testing

Use the real [WAV assembler](scripts/assemble_test_conversation.py) for offline
conversation fixtures from explicit, already-approved input files. This is not
a voice-generation service or a production media quality gate. Voice identity,
consent, scripts, provider selection and generation belong to the separately
qualified private integration. No TTS backend or private voice wrapper is bundled.

1. Establish the intended use and quality standard: analysis fixture, internal
   explanation or customer/public media. Resolve private data and voice rights.
2. Prepare signed 16-bit PCM mono/stereo WAVs with the same sample rate. Verify
   format and rate independently: the helper does not validate all PCM formats.
3. Use a new dedicated output directory. Review explicit inputs, line order,
   timing arguments and output name before running; existing files are overwritten.
4. Run the assembler using [reference.md](reference.md). Inspect exit status,
   warnings, both timing reports and all three WAVs. Energy-based silence is not
   proof that quiet speech or tails do not overlap.
5. Any listening, playback into a call, provider operation or publication needs
   its own qualified workflow and authority. Do not treat generated files as
   permission to transmit them or change a live audio service.

Keep the input scripts, approved voice/generation metadata and exact source
revision with the private fixture record. Keep separate base, driver and mix
tracks plus TIMING.json and TIMING.md; avoid leaking transcripts or identity in
names, logs and public test artifacts. Use synthetic inputs for public tests.

Read [dependency-notes.md](dependency-notes.md) before use. Source migration and
offline tests do not qualify a real call path, perceptual quality or production.
