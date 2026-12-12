Name:           doggo
Version:        1.4.0
Release:        1%{?dist}
Summary:        Fast command-line DNS client for humans

License:        GPL-3.0-only
URL:            https://github.com/mr-karan/doggo
Source0:        %{name}-%{version}.tar.gz
Source1:        %{name}-node-vendor-%{version}.tar.gz
%global debug_package %{nil}
%global _unpackaged_files_terminate_build 0


BuildRequires:  golang

# NOTE: пин 1.4.0: 1.4.1 требует go 1.27.2, 1.4.2 — go 1.27.3, а в Fedora f44 golang 1.26.11 (f45 1.27.1, rawhide 1.27.4) — сборка падает на go.mod directive. Снять пин, когда golang >= 1.27.3 появится в целевых chroot. Последняя удачная сборка COPR: 11044782 (1.4.0-1).

%description
Fast command-line DNS client for humans

ВНИМАНИЕ: пакет из неофициального стороннего репозитория arcticlore/candy.
Репозиторий в активной разработке — возможны поломки и резкие изменения.
Помидорами не кидайтесь, лучше заводите issue.

WARNING: this package comes from an UNOFFICIAL third-party repository
(arcticlore/candy). Work-in-progress: expect breakage and sudden changes.
Don't throw tomatoes - file issues instead.

%prep
%autosetup -N -a1 -n %{name}-%{version}

%build
export GOTOOLCHAIN=auto
export GOFLAGS='-mod=vendor'
export CGO_ENABLED=0
export GOPATH=$(mktemp -d)
export GOCACHE=$GOPATH/cache
mkdir -p .candy-out
go build -trimpath -ldflags '-s -w' -o .candy-out/doggo ./cmd/doggo

%install
install -Dpm0755 .candy-out/doggo %{buildroot}%{_bindir}/doggo

mkdir -p %{buildroot}%{_licensedir}/%{name}
for f in LICENSE* LICEN[CS]E.MD COPYING* COPYRIGHT* NOTICE*; do [ -e "$f" ] && cp -p "$f" %{buildroot}%{_licensedir}/%{name}/ || true; done
%files
%{_licensedir}/%{name}

%{_bindir}/doggo

%changelog
* Sat Dec 12 2026 candy-bot <candy@localhost> - 1.4.0-1
- Автосборка из апстрим-релиза (terminal-eye-candy pipeline)
