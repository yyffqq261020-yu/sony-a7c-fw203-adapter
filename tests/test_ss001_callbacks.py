"""SS-001 research regression: internal module instructions, zero external API stubs.

Requires local official-image extracts. Missing private firmware inputs skip this
research suite; the production adapter has no Unicorn/ELF dependency.
"""

from pathlib import Path
import sys
import unittest

from unicorn import UcError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "research"))
from ss001_callback_probe import (BASE, OLD, PORTED, LIB_REL, CallbackProbe,
                                  candidate_bytes, official_facts, wait_handoff, audio_resolver_handoff)


class SS001Callbacks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        required = [OLD, PORTED] + [ROOT / f"firmware{version}" / LIB_REL for version in (200, 203)]
        if not all(path.is_file() for path in required):
            raise unittest.SkipTest("SS-001 research requires private local official-image extracts and original broken output")
        cls.old, cls.ported = OLD.read_bytes(), PORTED.read_bytes()
        cls.candidate, cls.edits = candidate_bytes(cls.ported)
        cls.base_only, _ = candidate_bytes(cls.ported, base_only=True)
        cls.six_site, _ = candidate_bytes(cls.ported, audio_got=False)

    def test_candidate_offsets_are_paired_with_actual_official_elf_metadata(self):
        self.assertEqual(official_facts(200)["relocation"]["index"], 1347)
        self.assertEqual(official_facts(203)["relocation"]["index"], 1354)
        self.assertEqual([edit["offset"] - 68 for edit in self.edits],
                         [0x25C, 0x40C, 0x410, 0x414, 0x418, 0x18CC,
                          0x11C8, 0x11CC, 0x1E1C, 0x1E20, 0x1E24, 0x1E28, 0x1E38, 0x1E3C])

    def test_actual_base_helper_exposes_ported_negative_rva_regression(self):
        for bias in (0, 0x10000, -0x10000):
            for label, data, version, error in [("stock", self.old, 200, 0),
                                                 ("broken", self.ported, 203, -0x5A4C),
                                                 ("candidate", self.candidate, 203, 0)]:
                with self.subTest(case=label, bias=bias):
                    probe = CallbackProbe(data, version, bias)
                    self.assertEqual(probe.call(0x250), probe.library + error)

    def test_readable_wrong_base_causes_first_and_second_hook_install_failure(self):
        for bias in (0, 0x10000):
            probe = CallbackProbe(self.ported, 203, bias)
            for attempt in (1, 2):
                with self.subTest(bias=bias, attempt=attempt):
                    self.assertEqual(probe.call(0x398), 0xFFFFFFFF)
                    self.assertEqual(probe.read(probe.event_slot), probe.original)
                    self.assertEqual(probe.read(probe.state + 0xCC), 0)
                    self.assertEqual(probe.read(probe.state + 0xA0), 0)

    def test_unmapped_wrong_base_fault_is_an_environment_dependency(self):
        broken = CallbackProbe(self.ported, 203, readable_wrong_base=False)
        with self.assertRaises(UcError):
            broken.call(0x398)
        candidate = CallbackProbe(self.candidate, 203, readable_wrong_base=False)
        self.assertEqual(candidate.call(0x398), 0)

    def test_base_only_patch_overwrites_wrong_slot_and_falsely_reports_success(self):
        for bias in (0, 0x10000):
            with self.subTest(bias=bias):
                probe = CallbackProbe(self.base_only, 203, bias)
                self.assertEqual(probe.call(0x398), 0)
                self.assertEqual(probe.read(probe.state + 0xCC), 1)
                self.assertEqual(probe.read(probe.event_slot), probe.original)
                self.assertEqual(probe.read(probe.stale_slot), probe.wrapper)
                self.assertEqual(probe.read(probe.state + 0xA0), 0x12345679)

    def test_corrected_hook_install_repeat_and_unhook_without_external_calls(self):
        for bias in (0, 0x10000):
            for name, data, version in [("stock", self.old, 200), ("candidate", self.candidate, 203)]:
                for unresolved in (False, True):
                    with self.subTest(case=name, bias=bias, unresolved_plt=unresolved):
                        probe = CallbackProbe(data, version, bias, unresolved_plt=unresolved)
                        original = probe.original
                        expected_saved = probe.library + probe.facts["push"] if unresolved else original
                        for attempt in (1, 2):
                            self.assertEqual(probe.call(0x398), 0)
                            self.assertEqual(probe.read(probe.event_slot), probe.wrapper)
                            self.assertEqual(probe.read(probe.state + 0x94), probe.event_slot)
                            self.assertEqual(probe.read(probe.state + 0xA0), expected_saved)
                            self.assertEqual(probe.read(probe.state + 0xCC), 1)
                        # attached/UI state is zero: cleanup executes only the
                        # internal event-hook restoration and early return.
                        probe.call(0x69C)
                        self.assertEqual(probe.read(probe.event_slot), expected_saved)
                        self.assertEqual(probe.read(probe.state + 0xCC), 0)
                        if version == 203:
                            self.assertEqual(probe.read(probe.stale_slot), 0x12345679)

    def test_candidate_event_hook_preserves_other_slot_owner_on_cleanup(self):
        """Exercise hook ordering; no third-party callback is executed."""
        for bias in (0, 0x10000):
            with self.subTest(bias=bias, order="preexisting"):
                probe = CallbackProbe(self.candidate, 203, bias)
                prior = probe.library + probe.facts["push"] + 4
                probe.write(probe.event_slot, prior)
                self.assertEqual(probe.call(0x398), 0)
                self.assertEqual(probe.read(probe.state + 0xA0), prior)
                probe.call(0x69C)
                self.assertEqual(probe.read(probe.event_slot), prior)
            with self.subTest(bias=bias, order="later"):
                probe = CallbackProbe(self.candidate, 203, bias)
                self.assertEqual(probe.call(0x398), 0)
                later = 0x77771111  # Controlled marker, not an executable callback.
                probe.write(probe.event_slot, later)
                probe.call(0x69C)
                self.assertEqual(probe.read(probe.event_slot), later)
                self.assertEqual(probe.read(probe.state + 0xCC), 0)

    def test_lifecycle_actual_prefix_distinguishes_incomplete_retry_from_reuse(self):
        for name, data, version in [("stock", self.old, 200), ("broken", self.ported, 203),
                                     ("candidate", self.candidate, 203)]:
            with self.subTest(case=name):
                incomplete = CallbackProbe(data, version)
                first = incomplete.lifecycle_prefix(initialized=False)
                self.assertTrue(first["initialization_branch"])
                self.assertFalse(first["reuse_branch"])
                # Same BSS after stopping early: magic exists, but attached/layer
                # do not. The next selector invocation must reinitialize.
                retry = incomplete.lifecycle_prefix(initialized=False)
                self.assertTrue(retry["initialization_branch"])
                self.assertFalse(retry["reuse_branch"])
                initialized = CallbackProbe(data, version)
                repeat = initialized.lifecycle_prefix(initialized=True)
                self.assertFalse(repeat["initialization_branch"])
                self.assertTrue(repeat["reuse_branch"])

    def test_actual_arm_plt_exposes_wrong_dlopen_fallback_and_corrects_it(self):
        old = wait_handoff(self.old, 200)
        broken = wait_handoff(self.ported, 203)
        candidate = wait_handoff(self.candidate, 203)
        self.assertEqual(old["arm_plt_trace"], ["0x9118", "0x911c", "0x9120"])
        self.assertEqual(old["handoff"]["symbol"], "osal_wai_sem_tmo")
        self.assertEqual(broken["arm_plt_trace"], ["0x9118", "0x911c"])
        self.assertEqual(broken["handoff"]["symbol"], "dlopen")
        self.assertEqual(broken["got"]["dlopen"], "0x151dc")
        self.assertEqual(candidate["arm_plt_trace"], ["0x8fe8", "0x8fec", "0x8ff0"])
        self.assertEqual(candidate["handoff"]["symbol"], "osal_wai_sem_tmo")
        self.assertEqual(candidate["got"]["osal_wai_sem_tmo"], "0x15180")
        for result in (old, broken, candidate):
            self.assertEqual(result["handoff"]["args"], result["input_args"])
            self.assertIs(result["handoff"]["thumb_mode"], False)
            self.assertEqual(result["external_function_instructions_executed"], 0)

    def test_resolved_original_skips_fallback_and_preserves_wait_arguments(self):
        for data, firmware in [(self.old, 200), (self.ported, 203), (self.candidate, 203)]:
            result = wait_handoff(data, firmware, saved_original=True)
            self.assertEqual(result["handoff"]["symbol"], "osal_wai_sem_tmo")
            self.assertEqual(result["arm_plt_trace"], [])
            self.assertEqual(result["handoff"]["args"], result["input_args"])

    def test_candidate_adds_no_internal_retry_or_delay_to_event_installer(self):
        for unresolved in (False, True):
            old = CallbackProbe(self.old, 200, unresolved_plt=unresolved)
            candidate = CallbackProbe(self.candidate, 203, unresolved_plt=unresolved)
            for attempt in (1, 2):
                counts = []
                for probe in (old, candidate):
                    probe.observed.clear()
                    self.assertEqual(probe.call(0x398), 0)
                    counts.append(len(probe.observed))
                self.assertEqual(counts[0], counts[1])

    def test_audio_resolver_records_actual_wrong_slot_reads_before_fourteen_site_fix(self):
        for bias in (0, 0x10000):
            for data in (self.ported, self.six_site):
                with self.subTest(bias=bias):
                    result = audio_resolver_handoff(data, 203, bias)
                    self.assertEqual(result["outcome"], "dlsym-slot-rejected")
                    self.assertEqual(result["send_slot_rva"], "0x13d0264")
                    self.assertEqual(result["wait_slot_rva"], "0x13d0e04")
                    self.assertEqual([entry["rva"] for entry in result["actual_got_memory_reads"]], ["0x13d08d4"])
                    self.assertEqual(result["external_api_instructions_executed"], 0)

    def test_audio_resolver_fourteen_site_candidate_reads_exact_target_slot(self):
        for bias in (0, 0x10000):
            for data, firmware, slots in [(self.old, 200, ("0x13d0264", "0x13d0e04", "0x13d08d4")),
                                           (self.candidate, 203, ("0x13d405c", "0x13d4c0c", "0x13d46d4"))]:
                with self.subTest(bias=bias, firmware=firmware):
                    result = audio_resolver_handoff(data, firmware, bias)
                    self.assertEqual(result["outcome"], "before-first-dlsym")
                    self.assertEqual(result["send_slot_rva"], slots[0])
                    self.assertEqual(result["wait_slot_rva"], slots[1])
                    self.assertEqual([entry["rva"] for entry in result["actual_got_memory_reads"]], [slots[2]])
                    self.assertEqual(result["selected_dlsym"], result["expected_dlsym"])
                    self.assertEqual(result["external_api_instructions_executed"], 0)


if __name__ == "__main__":
    unittest.main()
