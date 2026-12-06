"""Offline source/shell checks; never launch an emulator, device or capture."""
from pathlib import Path
import os
import subprocess
import unittest

SKILLS = Path(__file__).resolve().parents[1] / 'skills'


class AndroidUsb(unittest.TestCase):
    def test_existing_launcher_syntax_and_required_avd(self):
        script = SKILLS / 'android-flutter-lab/scripts/start-emulator.sh'
        checked = subprocess.run(['bash', '-n', str(script)], capture_output=True)
        self.assertEqual(checked.returncode, 0)
        # No arguments exits before pgrep/adb/emulator or any log file access.
        missing = subprocess.run(['bash', str(script)], env={'PATH': os.defpath},
                                 capture_output=True, timeout=5)
        self.assertNotEqual(missing.returncode, 0)
        self.assertTrue(b'explicit approved AVD' in missing.stderr)

    def test_launcher_requires_explicit_sdk_log_and_inherits_display(self):
        text = (SKILLS / 'android-flutter-lab/scripts/start-emulator.sh').read_text()
        for boundary in ('explicit private log path required', 'explicit approved Android SDK',
                         'exec "$ANDROID_HOME/emulator/emulator"', 'pgrep -f',
                         '-gpu swiftshader_indirect'):
            self.assertTrue(boundary in text, boundary)
        for forbidden in ('Pixel_7', '$HOME', 'DISPLAY=', 'QT_QPA_PLATFORM='):
            self.assertFalse(forbidden in text, forbidden)

    def test_android_keeps_lab_limits_and_removes_private_auth_shortcuts(self):
        text = ' '.join(' '.join(p.read_text().split()) for p in (SKILLS / 'android-flutter-lab').glob('*.md'))
        for boundary in ('production OTP', 'not secret storage', '127.0.0.1',
                         'No model-driven polling', 'not boot acceptance',
                         'not a real shake', 'INSTALL_FAILED_USER_RESTRICTED',
                         'regex process-match', 'same-signer', 'AAB is not'):
            self.assertTrue(boundary in text, boundary)
        for forbidden in ('namespace-id', '~/.cursor-secrets'):
            self.assertFalse(forbidden in text, forbidden)

    def test_usb_retains_device_isolation_and_finite_capture_boundary(self):
        text = (SKILLS / 'usb-hardware-tracing/SKILL.md').read_text()
        for boundary in ('No capture first/filter later', 'forced-stop/reap',
                         'packet arrival once', 'not fresh hardware measurements',
                         'do not remove pre-existing tracers', 'not a decoder'):
            if boundary == 'do not remove pre-existing tracers':
                self.assertTrue(boundary.lower() in text.lower(), boundary)
            elif boundary == 'not a decoder':
                self.assertTrue('separately maintained protocol reducers' in text)
            else:
                self.assertTrue(boundary in text, boundary)

    def test_usb_retains_actual_record_and_unknown_field_lesson(self):
        text = (SKILLS / 'usb-hardware-tracing/references/linux-usbmon.md').read_text()
        for boundary in ('link[11] = 42', '189 and220', '48 and64', 'pcapng',
                         'TX\nis absent', 'unknown TX, not zero', 'forced stop',
                         'PEAK9.3.3', 'not standing sudo'):
            self.assertTrue(boundary in text, boundary)
