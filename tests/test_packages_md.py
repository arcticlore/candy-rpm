"""PACKAGES.md обязан совпадать с pkgs.json.

Документ вели руками и он отстал на 42 пакета: люди добавляли пакет в
pkgs.json и забывали про витрину.  Теперь витрина генерируется, а этот
тест не даёт ей снова разойтись с источником.
"""
from __future__ import annotations

import importlib.util
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GEN = ROOT / "bin" / "gen_packages_md.py"
DOC = ROOT / "PACKAGES.md"

spec = importlib.util.spec_from_file_location("gen_packages_md", GEN)
gen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gen)


class TestPackagesMdInSync(unittest.TestCase):
    def test_document_matches_generator(self):
        """Главный замок: файл в репозитории равен сгенерированному."""
        self.assertEqual(
            DOC.read_text(), gen.render(),
            "PACKAGES.md разошёлся с pkgs.json — "
            "запустите python3 bin/gen_packages_md.py",
        )

    def test_check_mode_exits_zero_when_in_sync(self):
        r = subprocess.run([sys.executable, str(GEN), "--check"],
                           capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_every_enabled_package_is_listed(self):
        """Ни один включённый пакет не пропадает из витрины."""
        enabled = {p["name"] for p in gen.load_packages() if gen.is_enabled(p)}
        listed = set(re.findall(r"^\| \*\*(.+?)\*\* \|", DOC.read_text(), re.M))
        self.assertEqual(enabled - listed, set(), "пакеты пропали из PACKAGES.md")

    def test_disabled_packages_are_listed_with_reason(self):
        disabled = {p["name"] for p in gen.load_packages()
                    if not gen.is_enabled(p)}
        listed = set(re.findall(r"^- ~~(.+?)~~ — ", DOC.read_text(), re.M))
        self.assertEqual(disabled - listed, set(),
                         "отключённые пакеты без причины в PACKAGES.md")


class TestTableIsWellFormed(unittest.TestCase):
    def test_pipes_in_values_are_escaped(self):
        """Неэкранированная | рвёт строку таблицы.

        Так сломались fx (`cat data.json | fx`) и navi (`bash|zsh`):
        в отрендеренном markdown у них пропадал столбец «Источник».
        """
        for line in DOC.read_text().splitlines():
            if not line.startswith("| **"):
                continue
            unescaped = len(re.findall(r"(?<!\\)\|", line))
            self.assertEqual(
                unescaped, 5,
                f"строка таблицы с лишней | : {line[:90]}",
            )

    def test_escaping_helper(self):
        self.assertEqual(gen.cell("a|b"), "a\\|b")
        self.assertEqual(gen.cell("a\nb"), "a b")
        self.assertEqual(gen.cell(None), "")


if __name__ == "__main__":
    unittest.main()
