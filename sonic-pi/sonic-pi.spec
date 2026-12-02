#
# spec file for package sonic-pi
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


# The app/external/supersonic submodule commit pinned by the sonic-pi tag,
# and what that SuperSonic pins in turn. tools/sonic-pi-pins re-derives them
# from Version (the obs-refresh workflow runs it on Renovate's bump), then
# `tools/obs-refresh sonic-pi` regenerates vendor.tar.zst.
%define supersonic_commit 2652a28eb6cb51a4fb696fca2f04b3e073bd26c2
%define link_tag Link-4.0
%define asio_commit 231cb29bab30f82712fcd54faaea42424cc6e710
%define sp_root %{_prefix}/lib/sonic-pi

Name:           sonic-pi
# Keep directly above Version: renovate.json5 matches the two lines as a pair.
# renovate: datasource=github-tags depName=sonic-pi-net/sonic-pi
Version:        5.0.0
Release:        0
Summary:        Live coding music synth
License:        CC-BY-SA-4.0 AND CC0-1.0 AND GPL-3.0-or-later AND MIT
URL:            https://sonic-pi.net
Source0:        https://github.com/sonic-pi-net/sonic-pi/archive/v%{version}/%{name}-%{version}.tar.gz
Source1:        https://github.com/samaaron/supersonic/archive/%{supersonic_commit}/supersonic-%{supersonic_commit}.tar.gz
# SuperSonic fetches Link at configure time; GitHub's archive omits Link's
# asio submodule, hence the separate tarball.
Source2:        https://github.com/Ableton/link/archive/%{link_tag}/link-%{link_tag}.tar.gz
Source3:        https://github.com/chriskohlhoff/asio/archive/%{asio_commit}/asio-%{asio_commit}.tar.gz
Source4:        vendor.tar.zst
Source5:        %{name}.desktop
BuildRequires:  cargo
BuildRequires:  cmake >= 3.24
BuildRequires:  desktop-file-utils
BuildRequires:  gcc-c++
BuildRequires:  patch
BuildRequires:  pkgconfig
BuildRequires:  ruby
BuildRequires:  zstd
BuildRequires:  cmake(Qt6Concurrent)
BuildRequires:  cmake(Qt6Core)
BuildRequires:  cmake(Qt6Gui)
BuildRequires:  cmake(Qt6LinguistTools)
BuildRequires:  cmake(Qt6Network)
BuildRequires:  cmake(Qt6OpenGLWidgets)
BuildRequires:  cmake(Qt6PrintSupport)
BuildRequires:  cmake(Qt6Svg)
BuildRequires:  cmake(Qt6Test)
BuildRequires:  cmake(Qt6Widgets)
BuildRequires:  cmake(Qt6Xml)
BuildRequires:  pkgconfig(alsa)
BuildRequires:  pkgconfig(aubio)
BuildRequires:  pkgconfig(fontconfig)
BuildRequires:  pkgconfig(freetype2)
BuildRequires:  pkgconfig(jack)
BuildRequires:  pkgconfig(libpipewire-0.3)
BuildRequires:  pkgconfig(libpng)
BuildRequires:  pkgconfig(libudev)
BuildRequires:  pkgconfig(sndfile)
BuildRequires:  pkgconfig(x11)
BuildRequires:  pkgconfig(xcomposite)
BuildRequires:  pkgconfig(xcursor)
BuildRequires:  pkgconfig(xinerama)
BuildRequires:  pkgconfig(xrandr)
BuildRequires:  pkgconfig(zlib)
# The server is plain Ruby plus vendored pure-Ruby gems. The compiled gem
# extensions (rugged, concurrent-ruby-ext) are skipped, as in upstream's own
# Debian packaging, so it is tied to no particular Ruby ABI.
Requires:       ruby
Requires:       sox
# Qt's library dependencies only say Qt_6, but point releases add symbols:
# built against 6.12.1, the GUI died on 6.12.0 with "undefined symbol:
# _ZN5QMenu11resizeEventEP12QResizeEvent". So require at least the Qt it was
# built with. libQt6Widgets6 pins the rest of qt6-base; qt6-svg is separate.
%requires_ge    libQt6Widgets6 libQt6Svg6

%description
Sonic Pi is a code-based music creation and performance tool. It is simple
enough for computing and music lessons in schools, yet powerful enough for
professional musicians to perform live with.

Programs can be changed and re-run while the music keeps playing. Synths,
samples, studio effects, Ableton Link, MIDI and OSC are built in, driven by
the bundled SuperSonic audio engine.

%prep
%autosetup -N
# Splice in the SuperSonic submodule, which GitHub's archive leaves empty.
rmdir app/external/supersonic
tar -xf %{SOURCE1}
mv supersonic-%{supersonic_commit} app/external/supersonic
tar -xf %{SOURCE4} -C app/external/supersonic

# Ableton Link with its asio submodule, and SuperSonic's Link patches. CMake
# skips PATCH_COMMAND for a FETCHCONTENT_SOURCE_DIR override, so apply them
# here, in the order external/apply-link-patches.cmake uses.
tar -xf %{SOURCE2}
mv link-%{link_tag} link
tar -xf %{SOURCE3}
rmdir link/modules/asio-standalone
mv asio-%{asio_commit} link/modules/asio-standalone
for p in loopback-mode peer-enumeration monotonic-commit-timestamp linkaudio-teardown-race; do
    patch -d link -p1 < app/external/supersonic/external/link-$p.patch
done

%build
# The steps linux-pre-translations.sh performs before configuring.
ruby app/server/ruby/bin/i18n-tool.rb -t
cp app/gui/utils/ruby_help.tmpl app/gui/utils/ruby_help.h
ruby app/server/ruby/bin/qt-doc.rb

link_dir=$PWD/link
cd app
# The vendored QScintilla is used on purpose: it is a light Sonic Pi fork
# (see QScintilla_src-*/SONIC-PI-CHANGES.md), picked automatically when no
# system QScintilla is found.
# BUILD_SHARED_LIBS=OFF overrides the %%cmake default: the vendored kissfft
# and reproc are linked into the binaries, not shipped.
%cmake \
    -DBUILD_SHARED_LIBS=OFF \
    -DSONIC_PI_INSTALL_ROOT=%{sp_root} \
    -DKISSFFT_STATIC=ON \
    -DSUPERSONIC_SYSTEM_SNDFILE=ON \
    -DSUPERSONIC_CARGO_OFFLINE=ON \
    -DFETCHCONTENT_FULLY_DISCONNECTED=ON \
    -DFETCHCONTENT_SOURCE_DIR_ABLETONLINK=$link_dir
%cmake_build

%install
# Upstream has no install rules for a Linux system install; this mirrors the
# file lists of its Debian packaging (packaging/debian/*.install).
install -D -m0755 app/build/gui/sonic-pi %{buildroot}%{_bindir}/%{name}
install -D -m0644 VERSION %{buildroot}%{sp_root}/VERSION

mkdir -p %{buildroot}%{sp_root}/app/gui %{buildroot}%{sp_root}/app/server/ruby/vendor
cp -a app/gui/theme %{buildroot}%{sp_root}/app/gui/
cp -a app/server/ruby/*.rb app/server/ruby/bin app/server/ruby/lib \
    %{buildroot}%{sp_root}/app/server/ruby/
# core.rb puts only vendor/*/lib on the load path, so that is all a gem
# ships. rugged needs its C extension, which is not built; Sonic Pi carries on
# without it (only git-backed buffer history is lost). The rest is test-only.
for gem in app/server/ruby/vendor/*; do
    case ${gem##*/} in rugged-*|minitest-*|mocha-*|metaclass-*) continue ;; esac
    mkdir -p %{buildroot}%{sp_root}/$gem
    cp -a "$gem/lib" %{buildroot}%{sp_root}/$gem/
done
find %{buildroot}%{sp_root}/app/server/ruby/vendor -name .gitignore -delete
# Gem lib/ trees are libraries and data, never executables: rouge's demos,
# for one, are sample snippets that merely start with a shebang.
find %{buildroot}%{sp_root}/app/server/ruby/vendor -type f -exec chmod 0644 {} +
# Make shebangs and exec bits agree in Sonic Pi's own server files, with no
# /usr/bin/env indirection.
find %{buildroot}%{sp_root}/app/server/ruby -path '*/vendor' -prune -o -type f -print | while read -r f; do
    if head -c2 "$f" | grep -q '^#!'; then
        sed -i '1s|^#!/usr/bin/env |#!/usr/bin/|' "$f"
        chmod 0755 "$f"
    else
        chmod 0644 "$f"
    fi
done

install -D -m0755 -t %{buildroot}%{sp_root}/app/server/native \
    app/server/native/sonic-pi-supersonic app/server/native/aubio_onset
install -m0644 app/server/native/piano_wavetable.dat %{buildroot}%{sp_root}/app/server/native/

mkdir -p %{buildroot}%{sp_root}/etc/synthdefs
cp -a etc/samples etc/buffers etc/examples etc/snippets %{buildroot}%{sp_root}/etc/
cp -a etc/synthdefs/compiled %{buildroot}%{sp_root}/etc/synthdefs/

install -D -m0644 app/gui/images/icon.png %{buildroot}%{_datadir}/pixmaps/%{name}.png
desktop-file-install --dir=%{buildroot}%{_datadir}/applications %{SOURCE5}

%check
# Upstream's packaging/debian/tests/layout, pointed at the buildroot: ask the
# server's path resolver for everything it loads and check it was installed.
SONIC_PI_ROOT=%{buildroot}%{sp_root} ruby -e '
require ENV["SONIC_PI_ROOT"] + "/app/server/ruby/paths"
P = SonicPi::Paths
missing = [P.root_path, P.etc_path, P.samples_path, P.buffers_path, P.synthdef_path,
           P.snippets_path, P.examples_path, P.server_path].reject { |d| Dir.exist?(d) }
missing += [P.piano_wavetable_path, P.daemon_path].reject { |f| File.exist?(f) }
missing += [P.supersonic_path, P.aubio_onset_path].reject { |f| File.executable?(f) }
missing << P.samples_path if Dir.children(P.samples_path).empty?
missing << P.synthdef_path if Dir.children(P.synthdef_path).empty?
abort "missing from the buildroot:\n  " + missing.join("\n  ") unless missing.empty?
puts "every path the server resolves is installed"
'
# The shebang rewrite in %%install assumed the interpreters live in /usr/bin.
if find %{buildroot}%{sp_root}/app/server/ruby -type f -perm -u+x -exec head -qn1 {} + |
        sort -u | grep -vxE '#!/usr/bin/(ruby|bash|sh)( .*)?'; then
    echo "unexpected interpreter in a shebang above" >&2
    exit 1
fi
# The server's core, with the vendored gems trimmed to lib/, still loads.
ruby -e 'require ARGV[0]; puts "core.rb loads"' %{buildroot}%{sp_root}/app/server/ruby/core.rb

%files
%license LICENSE.md
%doc README.md CHANGELOG.md
%{_bindir}/%{name}
%{sp_root}
%{_datadir}/applications/%{name}.desktop
%{_datadir}/pixmaps/%{name}.png

%changelog
