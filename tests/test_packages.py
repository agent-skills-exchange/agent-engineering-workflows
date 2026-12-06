# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline source-package contracts, not engineering runtime qualification."""
import json
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]


class Packages(unittest.TestCase):
    def test_exact_index_and_independent_entries(self):
        index = json.loads((ROOT / 'dependencies.json').read_text())
        self.assertEqual(index['format'], 'agent-skill-collection-v1')
        names = {path.name for path in (ROOT / 'skills').iterdir()}
        self.assertEqual(set(index['skills']), names)
        self.assertEqual(names, {'cannelloni', 'android-aosp-ci',
                                 'embedded-boot-profiling', 'imx-low-power-core', 'mcu-low-power',
                                 'u-boot', 'bsp-screen-support', 'lmp-board-bringup',
                                 'embedded-engineer', 'bus-pirate-lab',
                                 'zephyr-systemview-jlink', 'zephyr-imx-rt-project', 'renode',
                                 'board-intake', 'bsp-splashscreen', 'nix-devshell',
                                 'audio-testing', 'video-streaming', 'cursor-sdk',
                                 'godot', 'mobile-app-release', 'android-flutter-lab',
                                 'usb-hardware-tracing', 'weston-browser-lab'})
        for name, record in index['skills'].items():
            self.assertEqual(record['manifest'], f'skills/{name}/dependencies.json')
            text = (ROOT / 'skills' / name / 'SKILL.md').read_text()
            self.assertTrue(text.startswith(f'---\nname: {name}\n'))
            self.assertIn('agent-skills-exchange-dependencies: dependencies.json', text)

    def test_real_local_markdown_links(self):
        for path in ROOT.rglob('*.md'):
            for target in re.findall(r'(?<!!)\[[^\]]+\]\(([^)]+)\)', path.read_text()):
                if '://' in target or target.startswith('#'):
                    continue
                resolved = (path.parent / target.split('#', 1)[0]).resolve()
                with self.subTest(path=path, target=target):
                    self.assertTrue(resolved.is_relative_to(ROOT))
                    self.assertTrue(resolved.is_file())

    def test_no_private_payload_or_executable_workloads(self):
        for path in ROOT.rglob('*'):
            if path.is_file():
                self.assertNotIn(path.suffix, {'.save', '.log', '.html', '.xml', '.db'})
                self.assertFalse(path.is_symlink())
                if path.suffix in {'.md', '.json', '.yaml', '.yml'}:
                    self.assertNotRegex(path.read_text(), r"/(?:home|Users)/[A-Za-z0-9._-]+")
        self.assertFalse((ROOT / 'skills' / 'cannelloni' / 'scripts').exists())
        self.assertFalse((ROOT / 'skills' / 'android-aosp-ci' / 'scripts').exists())

    def test_mandatory_unqualified_host_contracts(self):
        for name, feature, expected in (
            ('cannelloni', 'can-over-ip', 'qualified-private-socketcan-lab'),
            ('android-aosp-ci', 'android-build', 'qualified-project-build-environment'),
            ('embedded-boot-profiling', 'boot-profiling', 'qualified-private-boot-measurement-lab'),
            ('imx-low-power-core', 'remoteproc-workflow', 'qualified-project-low-power-core-bsp'),
            ('mcu-low-power', 'sleep-wake-measurement', 'qualified-private-board-power-lab'),
            ('u-boot', 'boot-firmware-workflow', 'qualified-private-boot-firmware-lab'),
            ('bsp-screen-support', 'display-bringup', 'qualified-private-display-bsp-lab'),
            ('lmp-board-bringup', 'lmp-bringup', 'qualified-private-lmp-board-lab')):
            manifest = json.loads((ROOT / 'skills' / name / 'dependencies.json').read_text())
            host, = manifest['hosts']
            self.assertEqual(host['id'], expected)
            self.assertTrue(host['required'])
            self.assertEqual(host['applies_to'], [feature])
            self.assertEqual(host['support'], {'status': 'declared', 'evidence': []})
            self.assertEqual(manifest['network'], [])
            self.assertEqual(manifest['credentials'], [])
            for tool in manifest['software']:
                self.assertEqual(tool['applies_to'], [feature])
                self.assertEqual(tool['installation']['method'], 'preinstalled')
                self.assertTrue((ROOT / 'skills' / name / tool['installation']['instructions']).is_file())

    def test_can_transport_and_authority_limits_preserved(self):
        text = (ROOT / 'skills/cannelloni/SKILL.md').read_text()
        for boundary in ('does not guarantee delivery or ordering', 'head-of-line blocking',
                         'peer authentication or encryption', 'not a device acknowledgement',
                         'Never silently replay', 'Not an always-loaded Briar core',
                         'zero SocketCAN errors alone does not prove loss-free USB/IP'):
            self.assertIn(boundary, text)

    def test_aosp_source_and_runtime_gates_preserved(self):
        text = (ROOT / 'skills/android-aosp-ci/SKILL.md').read_text()
        for boundary in ('revision', 'retain project objects', 'memory profile',
                         'image-build and physical-board results', 'runtime-test',
                         'Never ship an unpinned or unregistered vendor binary'):
            self.assertIn(boundary, text)
        reference = (ROOT / 'skills/android-aosp-ci/reference.md').read_text()
        for boundary in ('set -u', 'Soong graph generation can OOM before Ninja',
                         'forward and reverse checks', 'not merely LXC/Binder presence',
                         'do not put recursive source-cache ownership scans'):
            self.assertIn(boundary, reference)

    def test_boot_profiling_full_reference_closure(self):
        skill = ROOT / 'skills/embedded-boot-profiling'
        text = (skill / 'SKILL.md').read_text()
        for boundary in ('at least three comparable boots', 'Check UART ownership',
                         'never remove signature verification', 'OP-TEE',
                         'Cold-power and OTA acceptance'):
            self.assertIn(boundary, text)
        report = (skill / 'references/report-template.md').read_text()
        self.assertIn('Reset to first intentional frame', report)
        self.assertIn('rollback/recovery proof', report)
        self.assertTrue((skill / 'agents/openai.yaml').is_file())

    def test_low_power_safety_and_private_evidence_boundary(self):
        text = (ROOT / 'skills/mcu-low-power/reference.md').read_text()
        for boundary in ('k_busy_wait()', 'TA(0x2)', 'CM_IRQ_WAKEUP_MASK',
                         'full POR', 'Do not promote FRDM UART success'):
            self.assertIn(boundary, text)
        self.assertNotIn('FRDM Gemba 2026-08-19', text)
        self.assertNotIn('eink_power_enter_snvs_in', text)
        notes = (ROOT / 'skills/imx-low-power-core/dependency-notes.md').read_text()
        self.assertIn('not standard functionality', notes)
        self.assertIn('operational feature is\nunavailable', notes)

    def test_boot_display_original_reference_and_gates(self):
        boot = ROOT / 'skills/u-boot'
        text = (boot / 'SKILL.md').read_text()
        for boundary in ('Never erase the environment', 'Avoid repeated `saveenv`',
                         'advance\n`LMP_BOOT_FIRMWARE_VERSION', 'Do not burn fuses/OTP'):
            self.assertIn(boundary, text)
        one_shot = (boot / 'references/one-shot-testing.md').read_text()
        self.assertIn('Never fall through to the normal', one_shot)
        self.assertIn('persist the clearing before loading', one_shot)
        handoff = ROOT / 'skills/bsp-screen-support/references/nxp-imx-display-handoff.md'
        self.assertIn('unchanged framebuffer can produce a perfectly black panel', handoff.read_text())
        self.assertIn('first\nnative atomic commit', handoff.read_text())
        panel = (handoff.parent / 'panel-profile.md').read_text()
        self.assertIn('Initialization sequence source and revision', panel)
        self.assertNotIn('Active Screen mounting', panel)
        self.assertNotIn('target: 2796', panel)

    def test_lmp_boundary_and_family_methods(self):
        skill = ROOT / 'skills/lmp-board-bringup'
        self.assertEqual(len(list(skill.glob('*.md'))), 8)
        self.assertFalse((skill / '.skillspector-baseline.yaml').exists())
        for path in skill.glob('*.md'):
            text = path.read_text()
            for value in ('StrictHostKeyChecking=no', 'resolve-secret.sh', 'sudo -S', 'pkill -9 uuu'):
                self.assertNotIn(value, text, str(path))
        m93 = (skill / 'imx93-uuu-fastboot.md').read_text()
        for boundary in ('two phases', 'UCmd:', 'device 255', '4096',
                         'Never disable host-key verification', 'Blanking the boot area is destructive'):
            self.assertIn(boundary, m93)
        m95 = (skill / 'imx95-pitfalls.md').read_text()
        for boundary in ('0x300', 'AHAB', 'Never weaken the', 'LIBGCC_LOCATE_CFLAGS',
                         'TMPDIR has changed location', 'disposable private keys'):
            self.assertIn(boundary, m95)

    def test_partial_embedded_owner_preserves_controls(self):
        skill = ROOT / 'skills/embedded-engineer'
        self.assertEqual(len(list(skill.glob('*.md'))), 24)
        self.assertFalse((skill / '.skillspector-baseline.yaml').exists())
        for path in skill.glob('*.md'):
            self.assertNotRegex(path.read_text(), r"/(?:home|Users)/[A-Za-z0-9._-]+")
        router = (skill / 'SKILL.md').read_text()
        self.assertIn('never the operator workstation', router)
        self.assertIn('finite write/erase endurance', router)
        self.assertIn('two MCQs before burn', router)
        self.assertIn('supported older-firmware', router)
        ci = (skill / 'foundries-ci.md').read_text()
        for boundary in ('non-bypassable status', 'Record\nthe manifest SHA',
                         'Never\nhide, filter, relabel', 'Never run a second instance',
                         'actual board\'s verified rollback/recovery contract'):
            self.assertIn(boundary, ci)
        endurance = (skill / 'flash-endurance.md').read_text()
        self.assertIn('zero writes for RAM-only operational/session state', endurance)
        self.assertIn('flash endurance is not a bypass', endurance)
        host, = json.loads((skill / 'dependencies.json').read_text())['hosts']
        self.assertTrue(host['required'])
        self.assertEqual(host['support']['status'], 'declared')

    def test_embedded_final_documents_preserve_methods(self):
        skill = ROOT / 'skills/embedded-engineer'
        update = (skill / 'firmware-update-validation.md').read_text()
        hardware = (skill / 'hardware-doc-reading.md').read_text()
        ci = (skill / 'github-ci.md').read_text()
        reference = (skill / 'reference.md').read_text()
        for value in ('stack-safety.md', 'manifest', 'rollback'):
            self.assertTrue(value in update, value)
        for value in ('back-power', 'VIH/VIL', 'physical idle', 'abs-max'):
            self.assertTrue(value in hardware, value)
        for value in ('immutable release SHA', 'required branch statuses',
                      'Do not define both', 'one bounded observation',
                      'separately authorised publication', 'KillMode=control-group'):
            self.assertTrue(value in ci, value)
        self.assertNotRegex(ci, r"/(?:home|Users)/[A-Za-z0-9._-]+")
        for value in ('no universal', 'Shared open-drain INT nets',
                      'binding rating', 'shipping/product defaults',
                      'not every unrelated test'):
            self.assertTrue(value in reference, value)
        self.assertNotRegex(reference, r"/(?:home|Users)/[A-Za-z0-9._-]+")

    def test_embedded_reference_methods_and_private_binding_removal(self):
        skill = ROOT / 'skills/embedded-engineer'
        remote = (skill / 'remote-debugging.md').read_text()
        for boundary in ('nRESET only, not', 'ganged hub can reset others',
                         'Mere USB presence', 'counters are\n  not interchangeable'):
            self.assertIn(boundary, remote)
        for private in ('uhubctl -f -e -l',):
            self.assertNotIn(private, remote)
        stack = (skill / 'stack-safety.md').read_text()
        for boundary in ('Never turn off guards', 'release blocker',
                         'Fill-pattern measurements', 'workqueue stack',
                         'Protect secrets in stack/memory dumps'):
            self.assertIn(boundary, stack)
        memory = (skill / 'resource-usage-analysis.md').read_text()
        self.assertIn('do not add them twice', memory)
        self.assertIn('Do not reset counters, erase storage or allocate to exhaustion', memory)
        provenance = (skill / 'rootfs-provenance.md').read_text()
        self.assertIn('do **not** prove why a package entered the rootfs', provenance)
        self.assertIn('Generate SPDX/CycloneDX from the completed image/package manifest', provenance)
        rtt = (skill / 'retained-rtt-capacity-proof.md').read_text()
        self.assertIn('valid ID with invalid descriptors', rtt)
        self.assertIn('not transferable', rtt)
        session = (skill / 'session-tuning.md').read_text()
        self.assertIn('does not authorise autonomous retrospectives', session)

    def test_embedded_ladders_keep_matrix_and_production_boundaries(self):
        skill = ROOT / 'skills/embedded-engineer'
        for name in ('development-speed-ladder.md', 'ci-release-proof-ladder.md', 'layer-adoption-gate.md'):
            text = (skill / name).read_text()
            self.assertNotRegex(text, r"/(?:home|Users)/[A-Za-z0-9._-]+")
        speed = (skill / 'development-speed-ladder.md').read_text()
        self.assertIn('containers, recipe/dependency builds and setscene are not exceptions', speed)
        self.assertIn('never use it as final BSP proof', speed)
        self.assertIn('not a request for autonomous', speed)
        release = (skill / 'ci-release-proof-ladder.md').read_text()
        self.assertIn('Candidate code cannot shrink its own gate', release)
        self.assertIn('two-MCQ P0 fuse rule', release)
        self.assertIn('wrong-key/tampered/rollback rejection', release)
        self.assertIn('[canonical container-CI method](container-ci-bootstrap-and-runner-discovery.md)', release)
        self.assertNotIn('Missing `Scrt1.o`', release)
        canonical = (skill / 'container-ci-bootstrap-and-runner-discovery.md').read_text()
        self.assertIn('Missing `Scrt1.o`', canonical)
        layer = (skill / 'layer-adoption-gate.md').read_text()
        self.assertIn('candidate change must not be able to weaken its own comparison matrix', layer)
        self.assertIn('parse-only,', layer)
        self.assertIn('Do not add a redundant\nprovider layer or set `BB_DANGLINGAPPENDS_WARNONLY` to make the parse green.', layer)


if __name__ == '__main__':
    unittest.main()
