# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline characterization of preserved bp6 code, not device qualification."""
import contextlib
import importlib.machinery
import importlib.util
import io
from pathlib import Path
import types
import unittest
from unittest.mock import Mock, patch


SOURCE = Path(__file__).resolve().parents[1] / 'skills/bus-pirate-lab/scripts/bp6'


def load_helper():
    # Never import a real serial implementation or open a device in tests.
    sentinel = types.ModuleType('serial')
    sentinel.Serial = Mock(side_effect=AssertionError('hardware IO forbidden'))
    sentinel.SerialException = OSError
    loader = importlib.machinery.SourceFileLoader('bp6_source_under_test', str(SOURCE))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    module = importlib.util.module_from_spec(spec)
    with patch.dict('sys.modules', {'serial': sentinel}):
        loader.exec_module(module)
    return module


class BusPirateSource(unittest.TestCase):
    def setUp(self):
        self.module = load_helper()
        self.out = io.StringIO()
        self.capture_out = contextlib.redirect_stdout(self.out)
        self.capture_err = contextlib.redirect_stderr(self.out)
        self.capture_out.__enter__()
        self.capture_err.__enter__()
        self.addCleanup(self.capture_out.__exit__, None, None, None)
        self.addCleanup(self.capture_err.__exit__, None, None, None)

    def test_import_never_opens_serial(self):
        self.module.serial.Serial.assert_not_called()

    def test_cleanup_strips_ansi_status_and_duplicate_lines(self):
        raw = '\x1b[31mI2C>\x1b[0m\r\nI2C>\r\nOFF\t0.0V GND\r\n'
        self.assertEqual(self.module.strip_ansi(raw), 'I2C>\n')

    def test_serial_command_uses_cr_only(self):
        bp = self.module.BusPirate.__new__(self.module.BusPirate)
        bp.ser = Mock()
        bp._drain = Mock(return_value=b'I2C>\r\n')
        self.assertEqual(bp.cmd('scan', settle=0.4), 'I2C>\n')
        bp.ser.write.assert_called_once_with(b'scan\r')
        bp.ser.flush.assert_called_once_with()
        bp._drain.assert_called_once_with(0.4)

    def test_existing_globals_work_after_subcommand(self):
        globals_, rest = self.module.extract_globals(
            ['cmd', 'v', '--port=/fixture/by-id/unit-if00', '--settle', '1.5'])
        self.assertEqual(rest, ['cmd', 'v'])
        self.assertEqual(globals_['port'], '/fixture/by-id/unit-if00')
        self.assertEqual(globals_['settle'], 1.5)
        self.assertFalse(globals_['allow_dangerous'])

    def test_raw_leading_dangerous_commands_remain_blocked(self):
        for value in ('$', '~', 'reboot', 'W 3.3 50'):
            with self.subTest(value=value), self.assertRaises(SystemExit):
                self.module.ensure_safe_cmd(value, False)

    def test_known_raw_checker_is_not_chain_safety_or_authority(self):
        # Characterizes a known limitation; this is not approval for the command.
        self.assertIsNone(self.module.ensure_safe_cmd('i; reboot', False))
        self.assertIsNone(self.module.ensure_safe_cmd('reboot', True))

    def test_power_range_and_teardown_sequence(self):
        self.assertEqual(self.module.power_steps(3.3, 50, True), ['W 3.3 50', 'P'])
        for voltage in (0.7, 5.1):
            with self.subTest(voltage=voltage), self.assertRaises(SystemExit):
                self.module.power_steps(voltage, 50, False)
        self.assertEqual(self.module.teardown_steps(3.3, True, False),
                         ['p', 'w', 'm hiz'])
        self.assertEqual(self.module.teardown_steps(3.3, True, True), [])

    def test_scan_sequence_and_known_exitcode_not_ack_proof(self):
        bp = Mock()
        bp.cmd.return_value = 'Invalid command: scan'
        code = self.module.cmd_i2c_scan(bp, 400, 3.3, True, 50, False)
        self.assertEqual([call.args[0] for call in bp.cmd.call_args_list],
                         ['m i2c -s 400', 'W 3.3 50', 'P', 'scan', 'p', 'w', 'm hiz'])
        self.assertEqual(code, 0)  # Existing weakness, not successful bus acceptance.

    def test_bridge_does_not_send_interactive_bridge_command(self):
        bp = Mock()
        bp.cmd.return_value = 'UART>'
        self.module.cmd_uart(bp, 115200, None, False, 50, False, True)
        self.assertEqual([call.args[0] for call in bp.cmd.call_args_list],
                         ['m uart -b 115200', 'i'])

    def test_selftest_pass_fail_timeout_are_distinct(self):
        for matched, code in ((self.module.PASS_RE, 0), (self.module.FAIL_RE, 1), (None, 2)):
            with self.subTest(code=code):
                bp = Mock()
                bp.read_until.return_value = ('fixture\n', matched)
                self.assertEqual(self.module.cmd_selftest(bp, 0.1), code)
                bp.ser.write.assert_called_once_with(b'~\r')

    def test_main_closes_serial_after_dispatch_error(self):
        bp = Mock()
        bp.cmd.side_effect = RuntimeError('fixture failure')
        with patch.object(self.module, 'resolve_port', return_value='/fixture/unit'), \
                patch.object(self.module, 'BusPirate', return_value=bp), \
                self.assertRaises(RuntimeError):
            self.module.main(['info'])
        bp.close.assert_called_once_with()

    def test_no_installer_or_private_lab_identity(self):
        text = SOURCE.read_text()
        for private in ('~/.cursor',):
            self.assertFalse(private in text, private)
        notes = (SOURCE.parent.parent / 'dependency-notes.md').read_text()
        for boundary in ('qualified unattended device controller', 'parser override',
                         'continuous output', 'Exit0 is not proof', 'same\n  unit'):
            self.assertTrue(boundary in notes, boundary)


if __name__ == '__main__':
    unittest.main()
