#
# spec file for package kestrel
#
# Copyright (c) 2026 SUSE LLC
#
# All modifications and additions to the file contributed by third parties
# remain the property of their copyright owners, unless otherwise agreed
# upon. The license for this file, and modifications and additions to the
# file, is the same license as for the pristine package itself (unless the
# license for the pristine package is not an Open Source License, in which
# case the license is the MIT License). An "Open Source License" is a
# license that conforms to the Open Source Definition (Version 1.9)
# published by the Open Source Initiative.

# Please submit bugfixes or comments via https://bugs.opensuse.org/
#


Name:           kestrel
# Keep directly above Version: renovate.json5 matches the two lines as a pair.
# renovate: datasource=github-tags depName=sequester0/kestrel
Version:        0.2.1
Release:        0
Summary:        Desktop client for databases, queues and clusters
License:        Apache-2.0 OR MIT
URL:            https://usekestrel.dev
Source0:        https://github.com/sequester0/kestrel/archive/v%{version}/%{name}-%{version}.tar.gz
# Uploaded by tools/kestrel-vendor, which the obs-refresh workflow runs.
Source1:        https://github.com/cbcoutinho/home-cbcoutinho/releases/download/kestrel-vendor-%{version}/kestrel-vendor-%{version}.tar.zst
Source2:        %{name}.desktop
BuildRequires:  cargo >= 1.95
BuildRequires:  desktop-file-utils
BuildRequires:  gcc-c++
BuildRequires:  pkgconfig
BuildRequires:  zstd
BuildRequires:  pkgconfig(dbus-1)
BuildRequires:  pkgconfig(fontconfig)
BuildRequires:  pkgconfig(freetype2)
BuildRequires:  pkgconfig(wayland-client)
BuildRequires:  pkgconfig(x11-xcb)
BuildRequires:  pkgconfig(xcb)
BuildRequires:  pkgconfig(xkbcommon)
BuildRequires:  pkgconfig(xkbcommon-x11)
# Loaded with dlopen, so rpm does not find them.
Requires:       libglvnd
Requires:       libvulkan1
Requires:       libwayland-client0

%description
Kestrel is a native, GPU-rendered desktop client for PostgreSQL, SQL Server,
MySQL, MongoDB, Redis, RabbitMQ, Kubernetes, MinIO and Jenkins. It offers a
SQL console, data browsers, log and terminal views, SSH tunnels and a
read-only mode, and keeps secrets in the system keyring.

%prep
%autosetup -p1 -a1
# Point cargo at the vendored crates.
mkdir -p .cargo
cat > .cargo/config.toml <<EOF
[source.crates-io]
replace-with = "vendored-sources"

[source.vendored-sources]
directory = "vendor"
EOF

%build
# KESTREL_OFFICIAL_BUILD stays unset: it enables the self-updater, which would
# try to replace the packaged binary.
# "dist" is the profile upstream builds its releases with.
cargo build --offline --locked --profile dist -p kestrel

%install
install -D -m0755 target/dist/kestrel %{buildroot}%{_bindir}/%{name}
install -D -m0644 crates/ui/assets/kestrel-logo.svg \
    %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/%{name}.svg
desktop-file-install --dir=%{buildroot}%{_datadir}/applications %{SOURCE2}

%files
%license LICENSE-APACHE LICENSE-MIT
%doc README.md CHANGELOG.md
%{_bindir}/%{name}
%{_datadir}/applications/%{name}.desktop
%dir %{_datadir}/icons/hicolor
%dir %{_datadir}/icons/hicolor/scalable
%dir %{_datadir}/icons/hicolor/scalable/apps
%{_datadir}/icons/hicolor/scalable/apps/%{name}.svg

%changelog
