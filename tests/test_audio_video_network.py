"""Synthetic offline WAV evidence; no voice generation, playback or providers."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import wave

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / 'skills'
SCRIPT = SKILLS / 'audio-testing/scripts/assemble_test_conversation.py'
SPEC = importlib.util.spec_from_file_location('wav_assembler', SCRIPT)
AUDIO = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUDIO)


class AudioVideoNetwork(unittest.TestCase):
    def test_real_numpy_and_stereo_average(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'stereo.wav'
            with wave.open(str(path), 'wb') as out:
                out.setnchannels(2)
                out.setsampwidth(2)
                out.setframerate(8000)
                out.writeframes(np.array([1000, 3000, -1000, 1000], dtype=np.int16).tobytes())
            rate, samples = AUDIO.load_mono(path)
            self.assertEqual(rate, 8000)
            np.testing.assert_array_equal(samples, [2000, 0])

    def test_clipping_is_explicit(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'clip.wav'
            AUDIO.write_mono(path, 8000, np.array([-40000, 40000], dtype=np.int32))
            _, samples = AUDIO.load_mono(path)
            np.testing.assert_array_equal(samples, [-32768, 32767])

    def test_final_window_and_quiet_speech_are_not_detected(self):
        # A complete one-hop input is omitted by the preserved implementation.
        self.assertEqual(AUDIO.utterances(np.full(160, 2000), 8000), [])
        self.assertEqual(AUDIO.utterances(np.full(8000, 100), 8000), [])

    def test_silence_insertion_resets_custom_threshold(self):
        base = np.zeros(24000, dtype=np.int32)
        base[800:4000] = 100
        base[16000:20000] = 100
        regions = AUDIO.utterances(base, 8000, thr=50)
        self.assertEqual(len(regions), 2)
        padded, redetected = AUDIO.insert_silence_before_last_base(base, 8000, regions, 0.5)
        self.assertEqual(len(padded), 28000)
        self.assertEqual(redetected, [])

    def test_overlong_line_warns_and_can_overlap(self):
        driver, placements, warnings = AUDIO.place_drivers(
            np.zeros(24000, dtype=np.int32), 8000, [[0.1, 0.5], [1.0, 1.5]],
            [np.full(8000, 2000)], 0.5, 0.3)
        self.assertTrue(warnings)
        self.assertGreater(placements[0]['end'], 1.0)
        self.assertTrue(AUDIO.verify_no_overlap([[0.1, 0.5], [1.0, 1.5]],
                                               AUDIO.utterances(driver, 8000)))

    def run_fixture(self, directory, overlong=False, driver_rate=8000):
        base = np.zeros(32000, dtype=np.int32)
        base[800:4000] = 2000
        base[16000:20000] = 2000
        base_path, driver_path = directory / 'input-base.wav', directory / 'input-driver.wav'
        AUDIO.write_mono(base_path, 8000, base)
        AUDIO.write_mono(driver_path, driver_rate,
                         np.full(16000 if overlong else 1600, 2000, dtype=np.int32))
        output = directory / 'output'
        argv = ['assembler', '--base-wav', str(base_path), '--driver-wav', str(driver_path),
                '--out-dir', str(output), '--name', 'synthetic']
        with patch.object(sys, 'argv', argv), contextlib.redirect_stdout(io.StringIO()):
            AUDIO.main()
        return output

    def test_cli_writes_real_input_rate_despite_48k_names(self):
        with tempfile.TemporaryDirectory() as temp:
            output = self.run_fixture(Path(temp))
            for name in ('base', 'driver', 'mix'):
                rate, samples = AUDIO.load_mono(output / f'{name}-48k.wav')
                self.assertEqual(rate, 8000)
                self.assertGreater(len(samples), 0)
            report = json.loads((output / 'TIMING.json').read_text())
            self.assertEqual(report['rate'], 8000)
            self.assertEqual(report['errors'], [])
            self.assertTrue((output / 'TIMING.md').is_file())

    def test_overlap_failure_leaves_outputs_and_reports(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(SystemExit) as failure:
                self.run_fixture(Path(temp), overlong=True)
            self.assertEqual(failure.exception.code, 2)
            output = Path(temp) / 'output'
            self.assertTrue((output / 'mix-48k.wav').is_file())
            self.assertTrue(json.loads((output / 'TIMING.json').read_text())['errors'])

    def test_rate_mismatch_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(SystemExit) as failure:
                self.run_fixture(Path(temp), driver_rate=16000)
            self.assertTrue('rate mismatch' in str(failure.exception))

    def test_guidance_keeps_private_wrapper_out_and_states_limits(self):
        audio = SKILLS / 'audio-testing'
        self.assertFalse((audio / 'scripts/build-test-conversation.sh').exists())
        text = (audio / 'reference.md').read_text()
        for boundary in ('No resampling', 'overlap failure exit 2', 'default energy threshold',
                         'Whole files', 'Existing outputs are replaced'):
            self.assertTrue(boundary in text, boundary)

    def test_video_requires_posture_review_and_network_bench_keeps_uncertainty(self):
        video = (SKILLS / 'video-streaming/reference.md').read_text()
        for boundary in ('action-bound approval', 'raw-body', 'unique receipt table',
                         'monotonic lifecycle', 'bad and stale signatures'):
            self.assertTrue(boundary in video, boundary)
        self.assertFalse('This exception is safe only' in video)
        bench = (SKILLS / 'embedded-engineer/network-audio-bench.md').read_text()
        for boundary in ('does not prove', 'subnet ping sweep', 'not clean OTA acceptance',
                         'one relevant change', 'not permission to burn fuses'):
            self.assertTrue(boundary in bench, boundary)
