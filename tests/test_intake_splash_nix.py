# SPDX-License-Identifier: GPL-3.0-or-later
"""Guidance boundaries only; no CAD, display, Nix or host operation runs."""
from pathlib import Path
import unittest


SKILLS = Path(__file__).resolve().parents[1] / 'skills'


class IntakeSplashNix(unittest.TestCase):
    def test_intake_preserves_real_geometry_and_component_evidence(self):
        text = '\n'.join(path.read_text() for path in (SKILLS / 'board-intake').glob('*.md'))
        for boundary in ('proper rigid', 'handedness', 'world', 'parts-evaluation',
                         'fused', 'locked PCB', 'drawings', 'actual private profile',
                         'not automatic publication', 'external implementations'):
            self.assertTrue(boundary.lower() in text.lower(), boundary)
        self.assertNotRegex(text, r"/(?:home|Users)/[A-Za-z0-9._-]+")

    def test_splash_retains_complete_handoff_and_no_customer_artwork(self):
        skill = SKILLS / 'bsp-splashscreen'
        text = '\n'.join(path.read_text() for path in skill.rglob('*.md'))
        for boundary in ('drmDropMaster', 'CLOCK_MONOTONIC', 'simpledrm',
                         'initcall_blacklist=', 'Do not ship', 'native DRM',
                         'fbdev_emulation', 'cold-boot', 'pixel', 'headless boot',
                         'actual approved private brand/artwork profile'):
            self.assertTrue(boundary in text, boundary)
        self.assertTrue((skill / 'agents/openai.yaml').is_file())
        self.assertTrue('../../bsp-screen-support/references/nxp-imx-display-handoff.md' in text)

    def test_nix_pins_secrets_and_isolation_stay_separate(self):
        skill = SKILLS / 'nix-devshell'
        text = '\n'.join(path.read_text() for path in skill.glob('*.md'))
        normalized = ' '.join(text.replace('**', '').split())
        for boundary in ('flake.lock', 'shellHook', 'tmpfs', 'not the Codex runtime sandbox',
                         'Never put credentials', 'Do not enable nesting',
                         'specific review and approval', 'not qualified versions', 'not passive inspection'):
            self.assertTrue(boundary in normalized, boundary)
        for private in ('nixos-26.05',):
            self.assertFalse(private in text, private)

    def test_nix_failure_table_is_not_broken_by_wrapped_cells(self):
        text = (SKILLS / 'nix-devshell/reference.md').read_text()
        rows = [line for line in text.splitlines() if line.startswith('|')]
        self.assertEqual(len(rows), 8)
        self.assertTrue(all(line.endswith('|') for line in rows))


if __name__ == '__main__':
    unittest.main()
