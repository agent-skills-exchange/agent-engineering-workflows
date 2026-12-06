"""Source contracts only, not real SDK, engine, signing or store validation."""
from pathlib import Path
import json
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / 'skills'


class SdkGodotRelease(unittest.TestCase):
    def test_sdk_lifecycle_and_mcp_contracts_retained(self):
        text = '\n'.join(p.read_text() for p in (SKILLS / 'cursor-sdk').glob('*.md'))
        for boundary in ('wait()', 'Dispose every agent', 'CursorAgentError',
                         'replace creation-time servers', 'not persisted',
                         'approved_model_id', 'approvedModelId', 'not executed',
                         'no autonomous polling', 'not safe production logging'):
            self.assertTrue(boundary in text, boundary)

    def test_sdk_does_not_make_suppression_or_secret_entry_a_default(self):
        text = '\n'.join(p.read_text() for p in (SKILLS / 'cursor-sdk').glob('*.md'))
        self.assertFalse('skipReviewerRequest: true' in text)
        self.assertFalse('export CURSOR_API_KEY=' in text)
        self.assertFalse('is the current general default' in text)
        for boundary in ('Preserve required independent review', 'never drop mandatory',
                         'not authority', 'qualified private secret owner'):
            self.assertTrue(boundary in text, boundary)

    def test_godot_native_packaging_and_numeric_lessons_retained(self):
        text = '\n'.join(p.read_text() for p in (SKILLS / 'godot').rglob('*.md'))
        for boundary in ('compatibility_minimum', '[dependencies]', 'extension_list.cfg',
                         'template_release', 'minf', 'is_equal_approx', 'EGL_BAD_MATCH',
                         'does not prove a Godot EGL context', 'finger events',
                         'not revalidated against current upstream', 'Godot3/FRT'):
            self.assertTrue(boundary in text, boundary)

    def test_godot_ui_parity_and_licences_retained_without_private_projects(self):
        text = '\n'.join(p.read_text() for p in (SKILLS / 'godot').rglob('*.md'))
        for boundary in ('real-touch action trace', 'same commit', 'CanvasTexture',
                         'corresponding-source route', 'one obvious main scene',
                         'exact version'):
            self.assertTrue(boundary in text, boundary)
        self.assertNotRegex(text, r"/(?:home|Users)/[A-Za-z0-9._-]+")

    def test_store_release_keeps_real_signing_distribution_gates(self):
        text = (SKILLS / 'mobile-app-release/SKILL.md').read_text()
        for boundary in ('CFBundleVersion', 'versionCode', 'App Store Connect',
                         'Play App Signing', 'upload key', 'write-only',
                         'does not itself establish publication authority',
                         'never infer permission', 'do not infer a review waiver',
                         'exact final artifact config'):
            self.assertTrue(boundary in text, boundary)
        self.assertNotRegex(text, r"/(?:home|Users)/[A-Za-z0-9._-]+")

    def test_declared_dependencies_remain_unqualified_and_conditional(self):
        for name in ('cursor-sdk', 'godot', 'mobile-app-release'):
            manifest = json.loads((SKILLS / name / 'dependencies.json').read_text())
            self.assertEqual(manifest['platforms'][0]['support']['status'], 'declared')
            self.assertEqual(manifest['credentials'], [])
            self.assertEqual(manifest['network'], [])
            self.assertTrue((SKILLS / name / 'dependency-notes.md').is_file())
        sdk = json.loads((SKILLS / 'cursor-sdk/dependencies.json').read_text())
        self.assertTrue(all(not tool['required'] for tool in sdk['software']))
        engine = json.loads((SKILLS / 'godot/dependencies.json').read_text())
        self.assertEqual([p['id'] for p in engine['software'] if p['required']], ['godot'])
