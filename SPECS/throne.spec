Name:           throne
Version:        1.5.1
Release:        2%{?dist}
Summary:        Графический клиент прокси на Qt6 (sing-box и Xray)

License:        GPL-3.0-or-later
URL:            https://github.com/throneproj/Throne
Source0:        Throne-%{version}-linux-amd64.zip
Source1:        Throne-%{version}-linux-arm64.zip
%global debug_package %{nil}
%global _unpackaged_files_terminate_build 0
%global __provides_exclude_from ^/opt/Throne/.*$
%global __requires_exclude_from ^/opt/Throne/.*$


Provides:       Throne = %{version}-%{release}
Obsoletes:      Throne < %{version}-%{release}
BuildRequires:  unzip
Requires:       dbus-libs
Requires:       fontconfig
Requires:       freetype
Requires:       glib2
Requires:       libX11
Requires:       libX11-xcb
Requires:       libglvnd-egl
Requires:       libglvnd-glx
Requires:       libxcb
Requires:       libxkbcommon
Requires:       libstdc++
Requires:       libgcc

# NOTE: Release=2 обязателен: последний опубликованный Throne — 1.5.1-1, а Obsoletes: Throne < %%{version}-%%{release} при release=1 дал бы 'Throne < 1.5.1-1', что НЕ покрывает установленный 1.5.1-1.

%description
Графический клиент прокси на Qt6 (sing-box и Xray)

ВНИМАНИЕ: пакет из неофициального стороннего репозитория arcticlore/candy.
Репозиторий в активной разработке — возможны поломки и резкие изменения.
Помидорами не кидайтесь, лучше заводите issue.

WARNING: this package comes from an UNOFFICIAL third-party repository
(arcticlore/candy). Work-in-progress: expect breakage and sudden changes.
Don't throw tomatoes - file issues instead.

%prep
# официальный prebuilt-ассет из апстрим-релиза — сборка из исходников
# не выполняется, сеть в buildroot не используется

%build
# сборка не требуется: готовый бинарник из официального релиза

%install
mkdir -p %{buildroot}%{_bindir}
case %{_arch} in
  x86_64) T="%{SOURCE0}";;
  aarch64) T="%{SOURCE1}";;
  *) echo "%{name}: unsupported arch %{_arch}" >&2; exit 1;;
esac
TMPD=$(mktemp -d)
unzip -qq "$T" -d "$TMPD"
mkdir -p %{buildroot}/opt/Throne
cp -a "$TMPD/Throne/." %{buildroot}/opt/Throne/
cat > %{buildroot}%{_bindir}/Throne <<'CANDY_WRAPPER'
#!/bin/sh
exec /opt/Throne/Throne "$@"
CANDY_WRAPPER
chmod 0755 %{buildroot}%{_bindir}/Throne
cat > %{buildroot}%{_bindir}/thronectl <<'CANDY_WRAPPER'
#!/bin/sh
exec /opt/Throne/thronectl "$@"
CANDY_WRAPPER
chmod 0755 %{buildroot}%{_bindir}/thronectl
install -Dm0644 "$TMPD/Throne/Throne.png" %{buildroot}%{_datadir}/icons/hicolor/256x256/apps/%{name}.png
mkdir -p %{buildroot}%{_datadir}/applications
cat > %{buildroot}%{_datadir}/applications/%{name}.desktop <<'CANDY_DESKTOP'
[Desktop Entry]
Type=Application
Name=Throne
Comment=Клиент прокси (sing-box и Xray)
Exec=/opt/Throne/Throne %%U
Icon=%{name}
Terminal=false
Categories=Network;
StartupWMClass=Throne
CANDY_DESKTOP
rm -rf "$TMPD"

mkdir -p %{buildroot}%{_licensedir}/%{name}
for f in LICENSE* LICEN[CS]E.MD COPYING* COPYRIGHT* NOTICE*; do [ -e "$f" ] && cp -p "$f" %{buildroot}%{_licensedir}/%{name}/ || true; done
%files
%{_bindir}/Throne
%{_bindir}/thronectl
/opt/Throne
%{_datadir}/applications/%{name}.desktop
%{_datadir}/icons/hicolor/256x256/apps/%{name}.png

%changelog
* Fri Jan 01 2027 candy-bot <candy@localhost> - 1.5.1-1
- Автосборка из апстрим-релиза (terminal-eye-candy pipeline)
