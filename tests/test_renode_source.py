# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline source/model checks. These do not launch or qualify Renode firmware."""
import io
from pathlib import Path
import re
import runpy
import struct
import types
import unittest
from unittest.mock import Mock, patch


SKILL = Path(__file__).resolve().parents[1] / 'skills/renode'


class Model:
    """Run PythonPeripheral request logic with no CLR, host files or hardware."""

    def __init__(self, filename, shared_sys=None, name='sensor0'):
        self.request = types.SimpleNamespace(IsInit=True, IsWrite=False,
                                             IsRead=False, Offset=0, Value=0)
        self.sys = shared_sys if shared_sys is not None else types.ModuleType('sys')
        self.nvic = types.SimpleNamespace(OnGPIO=Mock())
        machine = {'sysbus.nvic0': self.nvic, 'nvic0': self.nvic}
        enumerator = types.SimpleNamespace(Current=machine, MoveNext=lambda: True)
        emu = types.SimpleNamespace(
            Machines=types.SimpleNamespace(GetEnumerator=lambda: enumerator),
            TryGetMachineName=lambda machine: (True, name))
        core = types.ModuleType('Antmicro.Renode.Core')
        core.EmulationManager = types.SimpleNamespace(
            Instance=types.SimpleNamespace(CurrentEmulation=emu))
        parent = types.ModuleType('Antmicro.Renode')
        parent.Core = core
        top = types.ModuleType('Antmicro')
        top.Renode = parent
        self.modules = {'sys': self.sys, 'Antmicro': top,
                        'Antmicro.Renode': parent, 'Antmicro.Renode.Core': core}
        self.namespace = {'request': self.request, 'machine': machine,
                          'open': Mock(side_effect=lambda *a, **k: io.StringIO())}
        self.code = compile((SKILL / 'scripts/pydev' / filename).read_text(), filename, 'exec')
        self.execute()

    def execute(self):
        with patch.dict('sys.modules', self.modules):
            exec(self.code, self.namespace)

    def write(self, offset, value):
        self.request.IsInit = False
        self.request.IsWrite = True
        self.request.IsRead = False
        self.request.Offset = offset
        self.request.Value = value
        self.execute()

    def read(self, offset):
        self.request.IsInit = False
        self.request.IsWrite = False
        self.request.IsRead = True
        self.request.Offset = offset
        self.request.Value = 0
        self.execute()
        return self.request.Value


class RenodeSource(unittest.TestCase):
    def test_all_bundled_python_sources_parse_without_executing_them(self):
        paths = list((SKILL / 'scripts').rglob('*.py'))
        self.assertEqual(len(paths), 25)
        for path in paths:
            with self.subTest(path=path.name):
                compile(path.read_text(), str(path), 'exec')

    def test_repl_model_sources_exist_or_are_explicit_external_resources(self):
        external = {'scripts/pydev/flipflop.py'}
        observed_external = set()
        for path in (SKILL / 'platforms').glob('*.repl'):
            for name in re.findall(r'filename:\s*"([^"]+)"', path.read_text()):
                if name in external:
                    observed_external.add(name)
                else:
                    self.assertTrue((SKILL / name).is_file(), name)
        self.assertEqual(observed_external, external)
        notes = (SKILL / 'dependency-notes.md').read_text()
        self.assertTrue('explicit\nexternal dependency' in notes)
        self.assertFalse((SKILL / 'scripts/pydev/flipflop.py').exists())

    def test_generic_robot_templates_require_actual_image_parameters(self):
        paths = list((SKILL / 'platforms').glob('*.robot'))
        self.assertEqual(len(paths), 3)
        for path in paths:
            text = path.read_text()
            for variable in ('REPL', 'ELF', 'VTOR', 'SP', 'PC'):
                self.assertTrue('${' + variable + '}' in text, variable)
            self.assertFalse('/home/' in text)
            self.assertNotRegex(text, r"/(?:data_[A-Za-z0-9_]+|home)/")
            self.assertFalse('AddHook' in text)
            self.assertFalse('WriteDoubleWord' in text)
        self.assertFalse((SKILL / 'tests').exists())

    def test_anatop_pfd_stability_toggles_on_updates(self):
        model = Model('rt118x_anatop.py')
        self.assertEqual(model.read(0x4030) & 0x40404040, 0)
        model.write(0x4020, 0)
        self.assertEqual(model.read(0x4030) & 0x40404040, 0x40404040)
        model.write(0x4020, 0)
        self.assertEqual(model.read(0x4030) & 0x40404040, 0)
        self.assertEqual(model.read(0x4320), 0x40000000)

    def test_ccm_frequency_is_synthetic_and_other_registers_store(self):
        model = Model('rt118x_ccm.py')
        self.assertEqual(model.read(0x4440), 24000000)
        model.write(0x20, 0x1234)
        self.assertEqual(model.read(0x20), 0x1234)

    def test_flexcan_acknowledgements_are_modelled_not_transport(self):
        model = Model('rt118x_flexcan.py')
        self.assertTrue(model.read(0) & (1 << 20))
        model.write(0, 1 << 30)
        value = model.read(0)
        self.assertFalse(value & (1 << 20))
        self.assertTrue(value & (1 << 24))
        model.write(0, (1 << 31) | (1 << 25))
        value = model.read(0)
        self.assertTrue(value & (1 << 20))
        self.assertFalse(value & (1 << 25))

    def test_s3mu_reply_is_a_fixed_status_stub_not_enclave_crypto(self):
        model = Model('rt118x_s3mu.py')
        model.write(0x200, 0x00C50006)
        self.assertEqual(model.read(0x280), 0xE1C50306)
        self.assertEqual(model.read(0x284), 0xD6)
        model.write(0x200, 0x00100006)
        self.assertEqual(model.read(0x280), 0xE1100206)

    def test_gpc_reset_retention_is_an_explicit_existing_limit(self):
        model = Model('rt118x_gpc.py')
        model.write(0x10, 7)
        model.request.IsInit = True
        model.request.IsWrite = False
        model.request.IsRead = False
        model.execute()
        self.assertEqual(model.read(0x10), 7)

    def test_trng_is_repeatable_and_not_secure_entropy(self):
        first = Model('mcxw23_trng.py')
        second = Model('mcxw23_trng.py')
        a = [first.read(0x40) for _ in range(3)]
        b = [second.read(0x40) for _ in range(3)]
        self.assertEqual(a, b)
        self.assertEqual(a[0], (0xA5A5A5A5 ^ 0x9E3779B9) & 0xFFFFFFFF)

    def test_syscon_set_clear_aliases(self):
        for filename in ('mcxn947_syscon.py', 'mcxw23_syscon.py'):
            with self.subTest(filename=filename):
                model = Model(filename)
                model.write(0x120, 0xF)
                self.assertEqual(model.read(0x100), 0xF)
                model.write(0x140, 0x5)
                self.assertEqual(model.read(0x100), 0xA)
                model.write(0x220, 0x3)
                model.write(0x240, 0x1)
                self.assertEqual(model.read(0x200), 2)

    def test_pmc_and_radio_report_synthetic_ready_states(self):
        pmc = Model('mcxw23_pmc.py')
        pmc.write(0xC0, 0x1)
        self.assertEqual(pmc.read(0xB8), 1)
        pmc.write(0xC8, 0x1)
        self.assertEqual(pmc.read(0xB8), 0)
        self.assertEqual(pmc.read(0x4), 2 << 20)
        radio = Model('mcxw23_radio.py')
        radio.write(8, 3)
        self.assertEqual((radio.read(8) >> 4) & 0x7F, 0x23)
        self.assertEqual(radio.read(0x14), 1)
        self.assertEqual(radio.read(0x14), 2)
        self.assertEqual(Model('mcxw23_radio_phy.py').read(0x40), 1)
        self.assertEqual(Model('mcxw23_radio_phy_done.py').read(0), 1)

    def test_auxiliary_register_ready_and_config_paths(self):
        lpf = Model('mcxn947_lpflexcomm.py')
        lpf.write(0xF8, 2)
        self.assertEqual(lpf.read(0xF8), 0x12)
        spc = Model('mcxn947_spc.py')
        spc.write(0x40, 1)
        self.assertEqual(spc.read(0x40), 0x80000001)
        self.assertEqual(Model('mcxw23_anactrl.py').read(0x14), 1)
        scg = Model('mcxn947_scg.py')
        scg.write(0x14, 0x03000000)
        self.assertEqual(scg.read(0x10) & 0x0F000000, 0x03000000)
        self.assertEqual(Model('rt118x_xcache.py').read(0), 0)

    def test_gpio_identification_chain_is_shared_emulation_state(self):
        shared = types.ModuleType('sys')
        controller = Model('mcxn947_gpio0.py', shared, name='controller')
        controller.write(0x44, 1 << 29)
        self.assertEqual(shared._renode_ident_in['sensor0'], 1)
        sensor = Model('mcxw23_lpc_gpio.py', shared, name='sensor0')
        self.assertEqual(sensor.read(0x2100), 1 << 21)
        sensor.write(0x2200, 1 << 18)
        self.assertEqual(shared._renode_ident_in['sensor1'], 1)
        controller.write(0x48, 1 << 29)
        self.assertEqual(sensor.read(0x2100), 0)

    def test_i2c_repeated_start_and_unknown_address_nack(self):
        model = Model('mcxw23_flexcomm_i2c.py')
        model.write(0x828, 0x46 << 1)
        model.write(0x820, 2)
        self.assertEqual((model.read(0x804) >> 1) & 7, 2)
        model.write(0x828, 1)
        model.write(0x820, 1)
        model.write(0x828, (0x46 << 1) | 1)
        model.write(0x820, 2)
        self.assertEqual(model.read(0x828), 0x50)
        model.write(0x828, 0x60 << 1)
        model.write(0x820, 2)
        self.assertEqual((model.read(0x804) >> 1) & 7, 3)
        model.write(0x80C, 1)
        self.assertEqual(model.nvic.OnGPIO.call_args.args, (15, False))

    def test_spi_word_framing_has_independent_expected_source_bytes(self):
        model = Model('mcxw23_flexcomm_spi.py')
        transfer = model.namespace['_spi_byte']
        for byte in (0x41, 0, 0, 1):
            self.assertEqual(transfer(byte), 0)
        # Literal register-source bytes, not a physical-wire fixture or own encoder.
        self.assertEqual([transfer(0) for _ in range(4)], [0x4E, 0x41, 0x43, 0x54])
        for byte in (0x61, 0x09, 0x00, 1, 0x12, 0x34, 0x56, 0x78):
            transfer(byte)
        self.assertEqual(model.namespace['tcan'][0x900], 0x12345678)
        self.assertEqual(model.namespace['fc_spi']['phase'], 0)

    def test_tcan_txbar_extracts_fd_payload_without_any_real_can_io(self):
        model = Model('mcxw23_flexcomm_spi.py')
        registers = model.namespace['tcan']
        registers[0x10C0] = 0x100
        registers[0x8100] = 0x123 << 18
        registers[0x8104] = (9 << 16) | (1 << 21) | (1 << 20)
        registers[0x8108] = 0x04030201
        registers[0x810C] = 0x08070605
        registers[0x8110] = 0x0C0B0A09
        sender = Mock()
        model.namespace['_send_can'] = sender
        model.namespace['_emit_txbar'](1)
        sender.assert_called_once_with(0x123, list(range(1, 13)), 0, 0, 1, 1)
        self.assertEqual(registers[0x10D8], 1)

    def test_vtor_helper_uses_largest_load_segment_heuristic(self):
        helper = runpy.run_path(str(SKILL / 'scripts/find-vtor.py'))
        data = bytearray(0x180)
        struct.pack_into('<I', data, 24, 0x14001001)
        struct.pack_into('<I', data, 28, 0x34)
        struct.pack_into('<HH', data, 42, 32, 2)
        struct.pack_into('<IIIIIIII', data, 0x34, 1, 0x100, 0x14000000, 0, 16, 16, 5, 4)
        struct.pack_into('<IIIIIIII', data, 0x54, 1, 0x120, 0x20000000, 0, 32, 32, 6, 4)
        base, segment, entry = helper['load_flash_segment'](bytes(data))
        self.assertEqual((base, len(segment), entry), (0x20000000, 32, 0x14001001))
        self.assertTrue(helper['ram_ok'](0x38001000))
        self.assertFalse(helper['ram_ok'](0x38001001))
        self.assertFalse(helper['ram_ok'](0x14000000))

    def test_private_hooks_results_and_identifiers_are_not_public_payload(self):
        for path in SKILL.rglob('*'):
            if not path.is_file():
                continue
            text = path.read_text()
            self.assertNotRegex(text, r"/(?:home|Users)/[A-Za-z0-9._-]+")
        for filename in ('hci_nbu_loopback.py', 'tcan_hci_loopback.py', 'phy_fifo_skip.py'):
            self.assertFalse((SKILL / 'scripts' / filename).exists())
        notes = ' '.join((SKILL / 'dependency-notes.md').read_text().split())
        for boundary in ('deterministic arithmetic sequence', 'first emulated machine',
                         'not unmodified execution', 'runtime support claim',
                         'does not fully validate ELF identity', 'not a device-security'):
            self.assertTrue(boundary in notes, boundary)


if __name__ == '__main__':
    unittest.main()
