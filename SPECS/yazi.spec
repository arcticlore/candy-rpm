Name:           yazi
Version:        26.8.15
Release:        1%{?dist}
Summary:        Blazing fast terminal file manager written in Rust

License:        MIT
URL:            https://github.com/sxyazi/yazi
Source0:        %{name}-%{version}.tar.gz
Source1:        %{name}-vendor-%{version}.tar.gz
%global debug_package %{nil}
%global _unpackaged_files_terminate_build 0


%global __cargo /usr/bin/env CARGO_HOME=.cargo RUSTC_BOOTSTRAP=1 RUSTFLAGS='%{build_rustflags} -Cdebuginfo=0 -Ccodegen-units=16' /usr/bin/cargo

BuildRequires:  cargo
BuildRequires:  rust
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  cargo-rpm-macros
BuildRequires:  cargo-rpm-macros
BuildRequires:  git-core

%description
Blazing fast terminal file manager written in Rust

ВНИМАНИЕ: пакет из неофициального стороннего репозитория arcticlore/candy.
Репозиторий в активной разработке — возможны поломки и резкие изменения.
Помидорами не кидайтесь, лучше заводите issue.

WARNING: this package comes from an UNOFFICIAL third-party repository
(arcticlore/candy). Work-in-progress: expect breakage and sudden changes.
Don't throw tomatoes - file issues instead.

%prep
%autosetup -N -a1 -n %{name}-%{version}
%cargo_prep -v vendor

%build
export VERGEN_GIT_SHA="copr-build"
export YAZI_NO_GITCL="1"
%cargo_build

%install
export VERGEN_GIT_SHA="copr-build"
export YAZI_NO_GITCL="1"
install -Dpm0755 -t %{buildroot}%{_bindir} target/release/yazi target/release/ya
rm -rf %{buildroot}%{_datadir}/cargo

mkdir -p %{buildroot}%{_licensedir}/%{name}
for f in LICENSE* LICEN[CS]E.MD COPYING* COPYRIGHT* NOTICE*; do [ -e "$f" ] && cp -p "$f" %{buildroot}%{_licensedir}/%{name}/ || true; done
%files
%{_licensedir}/%{name}

%{_bindir}/yazi
%{_bindir}/ya

%changelog
* Sat Dec 12 2026 candy-bot <candy@localhost> - 26.8.15-1
- Автосборка из апстрим-релиза (terminal-eye-candy pipeline)
