#!/usr/bin/env python3
"""Сборка PACKAGES.md из pkgs.json.

Документ вели руками, и он отстал: 195 пакетов в pkgs.json против 153
упомянутых.  Все данные для таблицы уже лежат в pkgs.json — summary,
use, host, slug, — поэтому каталог генерируется, а не дописывается.

Шапка и раздел «Отключённые» собираются оттуда же: пакет с enabled:false
попадает в список отключённых вместе с причиной из note/reason.

Режимы:
    gen_packages_md.py            перезаписать PACKAGES.md
    gen_packages_md.py --check    только проверить синхронность (код 1)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PKGS = ROOT / "pkgs.json"
DOC = ROOT / "PACKAGES.md"

HEADER = """# 📦 Пакеты репозитория arcticlore/candy

Установка: `sudo dnf install dnf-plugins-core && sudo dnf copr enable arcticlore/candy`

<!-- Файл собирается из pkgs.json: bin/gen_packages_md.py. Руками не править. -->

## Каталог

| Пакет | Описание | Запуск | Источник |
|---|---|---|---|
"""

HOSTS = {
    "github": "github.com/{slug}",
    "gitlab": "gitlab.com/{slug}",
    "codeberg": "codeberg.org/{slug}",
    "sourcehut": "sr.ht/{slug}",
    "crates": "crates.io/crates/{slug}",
    "pypi": "pypi.org/project/{slug}",
    "npm": "npmjs.com/package/{slug}",
    "rubygems": "rubygems.org/gems/{slug}",
}


def cell(value: str) -> str:
    """Экранировать то, что ломает разметку таблицы."""
    return str(value or "").replace("|", "\\|").replace("\n", " ").strip()


def source_of(pkg: dict) -> str:
    slug = pkg.get("slug") or ""
    host = pkg.get("host") or ""
    if not slug:
        return cell(pkg.get("url") or "—")
    return cell(HOSTS.get(host, "{slug}").format(slug=slug))


def load_packages() -> list[dict]:
    data = json.loads(PKGS.read_text())
    return data["packages"] if isinstance(data, dict) else data


def is_enabled(pkg: dict) -> bool:
    return pkg.get("enabled", True) is not False


def reason_of(pkg: dict) -> str:
    for key in ("reason", "note", "disabled_reason"):
        if pkg.get(key):
            return cell(pkg[key])
    return "причина не указана"


def render() -> str:
    packages = load_packages()
    enabled = [p for p in packages if is_enabled(p)]
    disabled = [p for p in packages if not is_enabled(p)]

    # prio задаёт порядок показа, при равенстве — по алфавиту без учёта
    # регистра, иначе Rio и CrabFetch уезжают в начало таблицы
    enabled.sort(key=lambda p: (-int(p.get("prio") or 0), p["name"].lower()))

    out = [HEADER]
    for p in enabled:
        use = cell(p.get("use"))
        use = f"`{use}`" if use and use != "None" else "—"
        out.append(
            f"| **{cell(p['name'])}** | {cell(p.get('summary'))} | {use} "
            f"| {source_of(p)} |\n"
        )

    if disabled:
        out.append("\n## Отключённые (по причинам)\n\n")
        for p in sorted(disabled, key=lambda p: p["name"].lower()):
            out.append(f"- ~~{cell(p['name'])}~~ — {reason_of(p)}\n")

    out.append(f"\n---\n\nВсего пакетов: {len(enabled)}")
    if disabled:
        out.append(f", отключено: {len(disabled)}")
    out.append(".\n")
    return "".join(out)


def main() -> int:
    want = render()
    if "--check" in sys.argv:
        have = DOC.read_text() if DOC.exists() else ""
        if have != want:
            print("[PACKAGES-MD] документ разошёлся с pkgs.json — "
                  "выполните: python3 bin/gen_packages_md.py")
            return 1
        print("[PACKAGES-MD] синхронно")
        return 0
    DOC.write_text(want)
    print(f"[PACKAGES-MD] записано {DOC.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
