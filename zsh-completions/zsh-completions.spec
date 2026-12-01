#
# spec file for package zsh-completions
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


Name:           zsh-completions
Version:        0.36.0
Release:        0
Summary:        Additional completion definitions for Zsh
# Each completion carries its own header: MIT or BSD-3-Clause, plus _cf and
# _hledger under Apache-2.0.
License:        Apache-2.0 AND BSD-3-Clause AND MIT
URL:            https://github.com/zsh-users/zsh-completions
Source0:        %{name}-%{version}.tar.gz
Requires:       zsh
BuildArch:      noarch

%description
A collection of completion scripts for Zsh, for tools whose completions are
not yet part of Zsh itself. They are installed into the site-functions
directory, so they are picked up by compinit without further configuration.

%prep
%autosetup -p1

%build

%install
install -d %{buildroot}%{_datadir}/zsh/site-functions
install -m0644 src/_* %{buildroot}%{_datadir}/zsh/site-functions/
# Owned by Tumbleweed's direnv-zsh-completion; shipping it too would make the
# two packages conflict on install.
rm %{buildroot}%{_datadir}/zsh/site-functions/_direnv

%files
%license LICENSE
%doc README.md
# Shared with zsh and every *-zsh-completion package; OBS rejects unowned dirs.
%dir %{_datadir}/zsh
%dir %{_datadir}/zsh/site-functions
%{_datadir}/zsh/site-functions/_*

%changelog
