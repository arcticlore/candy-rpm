#!/usr/bin/env python3
"""test_gen_specs.py — тесты генератора RPM-спеков."""
import os, sys, json, pytest, tempfile, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "bin"))

class TestGenSpecs:
    """Тесты для gen_specs.py"""

    def test_import(self):
        """Модуль импортируется без ошибок"""
        import gen_specs
        assert hasattr(gen_specs, 'main') or hasattr(gen_specs, 'generate')

    def test_ecosystem_coverage(self, pkgs_json):
        """Все экосистемы в pkgs.json поддерживаются генератором"""
        supported_ecos = {"cargo", "go", "npm", "gem", "nim", "zig",
                         "python-pkg", "python-script", "script",
                         "c-custom", "c-make", "c-cmake", "c-autotools", "meson", "custom",
                         "haskell", "prebuilt"}
        actual_ecos = set(p.get("eco", "") for p in pkgs_json["packages"])
        unsupported = actual_ecos - supported_ecos
        assert not unsupported, f"Неподдерживаемые экосистемы: {unsupported}"

    def test_all_packages_have_required_fields(self, pkgs_json):
        """Все пакеты имеют обязательные поля"""
        required = {"name", "eco"}
        for pkg in pkgs_json["packages"]:
            if not pkg.get("enabled", True):
                continue
            missing = required - set(pkg.keys())
            assert not missing, f"Пакет {pkg.get('name')}: нет полей {missing}"

    def test_no_duplicate_names(self, pkgs_json):
        """Нет дублирующихся имён пакетов"""
        names = [p["name"] for p in pkgs_json["packages"]]
        dupes = [n for n in names if names.count(n) > 1]
        assert not dupes, f"Дублирующиеся имена: {set(dupes)}"

    def test_versions_are_strings(self, pkgs_json):
        """Версии — строки (не числа)"""
        for pkg in pkgs_json["packages"]:
            if "ver" in pkg:
                assert isinstance(pkg["ver"], str), \
                    f"Пакет {pkg['name']}: ver={pkg['ver']!r} должен быть строкой"

    def test_br_is_list(self, pkgs_json):
        """BuildRequires — список"""
        for pkg in pkgs_json["packages"]:
            if "br" in pkg:
                assert isinstance(pkg["br"], list), \
                    f"Пакет {pkg['name']}: br должен быть списком"

    def test_no_empty_names(self, pkgs_json):
        """Нет пакетов с пустым именем"""
        for pkg in pkgs_json["packages"]:
            assert pkg.get("name"), "Пакет с пустым именем"

    def test_chroots_not_empty(self, pkgs_json):
        """Список чрутов не пуст"""
        chroots = pkgs_json.get("project", {}).get("chroots", [])
        assert len(chroots) > 0, "Нет чрутов в конфигурации"

    def test_copr_name_format(self, pkgs_json):
        """Имя COPR репо в правильном формате"""
        name = pkgs_json.get("project", {}).get("copr_name", "")
        assert "/" in name, f"COPR имя должно содержать '/': {name}"
        owner, project = name.split("/", 1)
        assert owner and project, f"Неполное COPR имя: {name}"

    def test_go_toolchain_auto_is_explicit_in_spec_and_vendor_step(self):
        """New go directives work even when distro Go defaults to local-only."""
        import gen_specs
        m = gen_specs.Package(name="doggo", eco="go", host="github",
                              slug="mr-karan/doggo", bins=["doggo"],
                              gpkg="./cmd/doggo")
        spec = gen_specs.render("doggo", "1.4.2", {"doggo": m})
        assert "export GOTOOLCHAIN=auto" in spec
        assert spec.index("export GOTOOLCHAIN=auto") < spec.index("go build ")
        make_srpm = open(os.path.join(ROOT, "bin/make-srpm.sh")).read()
        assert "GOTOOLCHAIN=auto GOFLAGS= go mod vendor" in make_srpm

    def test_render_noarch_and_provides(self):
        """Поля noarch/provides попадают в спек"""
        import gen_specs
        m = gen_specs.Package(name="scrap-engine", eco="python-pkg", host="pypi",
                              noarch=True, provides=["python3-scrap-engine"])
        spec = gen_specs.render("scrap-engine", "1.5.4", {"scrap-engine": m})
        assert "BuildArch:      noarch" in spec
        assert "Provides:       python3-scrap-engine" in spec
        assert spec.index("BuildArch:") < spec.index("BuildRequires:  python3-devel")

    def test_noarch_not_duplicated(self, tmp_path):
        """noarch=True не дублирует BuildArch, который body уже эмитит"""
        import gen_specs
        m = gen_specs.Package(name="x", eco="python-script", host="pypi", noarch=True)
        spec = gen_specs.render("x", "1", {"x": m})
        assert spec.count("BuildArch:") == 1

    def test_python_pkg_build_cmd_before_wheel(self):
        """build_cmd в python-pkg выполняется до %pyproject_wheel"""
        import gen_specs
        m = gen_specs.Package(name="p", eco="python-pkg", host="github",
                              build_cmd="go build -buildmode=c-shared -o lib.so .")
        spec = gen_specs.render("p", "1", {"p": m})
        assert spec.index("go build -buildmode=c-shared") < spec.index("%pyproject_wheel")

    def test_python_pkg_default_no_build_cmd(self):
        """По умолчанию build_cmd не вставляется в %build"""
        import gen_specs
        m = gen_specs.Package(name="p", eco="python-pkg", host="github")
        spec = gen_specs.render("p", "1", {"p": m})
        assert spec.index("%build") < spec.index("%pyproject_wheel")

    def test_load_pkgs_new_fields(self, tmp_path):
        """load_pkgs читает noarch/provides/build_cmd/cmake_args"""
        import gen_specs
        data = {"project": {}, "packages": [
            {"name": "a", "eco": "python-pkg",
             "noarch": True, "provides": ["python3-a"], "build_cmd": "echo hi"},
            {"name": "b", "eco": "c-cmake",
             "cmake_args": "-DCMAKE_POLICY_VERSION_MINIMUM=3.5"}
        ]}
        f = tmp_path / "pkgs.json"
        f.write_text(json.dumps(data))
        pkgs = gen_specs.load_pkgs(f).packages
        assert pkgs[0].noarch is True
        assert pkgs[0].provides == ["python3-a"]
        assert pkgs[0].build_cmd == "echo hi"
        assert pkgs[1].cmake_args == "-DCMAKE_POLICY_VERSION_MINIMUM=3.5"

    def test_cmake_args_rendered_in_c_cmake(self):
        """cmake_args попадает в строку %cmake eco c-cmake"""
        import gen_specs
        m = gen_specs.Package(name="d", eco="c-cmake", host="github",
                              cmake_args="-DCMAKE_POLICY_VERSION_MINIMUM=3.5")
        spec = gen_specs.render("d", "1", {"d": m})
        assert "%cmake -DCMAKE_POLICY_VERSION_MINIMUM=3.5\n" in spec
        m2 = gen_specs.Package(name="d", eco="c-cmake", host="github")
        spec2 = gen_specs.render("d", "1", {"d": m2})
        assert "\n%cmake\n" in spec2

    def test_c_cmake_noman(self):
        """c-cmake: noman=True убирает %{_mandir}/*, по умолчанию оставляет"""
        import gen_specs
        m = gen_specs.Package(name="d", eco="c-cmake", host="github", noman=True)
        spec = gen_specs.render("d", "1", {"d": m})
        assert "%{_bindir}/*" in spec
        assert "%{_mandir}/*" not in spec
        m2 = gen_specs.Package(name="d", eco="c-cmake", host="github")
        spec2 = gen_specs.render("d", "1", {"d": m2})
        assert "%{_mandir}/*" in spec2

    def test_c_cmake_license_files(self):
        """c-cmake: license_files добавляет %license-строку в %files"""
        import gen_specs
        m = gen_specs.Package(name="d", eco="c-cmake", host="github",
                              license_files=["LICENSE"])
        spec = gen_specs.render("d", "1", {"d": m})
        assert "%license %{_licensedir}/%{name}/LICENSE" in spec

    def test_diagon_reenabled_cmake_policy(self, pkgs_json):
        """diagon: включён, git-core, cmake policy fix, antlr source override"""
        by_name = {p["name"]: p for p in pkgs_json["packages"]}
        d = by_name.get("diagon")
        assert d, "нет записи diagon"
        assert d.get("enabled") not in (False, "false")
        assert "git-core" in d.get("br", [])
        assert "curl" in d.get("br", [])
        assert "java-25-openjdk-headless" in d.get("br", [])
        assert "CMAKE_POLICY_VERSION_MINIMUM" in d.get("cmake_args", "")
        assert "FETCHCONTENT_SOURCE_DIR_ANTLR" in d.get("cmake_args", "")
        assert "-DBUILD_SHARED_LIBS=OFF" in d.get("cmake_args", "")
        pe = d.get("prep_extra", "")
        assert "archive/1cb4669f84cea5b59661fd44b0f80509fdacd3f9.tar.gz" in pe
        assert "antlr4-1cb4669f84cea5b59661fd44b0f80509fdacd3f9/runtime/Cpp/CMakeLists.txt" in pe
        assert "CMAKE_POLICY" in pe and "OLD" in pe
        assert "runtime/src/FlatHashMap.h" in pe
        assert 'typename Allocator = typename std::unordered_map<Key, Value>::allocator_type>' in pe
        assert "std::allocator<std::pair<const Key, Value>>>" in pe
        assert d.get("topdir") == "Diagon-1.1.158"
        assert d.get("noman") is True
        assert d.get("license_files") == ["LICENSE"]
        assert d.get("eco") == "c-cmake"
        assert d.get("license") == "MIT"

    def test_diagon_spec_content(self):
        """Сгенерированный спек diagon содержит git-core, policy fix, antlr override"""
        import gen_specs
        pkgs = gen_specs.load_pkgs(gen_specs.Path(gen_specs.__file__).resolve().parent.parent / "pkgs.json")
        meta = {p.name: p for p in pkgs.packages}
        spec = gen_specs.render("diagon", "1.1.158", meta)
        assert "BuildRequires:  git-core" in spec
        assert "BuildRequires:  java-25-openjdk-headless" in spec
        assert "%{_mandir}/*" not in spec
        assert "%license %{_licensedir}/%{name}/LICENSE" in spec
        assert "%cmake -DCMAKE_POLICY_VERSION_MINIMUM=3.5 -DFETCHCONTENT_SOURCE_DIR_ANTLR=" in spec
        assert "-DBUILD_SHARED_LIBS=OFF" in spec
        assert "curl -sL https://github.com/antlr/antlr4/archive/" in spec
        assert "sed -i -E '/CMAKE_POLICY" in spec
        assert "runtime/src/FlatHashMap.h" in spec
        assert "std::allocator<std::pair<const Key, Value>>>" in spec

    def test_pokete_and_scrap_engine_entries(self, pkgs_json):
        """Новые пакеты pokete и scrap-engine присутствуют и валидны"""
        by_name = {p["name"]: p for p in pkgs_json["packages"]}
        se = by_name.get("scrap-engine")
        pk = by_name.get("pokete")
        assert se, "нет записи scrap-engine в pkgs.json"
        assert pk, "нет записи pokete в pkgs.json"
        assert se.get("noarch") is True
        assert "python3-scrap-engine" in se.get("provides", [])
        assert pk.get("eco") == "python-pkg"
        assert "python3-scrap-engine" in pk.get("req", [])
        assert "scrap_engine" in pk.get("pbr_exclude", [])
        assert pk.get("license") == "GPL-3.0-only"


class TestGoBuildOutput:
    """go build -o <имя> при существующем каталоге <имя> кладёт бинарь внутрь.

    Сборки 11390032 и 11399379 (dive, все 8 chroot'ов) упали на
    "install: omitting directory 'dive'": в корне wagoodman/dive есть каталог
    dive. Собираем в отдельный каталог, чтобы имя бинаря не могло столкнуться
    с содержимым апстримного архива.
    """

    @staticmethod
    def _spec(name="dive", version="0.13.1"):
        import subprocess
        return subprocess.run(
            [sys.executable, os.path.join(ROOT, "bin/gen_specs.py"), name, version],
            capture_output=True, text=True, check=True).stdout

    def test_binary_is_built_into_a_separate_directory(self):
        spec = self._spec()
        assert "mkdir -p .candy-out" in spec
        assert "go build -trimpath -ldflags '-s -w' -o .candy-out/dive ." in spec

    def test_install_reads_the_built_binary_not_the_upstream_path(self):
        spec = self._spec()
        assert "install -Dpm0755 .candy-out/dive %{buildroot}%{_bindir}/dive" in spec
        assert "install -Dpm0755 dive %{buildroot}" not in spec


class TestPrebuiltBundle:
    """Экосистема prebuilt: официальные release-ассеты вместо сборки."""

    THRONE = {
        "name": "Throne", "eco": "prebuilt", "host": "github",
        "slug": "throneproj/Throne", "license": "GPL-3.0-or-later",
        "summary": "клиент прокси", "bins": ["Throne", "thronectl"],
        "br": ["unzip"], "req": ["libxcb"], "topdir": "Throne",
        "assets": {"x86_64": "Throne-%{version}-linux-amd64.zip",
                   "aarch64": "Throne-%{version}-linux-arm64.zip"},
        "bundle": {"root": "Throne", "dest": "/opt/Throne",
                   "exec": ["Throne", "thronectl"], "icon": "Throne.png",
                   "desktop": {"name": "Throne", "comment": "прокси",
                               "exec": "Throne", "categories": "Network;",
                               "wmclass": "Throne"}},
    }

    def _spec(self, extra=None):
        import gen_specs
        p = dict(self.THRONE)
        if extra is not None:
            p.update(extra)
        m = gen_specs.Package(**p)
        return gen_specs.render("Throne", "1.4.6", {"Throne": m})

    def test_assets_become_sources(self):
        """Оба арх-ассета попадают в SRPM, выбор идёт по %{_arch}."""
        s = self._spec()
        assert "Source0:        Throne-%{version}-linux-amd64.zip" in s
        assert "Source1:        Throne-%{version}-linux-arm64.zip" in s
        assert 'x86_64) T="%{SOURCE0}";;' in s
        assert 'aarch64) T="%{SOURCE1}";;' in s
        assert "unsupported arch" in s

    def test_bundle_tree_and_wrappers(self):
        """Дерево кладётся целиком, в %{_bindir} — обёртки, а не бинарники."""
        s = self._spec()
        assert 'cp -a "$TMPD/Throne/." %{buildroot}/opt/Throne/' in s
        assert 'exec /opt/Throne/Throne "$@"' in s
        assert 'exec /opt/Throne/thronectl "$@"' in s
        assert "%{_bindir}/thronectl" in s
        assert "install -Dm0755" not in s

    def test_desktop_and_icon(self):
        """.desktop с экранированным %%U и иконка в hicolor."""
        s = self._spec()
        assert "Exec=/opt/Throne/Throne %%U" in s
        assert "Categories=Network;" in s
        assert "StartupWMClass=Throne" in s
        assert "icons/hicolor/256x256/apps/%{name}.png" in s

    def test_bundled_libs_not_in_provides(self):
        """Свой Qt внутри бандла не должен перебивать системный."""
        s = self._spec()
        assert "%global __provides_exclude_from ^/opt/Throne/.*$" in s
        assert "%global __requires_exclude_from ^/opt/Throne/.*$" in s

    def test_no_network_and_no_build(self):
        """В buildroot ничего не скачивается и не собирается."""
        s = self._spec()
        assert "curl" not in s and "git clone" not in s
        body = s[s.index("%build"):s.index("%install")]
        assert "go build" not in body and "cargo" not in body

    def test_single_binary_mode_unchanged(self):
        """Без bundle остаётся прежний режим одиночного бинарника."""
        s = self._spec({"bundle": {}, "bins": ["Throne"]})
        assert 'install -Dm0755 "$TMPD/Throne/%{name}" %{buildroot}%{_bindir}/%{name}' in s
        assert "/opt/Throne" not in s
        assert "%{_licensedir}/%{name}" in s


def test_renamed_package_keeps_upgrade_path():
    """Переименование пакета обязано тянуть за собой Provides+Obsoletes.

    Без них у тех, кто уже поставил старое имя, обновление не подхватится,
    а два пакета подерутся за одни и те же файлы (.desktop, иконка, лицензия).
    Замок общий: проверяет ЛЮБОЙ пакет, у которого объявлен obsoletes.
    """
    import json
    pkgs = json.load(open(os.path.join(ROOT, "pkgs.json")))
    items = pkgs if isinstance(pkgs, list) else pkgs["packages"]
    for p in items:
        obs = p.get("obsoletes") or []
        if not obs:
            continue
        prov = p.get("provides") or []
        for entry in obs:
            old_name = entry.split()[0]
            assert any(pr.split()[0] == old_name for pr in prov), (
                f"{p['name']}: Obsoletes {old_name} без парного Provides — "
                "обновление у существующих пользователей сломается")
        assert p["name"] not in [o.split()[0] for o in obs], (
            f"{p['name']}: пакет не может объявлять Obsoletes на самого себя")


def test_throne_rename_is_complete():
    """Переименование Throne -> throne доведено до конца."""
    import json
    pkgs = json.load(open(os.path.join(ROOT, "pkgs.json")))
    items = pkgs if isinstance(pkgs, list) else pkgs["packages"]
    names = [p["name"] for p in items]
    assert "throne" in names and "Throne" not in names
    assert not os.path.exists(os.path.join(ROOT, "SPECS/Throne.spec")), \
        "старый SPECS/Throne.spec должен быть удалён"
    spec = open(os.path.join(ROOT, "SPECS/throne.spec")).read()
    assert spec.startswith("Name:           throne")
    # Каталог апстрима и имя исполняемого файла остаются прежними: их задаёт
    # архив релиза, а не имя пакета.
    assert "/opt/Throne" in spec


# Последний Throne, реально опубликованный под старым именем:
#   arcticlore/candy            сборка 11647514  1.5.1-1
#   arcticlore/candy-opensuse   сборка 11647619  1.5.1-1
LAST_SHIPPED_THRONE = "1.5.1-1"


def _evr_key(evr):
    """Сравнение EVR. Хватает для числовых version-release."""
    import re
    ver, _, rel = evr.partition("-")
    def parts(s):
        return [int(x) if x.isdigit() else x
                for x in re.findall(r"\d+|[A-Za-z]+", s)]
    return (parts(ver), parts(rel))


def test_throne_obsoletes_covers_installed_throne():
    """Obsoletes обязан перекрывать последний опубликованный Throne.

    Проверяем самый опасный случай: апстрим выпускает ровно ту же
    версию, что последней выходила под старым именем.  Тогда
    'Obsoletes: Throne < %{version}-%{release}' при release=1 даёт
    'Throne < 1.5.1-1' и НЕ покрывает установленный Throne-1.5.1-1:
    апгрейда не будет, а ручная установка упрётся в конфликт файлов
    по /opt/Throne и %{_bindir}/Throne.  Спасает поднятый release.

    Версию берём не из SPECS/throne.spec — там намеренно заглушка
    Version: 0, потому что throne ещё не в state.json и волна
    подставит апстрим-версию сама.
    """
    import re
    from pathlib import Path
    import gen_specs
    pf = gen_specs.load_pkgs(Path(ROOT) / "pkgs.json")
    meta = {p.name: p for p in pf.packages}
    ver = LAST_SHIPPED_THRONE.split("-")[0]
    spec = gen_specs.render("throne", ver, meta)
    rel = re.search(r"^Release:\s*(\S+)", spec, re.M).group(1).replace("%{?dist}", "")
    new = f"{ver}-{rel}"
    assert _evr_key(new) > _evr_key(LAST_SHIPPED_THRONE), (
        f"throne {new} не перекрывает опубликованный Throne "
        f"{LAST_SHIPPED_THRONE}: 'Obsoletes: Throne < {new}' не сработает"
    )


def test_cargo_packages_get_build_flags_by_default():
    """Все cargo-пакеты обязаны получать общие флаги сборки.

    Fedora по умолчанию даёт -Cdebuginfo=2 -Ccodegen-units=1.  Первое — чистая
    потеря: debug_package у нас отключён, DWARF всё равно выбрасывается.
    Второе отключает параллелизм внутри крейта на 4-ядерных сборщиках COPR.
    """
    import gen_specs
    from pathlib import Path
    pf = gen_specs.load_pkgs(Path(ROOT) / "pkgs.json")
    meta = {p.name: p for p in pf.packages}
    cargo = [p for p in pf.packages if p.eco == "cargo" and p.is_enabled()]
    assert cargo, "в pkgs.json не осталось включённых cargo-пакетов"
    for p in cargo[:12]:
        spec = gen_specs.render(p.name, p.ver or "1.0.0", meta)
        assert "-Ccodegen-units=16" in spec and "-Cdebuginfo=0" in spec, p.name


def test_package_rustflags_win_over_defaults():
    """Пакетные флаги идут последними: у rustc побеждает последнее -C."""
    import pathlib
    spec = pathlib.Path("SPECS/termusic.spec").read_text()
    line = [l for l in spec.splitlines() if l.startswith("%global __cargo")][0]
    assert line.index("-Ccodegen-units=16") < line.index("--cfg rustix_use_libc"), \
        "собственные флаги пакета обязаны идти ПОСЛЕ общих, иначе их перебьёт дефолт"


def test_build_env_appends_to_cflags_not_overwrites():
    """build_env в C-пакетах идёт ПОСЛЕ базового export CFLAGS.

    Значит он обязан ссылаться на $CFLAGS, иначе потеряются
    -Wno-error=format-security и %{build_cflags} (hardening).
    """
    import json
    from pathlib import Path
    pkgs = json.loads((Path(ROOT) / "pkgs.json").read_text())
    items = pkgs["packages"] if isinstance(pkgs, dict) else pkgs
    c_ecos = {"c-make", "c-cmake", "c-autotools"}
    for p in items:
        if p.get("eco") not in c_ecos:
            continue
        for e in p.get("build_env", []):
            if e.startswith("CFLAGS=") or e.startswith("CXXFLAGS="):
                var = e.split("=", 1)[0]
                assert f"${var}" in e or f"${{{var}}}" in e, (
                    f"{p['name']}: {e} затирает базовые флаги сборки — "
                    f'используйте {var}="${var} ..."'
                )


def test_license_glob_covers_british_spelling():
    """Шаблон копирования лицензий обязан ловить оба написания.

    tailspin кладёт в корень файл LICENCE (через C). Прежний набор
    'LICENSE* LICEN[CS]E.MD' его не покрывал: LICENSE* не совпадает
    с LICENCE, а LICEN[CS]E.MD требует расширения .MD.  Файл не
    копировался, и сборка падала на '%license: File not found'.
    """
    import fnmatch
    from pathlib import Path
    import gen_specs
    pf = gen_specs.load_pkgs(Path(ROOT) / "pkgs.json")
    meta = {p.name: p for p in pf.packages}
    spec = gen_specs.render("tailspin", "7.0.0", meta)
    line = [l for l in spec.splitlines() if l.lstrip().startswith("for f in ")][0]
    globs = line.split("for f in ", 1)[1].split(";")[0].split()
    for name in ("LICENSE", "LICENCE", "LICENSE.md", "LICENCE.MD",
                 "LICENSE-MIT", "COPYING", "NOTICE"):
        assert any(fnmatch.fnmatch(name, g) for g in globs), \
            f"{name} не покрыт шаблонами {globs}"


def test_cargo_workspace_members_have_cdir():
    """Пакеты-workspace обязаны указывать cdir.

    В корне workspace лежит virtual manifest, и %cargo_install падает
    с 'found a virtual manifest instead of a package manifest'.
    """
    import json
    from pathlib import Path
    pkgs = json.loads((Path(ROOT) / "pkgs.json").read_text())
    items = pkgs["packages"] if isinstance(pkgs, dict) else pkgs
    known_workspaces = {"rmpc", "sd", "gping", "Rio", "pipes.rs",
                        "kondo", "systeroid", "fend", "trippy"}
    for p in items:
        if p["name"] in known_workspaces:
            assert p.get("cdir"), f"{p['name']}: workspace без cdir"
