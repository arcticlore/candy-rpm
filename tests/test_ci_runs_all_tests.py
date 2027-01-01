"""CI обязан запускать все тесты из tests/, а не избранные.

В validate.yml список файлов вёлся руками и отстал: запускались 9 файлов
из 20.  Одиннадцать, включая test_security.py и test_gen_specs.py, не
исполнялись ни разу — красный тест в них никого бы не остановил.

Вторая ловушка: восемь файлов написаны в стиле pytest (class Test... без
наследования от unittest.TestCase).  `unittest discover` собирает из них
ноль тестов и при этом рапортует успех — молчаливый ноль хуже ошибки.
Поэтому тут проверяется и то, что прогон идёт через pytest.
"""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORKFLOWS = ROOT / ".github" / "workflows"
VALIDATE = WORKFLOWS / "validate.yml"
TESTS_DIR = ROOT / "tests"


def test_step_text() -> str:
    """Текст шага (шагов), которые запускают тесты."""
    body = VALIDATE.read_text()
    return "\n".join(
        line for line in body.splitlines()
        if "pytest" in line or "unittest" in line
    )


class TestCiCollectsEverything(unittest.TestCase):
    def test_no_hardcoded_file_list(self):
        """Перечисление tests/*.py в команде запуска — источник отставания."""
        listed = re.findall(r"tests/test_[a-z_0-9]+\.py", test_step_text())
        self.assertEqual(
            listed, [],
            "в validate.yml снова перечислены файлы тестов поимённо: "
            f"{listed}. Запускайте весь каталог.",
        )

    def test_runs_pytest(self):
        """unittest discover молча пропустит pytest-style файлы."""
        self.assertRegex(
            test_step_text(), r"python3 -m pytest",
            "тесты должны запускаться через pytest",
        )

    def test_pytest_is_installed_in_ci(self):
        self.assertIn("pip install", VALIDATE.read_text(),
                      "pytest не ставится — шаг упадёт на голом runner")


class TestEveryFileIsCollectable(unittest.TestCase):
    def test_no_test_file_is_silently_empty(self):
        """Каждый файл tests/test_*.py обязан отдавать хотя бы один тест.

        Файл, из которого собирается ноль тестов, выглядит в отчёте как
        успех и потому опаснее падающего.
        """
        empty = []
        for path in sorted(TESTS_DIR.glob("test_*.py")):
            src = path.read_text()
            # классы зовутся и Test..., и ...Tests, и ...TestCase
            has_class = re.search(r"^class \w*[Tt]est\w*\b", src, re.M)
            has_func = re.search(r"^\s*def test_\w+", src, re.M)
            if not (has_class or has_func):
                empty.append(path.name)
        self.assertEqual(empty, [], f"файлы без единого теста: {empty}")

    def test_pytest_style_files_are_known(self):
        """Фиксируем, что pytest-style файлы существуют.

        Этот тест — объяснение для того, кто захочет вернуть unittest:
        вот эти файлы под unittest не соберутся.
        """
        pytest_style = []
        for path in sorted(TESTS_DIR.glob("test_*.py")):
            src = path.read_text()
            if re.search(r"^class Test\w+:", src, re.M) and \
                    "unittest.TestCase" not in src:
                pytest_style.append(path.name)
        self.assertTrue(
            pytest_style,
            "если pytest-style файлов не осталось, этот замок можно упростить",
        )


if __name__ == "__main__":
    unittest.main()
