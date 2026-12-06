# Offline audio fixture reference

Example with explicit, already-qualified synthetic WAV inputs:

```sh
python3 scripts/assemble_test_conversation.py \
  --base-wav /approved/fixture/base.wav \
  --driver-wav /approved/fixture/driver-line.wav \
  --out-dir /approved/new-fixture-output \
  --gap-after 0.5 --tail-guard 0.3 --name synthetic-fixture
```

The base must contain at least two detectable utterances, with one following
silence per driver line. Multiple --driver-wav arguments preserve their order.
--extra-before-last-base inserts silence before the final base utterance.
--energy-thr defaults to 350 and --min-gap-verify to 0.05 seconds.

## Outputs and limits of the preserved implementation

- base-48k.wav, driver-48k.wav and mix-48k.wav are mono signed 16-bit outputs.
  The names always say 48k; the real rate is the input rate. No resampling occurs.
- TIMING.json records actual rate, placements, warnings and errors; TIMING.md
  records detected events. Files are written before overlap failure exit 2.
  Even exit 0 is not a comprehensive no-overlap, fit or quality proof.
- Input decoding assumes signed 16-bit PCM and only handles one/two channels;
  stereo is averaged. Sample width/compression are not fully validated.
- Detection uses 20ms RMS windows and a minimum 0.12s region. Quiet speech can
  disappear. The final full/partial window is omitted by the original loop.
- Silence insertion re-detects with the default energy threshold rather than
  preserving a caller-supplied threshold. Check the resulting timing explicitly.
- An overlong driver may be placed 0.25s after a base region with a warning even
  when it does not fit. Energy verification can catch some overlaps, not all
  low-energy tails. A warning is not an acceptance waiver.
- Nonfinite/negative timing inputs are not comprehensively guarded. Whole files
  are loaded into memory; use bounded fixtures and validate arguments externally.
- The mix saturates at int16 limits. Inspect clipping and intelligibility against
  the intended quality standard, not only timing or process success.
- Existing outputs are replaced. Use a new directory and review paths; output
  creation is not atomic. A failed run can leave apparently usable artifacts.

The original private shell wrapper is deliberately not shipped: it selects a
private voice workflow, can select the newest WAV from a shared output root,
overwrites outputs and assumes local ffmpeg/playback paths. It remains preserved
privately, not a qualified generic backend. No provider, playback or live call
was exercised during migration. Tests use synthetic audio and real NumPy.
