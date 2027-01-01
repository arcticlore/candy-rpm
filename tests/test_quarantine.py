"""Карантин: пакет, падающий подряд на одной версии, не шлём каждую ночь.

История bb: пять упавших сборок подряд с 14 по 27 декабря, и ни одного
сигнала — в логе волны это была одна строка. Карантин решает обе
стороны задачи: перестаёт жечь сборщики и делает проблему видимой.
"""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "bin"))

import importlib.util
spec = importlib.util.spec_from_file_location(
    "coprase_status", os.path.join(ROOT, "bin", "coprase-status.py"))
cs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cs)


def h(*rows):
    """История COPR: новейшая сборка первой. (state, version, ts)."""
    return [(s, v, 0) for s, v in rows]


class TestConsecutiveFailures(unittest.TestCase):
    def test_counts_only_current_version(self):
        entry = h(("failed", "1.3-1"), ("failed", "1.3-1"),
                  ("succeeded", "1.2-1"))
        self.assertEqual(cs.consecutive_failures(entry, "1.3"), 2)

    def test_stops_at_other_version(self):
        entry = h(("failed", "1.3-1"), ("failed", "1.2-1"), ("failed", "1.2-1"))
        self.assertEqual(cs.consecutive_failures(entry, "1.3"), 1)

    def test_success_resets(self):
        entry = h(("succeeded", "1.3-1"), ("failed", "1.3-1"))
        self.assertEqual(cs.consecutive_failures(entry, "1.3"), 0)

    def test_running_build_is_not_a_failure(self):
        entry = h(("running", "1.3-1"), ("failed", "1.3-1"))
        self.assertEqual(cs.consecutive_failures(entry, "1.3"), 0)

    def test_no_history(self):
        self.assertEqual(cs.consecutive_failures([], "1.3"), 0)

    def test_version_without_release_tag(self):
        entry = h(("failed", "1.3"), ("failed", "1.3"))
        self.assertEqual(cs.consecutive_failures(entry, "1.3"), 2)


class TestQuarantine(unittest.TestCase):
    def test_bb_case_five_failures(self):
        """Реальная история bb: пять падений подряд на 1.3rc1."""
        entry = h(*[("failed", "1.3rc1-1")] * 5)
        self.assertTrue(cs.is_quarantined(entry, "1.3rc1", threshold=3))

    def test_fixed_recipe_lifts_quarantine(self):
        """Починили рецепт — пакет обязан получить новую попытку.

        tailspin и rmpc чинились правкой генератора без смены версии.
        Если бы карантин смотрел только на версию, он держал бы их до
        следующего релиза апстрима.
        """
        entry = [("failed", "7.0.0-1", 1000)] * 5
        orig = cs.recipe_touched_after
        try:
            cs.recipe_touched_after = lambda name, ts: True   # рецепт правили
            self.assertFalse(
                cs.is_quarantined(entry, "7.0.0", threshold=3, name="tailspin"))
            cs.recipe_touched_after = lambda name, ts: False  # рецепт не трогали
            self.assertTrue(
                cs.is_quarantined(entry, "7.0.0", threshold=3, name="tailspin"))
        finally:
            cs.recipe_touched_after = orig

    def test_recipe_check_fails_open(self):
        """Не смогли определить — не блокируем."""
        self.assertTrue(cs.recipe_touched_after("нет-такого-пакета", 0))

    def test_two_failures_not_yet(self):
        entry = h(("failed", "1.3-1"), ("failed", "1.3-1"))
        self.assertFalse(cs.is_quarantined(entry, "1.3", threshold=3))

    def test_new_upstream_version_lifts_quarantine(self):
        """Карантин обязан сниматься сам: иначе пакет залипнет навсегда."""
        entry = h(*[("failed", "1.3rc1-1")] * 5)
        self.assertFalse(cs.is_quarantined(entry, "1.4", threshold=3))

    def test_threshold_zero_disables(self):
        entry = h(*[("failed", "1.3-1")] * 9)
        self.assertFalse(cs.is_quarantined(entry, "1.3", threshold=0))


class TestSubmitCandidatesRespectQuarantine(unittest.TestCase):
    def setUp(self):
        self._prio = cs.load_prio
        self._touched = cs.recipe_touched_after
        cs.load_prio = lambda: {}

    def tearDown(self):
        cs.load_prio = self._prio
        cs.recipe_touched_after = self._touched

    def test_quarantined_package_is_skipped(self):
        cs.recipe_touched_after = lambda name, ts: False
        history = {"bb": h(*[("failed", "1.3rc1-1")] * 5),
                   "bat": h(("succeeded", "0.24.0-1"))}
        versions = {"bb": "1.3rc1", "bat": "0.25.0"}
        got = cs.submit_candidates({"bb", "bat"}, history, versions, force=False)
        self.assertNotIn("bb", got)
        self.assertIn("bat", got)

    def test_force_overrides_quarantine(self):
        """Аварийный люк: ручной allowlist обязан пробивать карантин."""
        cs.recipe_touched_after = lambda name, ts: False
        history = {"bb": h(*[("failed", "1.3rc1-1")] * 5)}
        versions = {"bb": "1.3rc1"}
        got = cs.submit_candidates({"bb"}, history, versions, force=True)
        self.assertIn("bb", got)


if __name__ == "__main__":
    unittest.main()
