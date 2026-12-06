"""Real helper functions under mocks; never open /dev/input or alter udev."""
import ast
import contextlib
import importlib.util
import io
from pathlib import Path
import unittest
from unittest.mock import patch

SKILL = Path(__file__).resolve().parents[1] / 'skills/weston-browser-lab'
SCRIPT = SKILL / 'scripts/remote_input.py'
SPEC = importlib.util.spec_from_file_location('weston_input_source', SCRIPT)
INPUT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(INPUT)


class WestonInput(unittest.TestCase):
    def test_real_source_parses_and_private_remote_wrapper_not_bundled(self):
        ast.parse(SCRIPT.read_text())
        self.assertFalse((SKILL / 'scripts/weston-board-lab.sh').exists())

    def test_rule_quoting_and_allowlist(self):
        self.assertEqual(INPUT.udev_rule_value('a"b\\c'), 'a\\"b\\\\c')
        self.assertEqual(INPUT.UDEV_CLONE_KEYS,
                         ('WL_OUTPUT', 'LIBINPUT_CALIBRATION_MATRIX', 'ID_SEAT'))

    def test_policy_mismatch_rejected(self):
        with patch.object(INPUT, 'udev_properties', return_value={'ID_INPUT_TOUCHSCREEN': '1'}):
            with self.assertRaises(RuntimeError):
                INPUT.verify_cloned_policy('/mock/event', {'WL_OUTPUT': 'output-a'})

    def test_policy_extra_properties_are_not_rejected(self):
        with patch.object(INPUT, 'udev_properties', return_value={
                'ID_INPUT_TOUCHSCREEN': '1', 'ID_SEAT': 'unexpected-seat'}):
            self.assertEqual(INPUT.verify_cloned_policy('/mock/event', {}),
                             ['ID_INPUT_TOUCHSCREEN'])

    def test_bounds_reject_before_event_emission_but_after_clone(self):
        xi, yi = {'min': 10, 'max': 1010}, {'min': 20, 'max': 2020}
        with patch.object(INPUT, 'touch_device', return_value=(99, 'mock', 'mock', xi, yi, [])) as create, \
             patch.object(INPUT, 'destroy') as destroy, patch.object(INPUT, 'touch_down') as down:
            with self.assertRaises(SystemExit):
                INPUT.do_tap('/mock/event', 1001, 0, normalized=True)
            create.assert_called_once()
            destroy.assert_called_once_with(99)
            down.assert_not_called()

    def test_normalized_coordinate_uses_deployed_min_max(self):
        xi, yi = {'min': 10, 'max': 1010}, {'min': 20, 'max': 2020}
        with patch.object(INPUT, 'touch_device', return_value=(99, 'mock', 'mock', xi, yi, [])), \
             patch.object(INPUT, 'destroy') as destroy, patch.object(INPUT, 'touch_down') as down, \
             patch.object(INPUT, 'touch_up'), patch.object(INPUT.time, 'sleep'), \
             contextlib.redirect_stdout(io.StringIO()):
            INPUT.do_tap('/mock/event', 250, 750, normalized=True)
            down.assert_called_once_with(99, 260, 1520)
            destroy.assert_called_once_with(99)

    def test_swipe_duration_rejected_before_clone(self):
        with patch.object(INPUT, 'touch_device') as create:
            for duration in (0, 5.1, float('nan')):
                with self.assertRaises(SystemExit):
                    INPUT.do_swipe('/mock/event', 0, 0, 1, 1, duration)
            create.assert_not_called()

    def test_keyboard_releases_chord_in_reverse_and_destroys(self):
        events = []
        with patch.object(INPUT, 'create_device', return_value=99), \
             patch.object(INPUT, 'emit', side_effect=lambda *event: events.append(event)), \
             patch.object(INPUT, 'sync'), patch.object(INPUT, 'destroy') as destroy, \
             patch.object(INPUT.time, 'sleep'), contextlib.redirect_stdout(io.StringIO()):
            INPUT.do_key('ctrl+a')
            self.assertEqual([e[2:] for e in events], [(29, 1), (30, 1), (30, 0), (29, 0)])
            destroy.assert_called_once_with(99)

    def test_guidance_does_not_claim_readonly_clone_or_physical_acceptance(self):
        text = ' '.join((SKILL / 'SKILL.md').read_text().split())
        for boundary in ('probe-clone is not read-only', 'temporary udev rule',
                         'Never poll screenshots', 'not the physical controller',
                         'No generic fake replacement', 'Never enable debug-tweaks'):
            self.assertTrue(boundary in text, boundary)
        notes = ' '.join((SKILL / 'dependency-notes.md').read_text().split())
        for boundary in ('Unexpected extra clone properties', 'leak descriptors',
                         'invalid point can still', 'not a complete untrusted-rule'):
            self.assertTrue(boundary in notes, boundary)
