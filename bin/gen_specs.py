#!/usr/bin/env python3
"""RPM spec generator from pkgs.json.

Usage:
    gen_specs.py NAME VERSION     # output spec for one package
    gen_specs.py --all            # generate all specs -> SPECS/
    gen_specs.py --list           # list package names
"""

from __future__ import annotations

import argparse
import datetime
import json
import re
import sys
from dataclasses import replace, dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class Share:
    """Shared data installation paths."""

    src: str
    dst: str


@dataclass
class Package:
    """Package metadata from pkgs.json."""

    name: str
    eco: str
    host: str
    slug: str = ""
    enabled: Any = None  # Can be bool or string
    prio: int = 5
    ver: str = ""
    bins: list[str] = field(default_factory=list)
    files: list[str] = field(default_factory=list)
    moddir: str = ""
    tagp: str = ""
    fallback: str = ""
    br: list[str] = field(default_factory=list)
    req: list[str] = field(default_factory=list)
    interp: str = "bash"
    cdir: str = ""
    pkg: str = ""
    url: str = ""
    summary: str = ""
    license: str = "MIT"
    note: str = ""
    mirror: str = ""
    exp: bool = False
    noman: bool = False
    autoreconf: bool = False
    cgo: bool = False
    gem_git: bool = False
    gpkg: str = "."
    npmbin: str = ""
    entry: str = "cli.js"
    share: Share | None = None
    assets: dict[str, str] = field(default_factory=dict)
    bundle: dict[str, Any] = field(default_factory=dict)
    man1: bool = False
    build_cmd: str = "true"
    build_env: list[str] = field(default_factory=list)
    rustflags: str = ""
    install_cmd: str = "%make_install"
    script_src: dict[str, str] = field(default_factory=dict)
    pbr_exclude: list[str] = field(default_factory=list)
    extra_files: list[str] = field(default_factory=list)
    topdir: str = ""
    prep_extra: str = ""
    release: str | int = 1
    license_files: list[str] = field(default_factory=list)
    noarch: bool = False
    provides: list[str] = field(default_factory=list)
    obsoletes: list[str] = field(default_factory=list)
    cmake_args: str = ""

    def is_enabled(self) -> bool:
        """Check if package is enabled."""
        if self.enabled is None:
            return True
        if isinstance(self.enabled, bool):
            return self.enabled
        if isinstance(self.enabled, str):
            return self.enabled not in ("false", "0")
        return True


@dataclass
class PkgsFile:
    """Root structure of pkgs.json."""

    project: dict[str, Any]
    packages: list[Package]


def load_pkgs(path: Path) -> PkgsFile:
    """Load and parse pkgs.json.

    Args:
        path: Path to pkgs.json file.

    Returns:
        Parsed package definitions.

    Raises:
        FileNotFoundError: If file doesn't exist.
        ValueError: If JSON is invalid.
    """
    import json

    data = json.loads(path.read_text())

    packages = []
    for p in data.get("packages", []):
        # Handle share field
        share = None
        if p.get("share"):
            share = Share(src=p["share"]["src"], dst=p["share"]["dst"])

        packages.append(
            Package(
                name=p["name"],
                eco=p["eco"],
                host=p.get("host", ""),
                slug=p.get("slug", ""),
                enabled=p.get("enabled"),
                prio=p.get("prio", 5),
                ver=p.get("ver", ""),
                bins=p.get("bins", []),
                files=p.get("files", []),
                moddir=p.get("moddir", ""),
                tagp=p.get("tagp", ""),
                fallback=p.get("fallback", ""),
                br=p.get("br", []),
                req=p.get("req", []),
                interp=p.get("interp", "bash"),
                cdir=p.get("cdir", ""),
                pkg=p.get("pkg", ""),
                url=p.get("url", ""),
                summary=p.get("summary", ""),
                license=p.get("license", "MIT"),
                note=p.get("note", ""),
                mirror=p.get("mirror", ""),
                exp=p.get("exp", False),
                noman=p.get("noman", False),
                autoreconf=p.get("autoreconf", False),
                cgo=p.get("cgo", False),
                gem_git=p.get("gem_git", False),
                gpkg=p.get("gpkg", "."),
                npmbin=p.get("npmbin", ""),
                entry=p.get("entry", "cli.js"),
                share=share,
                assets=p.get("assets", {}),
                bundle=p.get("bundle", {}),
                man1=p.get("man1", False),
                build_cmd=p.get("build_cmd", "true"),
                build_env=p.get("build_env", []),
                rustflags=p.get("rustflags", ""),
                install_cmd=p.get("install_cmd", "%make_install"),
                script_src=p.get("script_src", {}),
                pbr_exclude=p.get("pbr_exclude", []),
                extra_files=p.get("extra_files", []),
                topdir=p.get("topdir", ""),
                prep_extra=p.get("prep_extra", ""),
                release=p.get("release", 1),
                license_files=p.get("license_files", []),
                noarch=p.get("noarch", False),
                provides=p.get("provides", []),
                obsoletes=p.get("obsoletes", []),
                cmake_args=p.get("cmake_args", ""),
            )
        )

    return PkgsFile(project=data.get("project", {}), packages=packages)


def make_meta(pkgs: PkgsFile) -> dict[str, Package]:
    """Create name-to-Package mapping.

    Args:
        pkgs: Loaded package definitions.

    Returns:
        Dictionary mapping package names to Package objects.
    """
    return {p.name: p for p in pkgs.packages}


def esc(s: str) -> str:
    """Escape string for spec (currently passthrough)."""
    return s


def esc_pct(s: str) -> str:
    """Escape percent signs for RPM spec."""
    return s.replace("%", "%%")


def header(m: Package, ver: str) -> list[str]:
    """Generate spec header lines.

    Args:
        m: Package metadata.
        ver: Version string.

    Returns:
        List of header lines.
    """
    lic = m.license
    fixme = ""
    if lic.endswith("?"):
        lic = lic.rstrip("?")
        fixme = "# FIXME: проверить лицензию"

    url_map = {
        "github": f"https://github.com/{m.slug}",
        "codeberg": f"https://codeberg.org/{m.slug}",
        "gitlab": f"https://gitlab.com/{m.slug}",
        "pypi": f"https://pypi.org/project/{m.pkg or m.name}",
        "npm": f"https://www.npmjs.com/package/{m.pkg or m.name}",
    }
    url = url_map.get(m.host, m.url or "https://example.com")

    srcs = ["Source0:        %{name}-%{version}.tar.gz"]
    if m.eco == "prebuilt":
        # Официальные release-ассеты (по одному архиву на архитектуру) —
        # оба попадают в SRPM, %install выбирает нужный по %{_arch}.
        srcs = [
            f"Source{i}:        {asset}"
            for i, asset in enumerate(m.assets.values())
        ]
    elif m.eco == "cargo":
        srcs.append("Source1:        %{name}-vendor-%{version}.tar.gz")
    elif m.eco in ("go", "npm"):
        srcs.append("Source1:        %{name}-node-vendor-%{version}.tar.gz")
    elif m.eco == "haskell":
        srcs.append("Source1:        %{name}-vendor-%{version}.tar.gz")

    lines = [
        f"Name:           {m.name}",
        f"Version:        {ver}",
        f"Release:        {m.release}%{{?dist}}",
        f"Summary:        {esc(m.summary or m.name)}",
    ]

    if m.exp:
        lines.append(
            "# ВНИМАНИЕ: экспериментальная сборка, может падать на отдельных архитектурах"
        )
    if fixme:
        lines.append(fixme)

    lines += ["", f"License:        {lic}", f"URL:            {url}"] + srcs
    lines.append("%global debug_package %{nil}")
    lines.append("%global _unpackaged_files_terminate_build 0")
    if m.eco == "prebuilt" and m.bundle:
        # Внутри бандла лежат свои Qt-библиотеки. Без этих двух строк rpm
        # объявит их в Provides (перебьёт системный Qt у пользователя) и
        # потребует в Requires сам у себя. Реальные внешние зависимости
        # перечислены в req пакета.
        dest = m.bundle.get("dest", "/opt/%{name}")
        lines.append(f"%global __provides_exclude_from ^{dest}/.*$")
        lines.append(f"%global __requires_exclude_from ^{dest}/.*$")
    lines.append("")

    return lines


def prep(m: Package) -> str:
    """Generate %prep section.

    Args:
        m: Package metadata.

    Returns:
        %prep section content.
    """
    import os

    d = os.environ.get("CANDY_TOPDIR") or m.topdir
    if not d:
        tag = m.tagp + "%{version}"
        d_map = {"gitlab": f"%{{name}}-{tag}", "npm": "package"}
        d = d_map.get(m.host, "%{name}-%{version}")

    n = "-N" if m.eco in ("cargo", "go") else "-p1"
    extra = " -a1" if m.eco in ("cargo", "go", "npm") else ""

    out = [f"%prep\n%autosetup {n}{extra} -n {d}"]
    if getattr(m, "prep_extra", ""):
        for cmd in m.prep_extra.splitlines():
            if cmd.strip():
                out.append(cmd)
    return "\n".join(out)


def add_br_req(out: list[str], br: list[str], req: list[str]) -> None:
    """Add BuildRequires and Requires lines."""
    out.extend([f"BuildRequires:  {x}" for x in br])
    out.extend([f"Requires:       {x}" for x in req])


def body_script(m: Package, br: list[str], req: list[str]) -> str:
    """Generate body for script ecosystem."""
    extra_br_map: dict[str, list[str]] = {
        "perl": [],
        "ruby": [],
        "bash": [],
        "sh": ["coreutils"],
        "zsh": [],
        "pwsh": [],
        "python3": [],
    }
    br = br + extra_br_map.get(m.interp, [])

    out = ["BuildArch:      noarch"]
    add_br_req(out, br, req)
    out += [
        "",
        prep(m),
        "",
        "%build",
        "# чистый скрипт, сборка не требуется",
        "",
        "%install",
    ]

    targets = m.files
    import os

    p_ = os.environ.get("CANDY_FILELIST_PATH", "")
    fl: list[str] = []
    if p_ and os.path.exists(p_):
        fl = [l for l in Path(p_).read_text().split("\n") if l]

    for f in targets:
        base = f.split("/")[-1]
        if fl:
            exact = [l for l in fl if l == f or l.endswith("/" + base)]
            if exact:
                f = exact[0]
            else:
                stem = base.rsplit(".", 1)[0]
                fuzzy = [l for l in fl if stem in l.split("/")[-1]]
                if fuzzy:
                    out.append(f"# AUTO-FIXED: {base} -> {fuzzy[0]}")
                    f = fuzzy[0]
                else:
                    out.append(f"# WARNING: '{base}' нет в тарболе — пропущено")
                    continue
        out.append(f"install -Dpm0755 {f} %{{buildroot}}%{{_bindir}}/{base}")

    if m.share:
        src = m.share.src
        base = src.rstrip("/").split("/")[-1]
        if base != "." and "." in base and not src.endswith("/"):
            out += [f"install -Dpm0644 {src} %{{buildroot}}{m.share.dst}/{base}"]
        else:
            out += [
                f"mkdir -p %{{buildroot}}{m.share.dst}",
                f"cp -r {src}/. %{{buildroot}}{m.share.dst}/",
            ]

    out += ["", "%files", "%license LICENSE* COPYRIGHT*", "%doc README*"]
    for f in targets:
        out.append(f"%{{_bindir}}/{f.split('/')[-1]}")
    if m.share:
        out.append(m.share.dst)

    return "\n".join(out) + "\n"


def body_python_pkg(m: Package, br: list[str], req: list[str]) -> str:
    """Generate body for python-pkg ecosystem."""
    br = ["python3-devel", "pyproject-rpm-macros"] + br
    out: list[str] = []
    add_br_req(out, br, req)

    out += ["", "%generate_buildrequires"]
    for dep in m.pbr_exclude:
        out.append(f"%pyproject_patch_dependency {dep}:ignore")
    out += [
        "%pyproject_buildrequires",
        "",
        prep(m),
        "",
        "%build",
    ]
    if m.build_env:
        out += [f"export {e}" for e in m.build_env]
    if m.build_cmd != "true":
        out.append(m.build_cmd)
    out += [
        "%pyproject_wheel",
        "",
        "%install",
        "%pyproject_install",
        "%pyproject_save_files -l '*'",
        "",
        "%files -f %{pyproject_files}",
    ] + m.extra_files

    return "\n".join(out) + "\n"


def body_python_script(m: Package, br: list[str], req: list[str]) -> str:
    """Generate body for python-script ecosystem."""
    br = ["python3"] + br
    out = ["BuildArch:      noarch"]
    add_br_req(out, br, req)
    out.append("Requires:       python3")
    out += [
        "",
        prep(m),
        "",
        "%build",
        "# интерпретируемый модуль, сборки нет",
        "",
        "%install",
    ]

    if m.moddir:
        out += [
            "mkdir -p %{buildroot}%{python3_sitelib}",
            f"cp -r {m.moddir} %{{buildroot}}%{{python3_sitelib}}/",
        ]

    for b in m.bins:
        src = m.script_src.get(b) or (
            b if not m.moddir else f"{m.moddir.rstrip('/')}/{b}"
        )
        out.append(f"install -Dpm0755 {src} %{{buildroot}}%{{_bindir}}/{b}")

    out += ["", "%files", "%license LICENSE*", "%doc README*"]
    if m.moddir:
        out.append("%{python3_sitelib}/" + m.moddir.strip("/") + "/")
    for b in m.bins:
        out.append(f"%{{_bindir}}/{b}")

    return "\n".join(out) + "\n"


# Флаги сборки Rust по умолчанию.
#
# cargo-rpm-macros подставляет %{build_rustflags}, а это у Fedora
# "-Copt-level=3 -Cdebuginfo=2 -Ccodegen-units=1 ...".  Для наших пакетов
# обе дефолтные цифры неудачны:
#
#   -Cdebuginfo=2   мы ставим %global debug_package %{nil}, то есть
#                   отладочные пакеты не собираются вовсе.  rustc честно
#                   генерирует DWARF, rpmbuild его выбрасывает — чистая
#                   потеря времени и места на 90 из 93 cargo-пакетов.
#
#   -Ccodegen-units=1  отключает параллелизм внутри крейта.  Сборщики COPR
#                   дают 4 ядра (cargo build -j4), и на финальном крейте
#                   три из них простаивают: zellij 161 мин, rainfrog 96 мин
#                   на ОДНУ компиляцию.
#
# Размен: codegen-units=16 даёт бинарь на единицы процентов медленнее —
# для TUI-утилит это несущественно, а время сборки сокращается кратно.
# Переопределяется на уровне пакета полем rustflags в pkgs.json.
CARGO_DEFAULT_RUSTFLAGS = "-Cdebuginfo=0 -Ccodegen-units=16"


def body_cargo(m: Package, br: list[str], req: list[str]) -> str:
    """Generate body for cargo ecosystem."""
    br = ["cargo", "rust", "gcc", "gcc-c++", "cargo-rpm-macros"] + br
    out: list[str] = []
    rustflags = m.rustflags
    if CARGO_DEFAULT_RUSTFLAGS not in rustflags:
        # Пакетные флаги идут последними: у rustc побеждает последнее
        # вхождение -C, поэтому пакет всегда может перебить общий дефолт.
        rustflags = (CARGO_DEFAULT_RUSTFLAGS + " " + rustflags).strip()
    m = replace(m, rustflags=rustflags)
    if m.rustflags:
        # cargo-rpm-macros заставляет %{__cargo} ставить RUSTFLAGS='%{build_rustflags}',
        # поэтому build_env RUSTFLAGS бесполезен; добавляем флаги через переопределение
        # %{__cargo} (расширение %{build_rustflags} остаётся нетронутым).
        out.append(
            "%global __cargo /usr/bin/env CARGO_HOME=.cargo "
            f"RUSTC_BOOTSTRAP=1 RUSTFLAGS='%{{build_rustflags}} {m.rustflags}' /usr/bin/cargo"
        )
        out.append("")
    add_br_req(out, br, req)

    cd_b = f"cd {m.cdir}\n" if m.cdir else ""
    envs = "".join(f"export {e}\n" for e in m.build_env)

    # git-зависимости: make-srpm сохранил git+ source-блоки из `cargo vendor`,
    # %cargo_prep пишет .cargo/config.toml только под crates.io — дописываем
    out += ["", prep(m), "%cargo_prep -v vendor"]
    import os

    gc = os.environ.get("CANDY_CARGO_GITCONF", "")
    if gc and Path(gc).is_file():
        frag = Path(gc).read_text().strip()
        if frag:
            out += ["cat >> .cargo/config.toml <<'CANDY_CARGO_EOF'", frag, "CANDY_CARGO_EOF"]
    out += [
        "",
        "%build",
        cd_b + envs + "%cargo_build",
        "",
        "%install",
        cd_b + envs + (m.install_cmd if m.install_cmd != "%make_install" else "%cargo_install"),
        "rm -rf %{buildroot}%{_datadir}/cargo",
        "",
        "%files",
        "%license LICENSE* COPYRIGHT*",
        "%doc README*",
    ]

    for b in m.bins or ["%{name}"]:
        out.append(f"%{{_bindir}}/{b}")

    return "\n".join(out) + "\n"


def body_go(m: Package, br: list[str], req: list[str]) -> str:
    """Generate body for Go ecosystem."""
    br = ["golang"] + br
    out: list[str] = []
    add_br_req(out, br, req)

    bins = m.bins or ["%{name}"]
    cgo = "" if m.cgo else "export CGO_ENABLED=0"
    # `go build -o X` при уже существующем каталоге X кладёт бинарь ВНУТРЬ
    # него, а не создаёт файл X. Так падал dive (сборки 11390032 и 11399379,
    # все 8 chroot'ов): в корне wagoodman/dive есть каталог `dive`, и %install
    # получал каталог вместо файла — "install: omitting directory 'dive'".
    # Собираем в отдельный каталог: имя бинаря больше не может столкнуться с
    # содержимым апстримного архива.
    outdir = ".candy-out"

    out += [
        "",
        prep(m),
        "",
        "%build",
        # Distro Go can default to local-only; honor upstream's go/toolchain
        # directive while retaining the vendored dependency graph.
        "export GOTOOLCHAIN=auto",
        "export GOFLAGS='-mod=vendor'",
        cgo,
        "export GOPATH=$(mktemp -d)",
        "export GOCACHE=$GOPATH/cache",
        f"mkdir -p {outdir}",
        f"go build -trimpath -ldflags '-s -w' -o {outdir}/{bins[0]} {m.gpkg}",
        "",
        "%install",
    ]

    for b in bins:
        out.append(f"install -Dpm0755 {outdir}/{b} %{{buildroot}}%{{_bindir}}/{b}")

    out += ["", "%files", "%license LICENSE*", "%doc README*"]
    for b in bins:
        out.append(f"%{{_bindir}}/{b}")

    return "\n".join(out) + "\n"


def body_npm(m: Package, br: list[str], req: list[str]) -> str:
    """Generate body for npm ecosystem."""
    br = ["nodejs"] + br
    out = ["BuildArch:      noarch"]
    add_br_req(out, br, req)

    name = m.name
    libdir = "%{_prefix}/lib/" + name
    nb = m.npmbin or name

    out += [
        "",
        prep(m),
        "",
        "%build",
        "# bundled node_modules, сборка не требуется",
        "",
        "%install",
        f"mkdir -p %{{buildroot}}{libdir}",
        f"cp -a . %{{buildroot}}{libdir}/",
    ]

    if nb:
        out.append("mkdir -p %{buildroot}%{_bindir}")
        out.append(f"ln -sf ../lib/{name}/{m.entry} %{{buildroot}}%{{_bindir}}/{nb}")

    out += ["", "%files", "%license LICENSE*", "%doc README*", libdir]
    if nb:
        out.append(f"%{{_bindir}}/{nb}")

    return "\n".join(out) + "\n"


def mkdir_bindir() -> str:
    return "mkdir -p %{buildroot}%{_bindir}"


def install_bin(m: Package) -> str:
    bins = m.bins or ["%{name}"]
    return "\n".join(
        f"install -Dpm0755 {b} %{{buildroot}}%{{_bindir}}/{b}"
        for b in bins
    )


def body_haskell(m: Package, br: list[str], req: list[str]) -> str:
    """Generate body for Haskell (cabal) ecosystem."""
    br = ["ghc", "ghc-rpm-macros"] + br
    out: list[str] = []
    add_br_req(out, br, req)

    out += ["", prep(m), "", "%build"]
    cd_b = f"cd {m.cdir}\n" if m.cdir else ""
    envs = "".join(f"export {e}\n" for e in m.build_env)
    out += [cd_b + envs + "cabal v2-build --offline --enable-tests 2>/dev/null || cabal v2-build --offline",
            "", "%install",
            cd_b + envs + mkdir_bindir(),
            cd_b + envs + install_bin(m)]

    out += ["", "%files", "%license LICENSE*", "%doc README*"]
    for b in m.bins or ["%{name}"]:
        out.append(f"%{{_bindir}}/{b}")
    return "\n".join(out) + "\n"


def body_gem(m: Package, br: list[str], req: list[str]) -> str:
    """Generate body for gem ecosystem."""
    br = ["ruby(release)", "rubygems-devel", "ruby"] + br
    out: list[str] = []
    add_br_req(out, br, req)

    # %global gem_name обязательно в шапке (до %prep): внутри %build
    # макрос не виден при разворачивании %install, и %gem_install
    # получает литеральный '%{gem_name}'.
    out.append(f"%global gem_name {m.name}")

    out += ["", prep(m), "", "%build"]
    if m.gem_git:
        out.append(
            "git init -q . && git config user.email b@b.c && git config user.name b && git add -A && git commit -qm init"
        )
    out += [
        "# Create missing files referenced by gemspec",
        "for f in man/*.1 zsh/_*; do [ -f \"$f\" ] || touch \"$f\" 2>/dev/null || :; done",
        "gem build *.gemspec",
        "",
        "%install",
        # Без -d макрос кладёт файлы в ./usr (cwd-relative) и НЕ переносит их
        # в %{buildroot} → %files падает с "Directory not found".
        "%gem_install -d %{buildroot}",
        "",
        "%files",
        "%license LICENSE*",
        "%dir %{gem_dir}",
        "%{gem_dir}/**",
        "%exclude %{gem_cache}",
    ]
    for b in m.bins or [m.name]:
        out.append(f"%{{_bindir}}/{b}")

    return "\n".join(out) + "\n"


def body_c(m: Package, br: list[str], req: list[str]) -> str:
    """Generate body for C ecosystems."""
    eco = m.eco

    if eco == "c-autotools":
        br = ["gcc", "make"] + br
        boot = ""
        if m.autoreconf:
            br += ["autoconf", "automake", "gettext", "libtool"]
            boot = "autoreconf -vfi\n"

        out: list[str] = []
        add_br_req(out, br, req)
        out += [
            "",
            prep(m),
            "",
            "%build",
            'export CFLAGS="${CFLAGS:-$RPM_OPT_FLAGS} -Wno-error=format-security"',
            *(f"export {e}" for e in m.build_env),
            boot + "%configure",
            "%make_build",
            "",
            "%install",
            "%make_install",
            "find %{buildroot} -name '*.la' -delete",
            "",
            "%files",
            f"%{{_bindir}}/{m.name}",
            "%{_mandir}/*",
        ]

    elif eco == "c-cmake":
        br = ["cmake", "gcc-c++"] + br
        out = []
        add_br_req(out, br, req)
        cmake_line = "%cmake"
        if m.cmake_args.strip():
            cmake_line += " " + m.cmake_args.strip()
        out += [
            "",
            prep(m),
            "",
            "%build",
            'export CFLAGS="${CFLAGS:-$RPM_OPT_FLAGS} -Wno-error=format-security"',
            *(f"export {e}" for e in m.build_env),
            cmake_line,
            "%cmake_build",
            "",
            "%install",
            "%cmake_install",
            "",
            "%files",
            "%{_bindir}/*",
        ]
        if not m.noman:
            out.append("%{_mandir}/*")

    else:  # c-make
        br = ["gcc", "make"] + br
        out = []
        add_br_req(out, br, req)
        out += [
            "",
            prep(m),
            "",
            "%build",
            'export CFLAGS="${CFLAGS:-$RPM_OPT_FLAGS} -Wno-error=format-security"',
            *(f"export {e}" for e in m.build_env),
            "%make_build",
            "",
            "%install",
            m.install_cmd,
            "",
            "%files",
            f"%{{_bindir}}/{m.bins[0] if m.bins else m.name}",
        ]
        if not m.noman:
            out.append("%{_mandir}/*")

    return "\n".join(out) + "\n"


def body_nim(m: Package, br: list[str], req: list[str]) -> str:
    """Generate body for Nim ecosystem."""
    br = ["nim"] + br
    out: list[str] = []
    add_br_req(out, br, req)

    cmd = m.build_cmd or f"nim c -d:release --out:{m.name} src/{m.name}.nim"
    out += [
        "",
        prep(m),
        "",
        "%build",
        cmd,
        "",
        "%install",
        f"install -Dpm0755 {m.name} %{{buildroot}}%{{_bindir}}/{m.name}",
        "",
        "%files",
        "%license LICENSE*",
        f"%{{_bindir}}/{m.name}",
    ]

    return "\n".join(out) + "\n"


def body_meson(m: Package, br: list[str], req: list[str]) -> str:
    """Generate body for Meson ecosystem."""
    br = ["meson", "gcc"] + br
    out: list[str] = []
    add_br_req(out, br, req)
    out += [
        "",
        prep(m),
        "",
        "%build",
        "%meson",
        "%meson_build",
        "",
        "%install",
        "%meson_install",
        "",
        "%files",
        "%{_bindir}/*",
    ]

    return "\n".join(out) + "\n"


def body_zig(m: Package, br: list[str], req: list[str]) -> str:
    """Generate body for Zig ecosystem."""
    out: list[str] = []
    add_br_req(out, ["zig"] + br, req)
    out += [
        "",
        prep(m),
        "",
        "%build",
        "zig build -Doptimize=ReleaseSafe",
        "",
        "%install",
        "mkdir -p %{buildroot}%{_bindir}",
        "cp -r zig-out/bin/. %{buildroot}%{_bindir}/",
        "",
        "%files",
        "%license LICENSE*",
        "%doc README*",
    ]

    for b in m.bins or ["%{name}"]:
        out.append(f"%{{_bindir}}/{b}")

    return "\n".join(out) + "\n"


def body_prebuilt(m: Package, br: list[str], req: list[str]) -> str:
    """Generate body for prebuilt (official release-asset) ecosystem.

    Сборка из исходников не выполняется и сеть в buildroot не нужна: все
    апстрим-архивы лежат внутри SRPM как SourceN, а %install выбирает нужный
    по %{_arch}. Два режима:

      * одиночный бинарь — архив содержит исполняемый файл и LICENSE рядом;
      * bundle — приложение приезжает каталогом (Qt-бандл со своими .so).
        Бинарь ищет библиотеки через RUNPATH $ORIGIN/usr/lib, поэтому дерево
        переносится в dest как есть, а в %{_bindir} кладутся обёртки.
    """
    out: list[str] = []
    add_br_req(out, br or [], req or [])
    top = m.topdir or "%{name}-%{version}"
    case_lines = ["case %{_arch} in"]
    for i, (arch, _) in enumerate(m.assets.items()):
        case_lines.append(f'  {arch}) T="%{{SOURCE{i}}}";;')
    case_lines += [
        '  *) echo "%{name}: unsupported arch %{_arch}" >&2; exit 1;;',
        "esac",
    ]
    unpack = (
        'unzip -qq "$T" -d "$TMPD"'
        if any(a.endswith(".zip") for a in m.assets.values())
        else 'tar -xzf "$T" -C "$TMPD"'
    )

    out += [
        "",
        "%prep",
        "# официальный prebuilt-ассет из апстрим-релиза — сборка из исходников",
        "# не выполняется, сеть в buildroot не используется",
        "",
        "%build",
        "# сборка не требуется: готовый бинарник из официального релиза",
        "",
        "%install",
        "mkdir -p %{buildroot}%{_bindir}",
        *case_lines,
        "TMPD=$(mktemp -d)",
        unpack,
    ]

    if m.bundle:
        b = m.bundle
        dest = b.get("dest", "/opt/%{name}")
        root = b.get("root") or top
        out += [
            f"mkdir -p %{{buildroot}}{dest}",
            f'cp -a "$TMPD/{root}/." %{{buildroot}}{dest}/',
        ]
        for exe in b.get("exec", []):
            out += [
                f"cat > %{{buildroot}}%{{_bindir}}/{exe} <<'CANDY_WRAPPER'",
                "#!/bin/sh",
                f'exec {dest}/{exe} "$@"',
                "CANDY_WRAPPER",
                f"chmod 0755 %{{buildroot}}%{{_bindir}}/{exe}",
            ]
        if b.get("icon"):
            out.append(
                f"install -Dm0644 \"$TMPD/{root}/{b['icon']}\" "
                f"%{{buildroot}}%{{_datadir}}/icons/hicolor/256x256/apps/%{{name}}.png"
            )
        d = b.get("desktop")
        if d:
            # %% — иначе rpm съест %U как макрос ещё при разборе спеки
            out += [
                "mkdir -p %{buildroot}%{_datadir}/applications",
                "cat > %{buildroot}%{_datadir}/applications/%{name}.desktop <<'CANDY_DESKTOP'",
                "[Desktop Entry]",
                "Type=Application",
                f"Name={d.get('name', m.name)}",
                f"Comment={d.get('comment', m.summary or m.name)}",
                f"Exec={dest}/{d.get('exec', b.get('exec', [m.name])[0])} %%U",
                "Icon=%{name}",
                f"Terminal={'true' if d.get('terminal') else 'false'}",
                f"Categories={d.get('categories', 'Utility;')}",
                f"StartupWMClass={d.get('wmclass', m.name)}",
                "CANDY_DESKTOP",
            ]
        out += ['rm -rf "$TMPD"', "", "%files"]
        for exe in b.get("exec", []):
            out.append(f"%{{_bindir}}/{exe}")
        out.append(dest)
        if d:
            out.append("%{_datadir}/applications/%{name}.desktop")
        if b.get("icon"):
            out.append("%{_datadir}/icons/hicolor/256x256/apps/%{name}.png")
        if b.get("license_in_bundle"):
            out.append(f"%license {dest}/{b['license_in_bundle']}")
        return "\n".join(out) + "\n"

    out.append(
        f'install -Dm0755 "$TMPD/{top}/%{{name}}" %{{buildroot}}%{{_bindir}}/%{{name}}'
    )
    if m.man1:
        out.append(
            f'install -Dm0644 "$TMPD/{top}/man/%{{name}}.1" %{{buildroot}}%{{_mandir}}/man1/%{{name}}.1'
        )
    else:
        out.append(f'rm -f "$TMPD/{top}/man/%{{name}}.1" || :')
    out.append(
        f'install -Dm0644 "$TMPD/{top}/LICENSE" %{{buildroot}}%{{_licensedir}}/%{{name}}/LICENSE'
    )
    out += ['rm -rf "$TMPD"', "", "%files"]
    for b2 in m.bins or ["%{name}"]:
        out.append(f"%{{_bindir}}/{b2}")
    out.append("%{_licensedir}/%{name}")
    if m.man1:
        out.append("%{_mandir}/man1/%{name}.1*")

    return "\n".join(out) + "\n"


def body_custom(m: Package, br: list[str], req: list[str]) -> str:
    """Generate body for custom ecosystem."""
    out: list[str] = []
    add_br_req(out, br, req)
    out += [
        "",
        prep(m),
        "",
        "%build",
        m.build_cmd,
        "",
        "%install",
    ]

    for b in m.bins or []:
        out.append(f"install -Dpm0755 {b} %{{buildroot}}%{{_bindir}}/{b}")

    if m.share:
        src = m.share.src
        base = src.rstrip("/").split("/")[-1]
        if base != "." and "." in base and not src.endswith("/"):
            out += [f"install -Dpm0644 {src} %{{buildroot}}{m.share.dst}/{base}"]
        else:
            out += [
                f"mkdir -p %{{buildroot}}{m.share.dst}",
                f"cp -r {src}/. %{{buildroot}}{m.share.dst}/",
            ]

    out += ["", "%files", "%license LICENSE* COPYRIGHT*", "%doc README*"]
    for b in m.bins or []:
        out.append(f"%{{_bindir}}/{b}")
    if m.share:
        out.append(m.share.dst)

    return "\n".join(out) + "\n"


# Ecosystem body generators
smp_heavies = ("cargo", "go", "npm", "haskell")

def add_smp(m):
    return ["%global _smp_ncpus_max 2   # крупный вендор: меньше параллелизма = меньше пик диска, квота не рвётся", ""] if m.eco in smp_heavies else []

BODIES: dict[str, Any] = {
    "script": body_script,
    "python-pkg": body_python_pkg,
    "python-script": body_python_script,
    "cargo": body_cargo,
    "go": body_go,
    "npm": body_npm,
    "gem": body_gem,
    "c-autotools": body_c,
    "c-cmake": body_c,
    "c-make": body_c,
    "nim": body_nim,
    "meson": body_meson,
    "custom": body_custom,
    "zig": body_zig,
    "haskell": body_haskell,
    "prebuilt": body_prebuilt,
}


def render(name: str, ver: str, meta: dict[str, Package]) -> str:
    """Render complete RPM spec for a package.

    Args:
        name: Package name.
        ver: Version string.
        meta: Package metadata dictionary.

    Returns:
        Complete RPM spec content.

    Raises:
        KeyError: If package not found in metadata.
    """
    m = meta[name]
    head_lines = header(m, ver)
    br = list(m.br)
    req = list(m.req)

    body_fn = BODIES.get(m.eco)
    if body_fn is None:
        raise ValueError(f"Unknown ecosystem: {m.eco}")
    body = body_fn(m, br, req)

    desc = m.summary or name
    note = m.note
    today = (
        datetime.datetime.now(tz=datetime.timezone.utc).date().strftime("%a %b %d %Y")
    )

    # License installation
    lic_inst = (
        "\nmkdir -p %{buildroot}%{_licensedir}/%{name}\n"
        "for f in LICENSE* LICEN[CS]E.MD COPYING* COPYRIGHT* NOTICE*; do "
        '[ -e "$f" ] && cp -p "$f" %{buildroot}%{_licensedir}/%{name}/ || true; done'
    )

    if "\n%files" in body:
        body = body.replace("\n%files", lic_inst + "\n%files", 1)

    body = re.sub(r"^%license .*$", "%{_licensedir}/%{name}", body, flags=re.MULTILINE)
    body = re.sub(r"^%doc .*$", "", body, flags=re.MULTILINE)

    # Split tags and sections
    tags, _, secs = body.partition("\n%prep")
    if _:
        secs = "%prep" + secs
    else:
        tags, secs = body, ""

    # Дополнительные теги из pkgs.json: noarch (BuildArch) и provides.
    # body уже может содержать BuildArch (python-script) — не дублируем.
    extra_tags = []
    if m.noarch and "BuildArch" not in tags:
        extra_tags.append("BuildArch:      noarch")
    extra_tags += [f"Provides:       {p}" for p in m.provides]
    # Obsoletes нужен при переименовании пакета: без него у уже
    # установивших старое имя обновление не подхватится, а два пакета
    # начнут конфликтовать за одни и те же файлы.
    extra_tags += [f"Obsoletes:      {o}" for o in m.obsoletes]
    if extra_tags:
        tags = "\n".join(extra_tags) + "\n" + tags

    parts = ["\n".join(head_lines), "", tags.strip()]

    if note:
        parts += ["", f"# NOTE: {esc_pct(note)}"]

    desc_block = [esc_pct(desc), ""]
    if m.url:
        desc_block += [
            "Официальный способ установки от апстрима / Upstream official install method:",
            f"  {esc_pct(m.url)}",
            "",
        ]

    desc_block += [
        "ВНИМАНИЕ: пакет из неофициального стороннего репозитория arcticlore/candy.",
        "Репозиторий в активной разработке — возможны поломки и резкие изменения.",
        "Помидорами не кидайтесь, лучше заводите issue.",
        "",
        "WARNING: this package comes from an UNOFFICIAL third-party repository",
        "(arcticlore/candy). Work-in-progress: expect breakage and sudden changes.",
        "Don't throw tomatoes - file issues instead.",
    ]

    parts += ["", "%description"] + desc_block

    if secs and m.license_files:
        # Упаковка лицензии по текущей схеме репо: файл уже скопирован в
        # %{_licensedir}/%{name} ручным циклом в %install (lic_inst), а %files
        # указывает на скопированный файл через директиву %license. Вставляется
        # после regex-замены %license, чтобы директива не была перезаписана.
        sec_lines = secs.split("\n")
        for idx, ln in enumerate(sec_lines):
            if ln.startswith("%files"):
                sec_lines[idx + 1:idx + 1] = [
                    f"%license %{{_licensedir}}/%{{name}}/{fn}"
                    for fn in m.license_files
                ]
                break
        secs = "\n".join(sec_lines)

    if secs:
        parts += ["", secs.rstrip()]

    parts += [
        "",
        "%changelog",
        f"* {today} candy-bot <candy@localhost> - {ver}-1",
        "- Автосборка из апстрим-релиза (terminal-eye-candy pipeline)",
        "",
    ]

    return "\n".join(parts)


def main() -> None:
    """Main entry point."""
    ap = argparse.ArgumentParser(description="RPM spec generator")
    ap.add_argument("name", nargs="?")
    ap.add_argument("version", nargs="?", default="0")
    ap.add_argument("--all", action="store_true", help="Generate all specs")
    ap.add_argument("--list", action="store_true", help="List package names")
    a = ap.parse_args()

    root = Path(__file__).resolve().parent.parent
    pkgs = load_pkgs(root / "pkgs.json")
    meta = make_meta(pkgs)

    if a.list:
        print("\n".join(meta.keys()))
        return

    if a.all:
        out_dir = root / "SPECS"
        out_dir.mkdir(exist_ok=True)
        ok = bad = 0
        state_path = root / "state" / "state.json"
        state = {}
        if state_path.exists():
            try:
                state = json.loads(state_path.read_text())
            except Exception:
                pass
        for n, m in meta.items():
            if not m.is_enabled():
                continue
            try:
                ver = state.get(n, {}).get("ver", "0")
                (out_dir / f"{n}.spec").write_text(render(n, ver, meta))
                ok += 1
            except (KeyError, ValueError, OSError) as e:
                print(f"[FAIL] {n}: {e}", file=sys.stderr)
                bad += 1
        print(f"сгенерировано: {ok}, ошибок: {bad}")
        return

    if not a.name:
        ap.error("нужен NAME или --all/--list")

    sys.stdout.write(render(a.name, a.version, meta))


if __name__ == "__main__":
    main()
