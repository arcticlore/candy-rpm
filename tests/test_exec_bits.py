"""Скрипт с shebang обязан быть исполняемым в git.

Потеря бита не видна в обычном дифференциале — `git diff` показывает
«0 files changed», а `git show --stat` пишет только «mode change».
Поэтому такое уезжает в master незамеченным, а падает потом в CI
строкой `bin/api_ver.sh: Permission denied` из совсем другого шага.

Так и случилось: один коммит снял бит сразу с 22 файлов в bin/.
Сломался srpm-smoke, и той же ночью сломалась бы волна обновлений —
update.yml зовёт bin/make-srpm.sh напрямую, без `bash` перед именем.

Тест смотрит в индекс git, а не на файловую систему: рабочее дерево
легко получает чужие права при распаковке архива или копировании.
"""
from __future__ import annotations

import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def git_tree() -> list[tuple[str, str]]:
    """[(режим, путь)] для всех файлов под контролем версий."""
    out = subprocess.run(
        ["git", "ls-files", "--stage"],
        capture_output=True, text=True, cwd=ROOT, check=True,
    ).stdout
    rows = []
    for line in out.splitlines():
        if not line.strip():
            continue
        meta, path = line.split("\t", 1)
        rows.append((meta.split()[0], path))
    return rows


# Каталоги, откуда файлы запускают как команду. tests/ сюда не входит:
# у тестов тоже есть shebang, но их зовут через pytest, а не по имени.
RUNNABLE_DIRS = ("bin/", "tools/", "scripts/")


def is_runnable_location(path: str) -> bool:
    return path.startswith(RUNNABLE_DIRS)


def has_shebang(path: str) -> bool:
    try:
        with (ROOT / path).open("rb") as fh:
            return fh.read(2) == b"#!"
    except OSError:
        return False


class TestExecBits(unittest.TestCase):
    def test_shebang_scripts_are_executable(self):
        broken = [
            path for mode, path in git_tree()
            if mode == "100644" and is_runnable_location(path)
            and has_shebang(path)
        ]
        self.assertEqual(
            broken, [],
            "у этих файлов есть #! , но в git они не исполняемые — "
            "почините: git update-index --chmod=+x " + " ".join(broken),
        )

    def test_executables_have_shebang(self):
        """Обратная сторона: исполняемый файл без #! запустится не тем."""
        odd = [
            path for mode, path in git_tree()
            if mode == "100755" and (ROOT / path).is_file()
            and is_runnable_location(path) and not has_shebang(path)
        ]
        self.assertEqual(odd, [], f"исполняемые файлы без shebang: {odd}")

    def test_workflow_callers_still_rely_on_the_bit(self):
        """Если скрипты начнут звать через `bash`, замок можно ослабить.

        Пока update.yml зовёт bin/make-srpm.sh напрямую, бит критичен,
        и этот тест фиксирует, почему предыдущий нельзя удалять.
        """
        body = (ROOT / ".github" / "workflows" / "update.yml").read_text()
        direct = [
            line.strip() for line in body.splitlines()
            if "bin/make-srpm.sh" in line
            and "bash " not in line and "sh " not in line
            and not line.strip().startswith("#")
        ]
        self.assertTrue(
            direct,
            "make-srpm.sh больше не зовут напрямую — проверьте, нужен ли бит",
        )


if __name__ == "__main__":
    unittest.main()
