Name:           CrabFetch
Version:        0.5.5
Release:        1%{?dist}
Summary:        Extremely fast and featureful command-line fetcher

License:        Apache-2.0
URL:            https://github.com/LivacoNew/CrabFetch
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

# NOTE: Cargo.toml объявляет пакет crab-fetch, а команда называется crabfetch — %%cargo_install ставит её под именем из Cargo.toml, поэтому переименовываем (COPR 11433187 падал на File not found).

%description
Extremely fast and featureful command-line fetcher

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
%cargo_build

%install
%cargo_install
mv %{buildroot}%{_bindir}/crab-fetch %{buildroot}%{_bindir}/crabfetch
rm -rf %{buildroot}%{_datadir}/cargo

mkdir -p %{buildroot}%{_licensedir}/%{name}
for f in LICENSE* LICEN[CS]E.MD COPYING* COPYRIGHT* NOTICE*; do [ -e "$f" ] && cp -p "$f" %{buildroot}%{_licensedir}/%{name}/ || true; done
%files
%{_licensedir}/%{name}

%{_bindir}/crabfetch

%changelog
* Thu Dec 17 2026 candy-bot <candy@localhost> - 0.5.5-1
- Автосборка из апстрим-релиза (terminal-eye-candy pipeline)
