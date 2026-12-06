# SPDX-License-Identifier: GPL-3.0-or-later
"""Portable methods and private binding boundaries, not runtime qualification."""
from pathlib import Path
import unittest


SKILLS = Path(__file__).resolve().parents[1] / 'skills'


class ZephyrSource(unittest.TestCase):
    def test_trace_methods_remain_and_private_routes_do_not(self):
        skill = SKILLS / 'zephyr-systemview-jlink'
        text = '\n'.join(path.read_text() for path in skill.glob('*.md'))
        for boundary in ('OVERFLOW', 'matched', 'ok_Hz', 'CPU%', 'one client',
                         'stack-safety.md', 'wire', 'exact owned', 'licence'):
            self.assertTrue(boundary in text, boundary)
        for private in ('Alt+C', 'pkill -f'):
            self.assertFalse(private in text, private)
        notes = (skill / 'dependency-notes.md').read_text()
        for boundary in ('protected route', 'not supplied', 'not runtime support',
                         'cannot replace', 'No SEGGER binary'):
            self.assertTrue(boundary in notes, boundary)

    def test_zephyr_manifest_radio_and_board_proofs_stay_distinct(self):
        skill = SKILLS / 'zephyr-imx-rt-project'
        text = '\n'.join(path.read_text() for path in skill.glob('*.md'))
        for boundary in ('different west', 'full 40-char SHAs', 'nRF Connect SDK',
                         'PCA10040', 'CAP_NET_ADMIN', 'BIG/BIS', 'BabbleSim',
                         'same ARM ELF', 'pin-bump', 'stack-safety.md',
                         'RAM staging', 'opaque', 'separately verified authority'):
            self.assertTrue(boundary in text, boundary)
        self.assertNotRegex(text, r"/(?:home|Users)/[A-Za-z0-9._-]+")

    def test_memory_and_legal_integration_are_not_redesigned_or_qualified(self):
        skill = SKILLS / 'zephyr-imx-rt-project'
        notes = (skill / 'dependency-notes.md').read_text()
        reference = (skill / 'reference.md').read_text()
        for boundary in ('post-migration MemPalace review remains separate',
                         'does\nnot create repositories', 'does not establish regulatory compliance',
                         'do not\nsilently replace', 'customer mappings'):
            self.assertTrue(boundary in notes, boundary)
        self.assertTrue('does not define legal policy or establish CRA compliance' in reference)
        self.assertFalse('current-session fuse OK' in reference)

    def test_display_pmu_lessons_are_merged_without_private_bench_state(self):
        skill = SKILLS / 'embedded-engineer'
        text = (skill / 'display-pmu-bench.md').read_text()
        for boundary in ('not permanent board identity', 'actual CLI-to-wire command',
                         'full-board current', 'configured\ninterval',
                         'zero probe reference voltage', 'Blanking eMMC boot regions is destructive',
                         'security-policy boundary', 'does not prove a fault',
                         'No contact', 'no lab operation'):
            self.assertTrue(boundary.lower() in text.lower(), boundary)
        for private in ('chat_id',):
            self.assertFalse(private in text, private)
        hotpatch = (skill / 'hotpatching.md').read_text()
        self.assertTrue('[display/PMU bench methods](display-pmu-bench.md)' in hotpatch)


if __name__ == '__main__':
    unittest.main()
