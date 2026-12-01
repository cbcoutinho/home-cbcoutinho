#
# spec file for package zsh-autosuggestions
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


Name:           zsh-autosuggestions
Version:        0.7.1
Release:        0
Summary:        Fish-like autosuggestions for Zsh
License:        MIT
URL:            https://github.com/zsh-users/zsh-autosuggestions
Source0:        %{name}-%{version}.tar.gz
Requires:       zsh
BuildArch:      noarch

%description
zsh-autosuggestions suggests commands as you type, based on history and
completions, in the style of the fish shell. Enable it by sourcing
%{_datadir}/%{name}/%{name}.zsh from ~/.zshrc.

%prep
%autosetup -p1

%build
# The release tarball already ships the built zsh-autosuggestions.zsh.

%install
install -D -m0644 %{name}.zsh %{buildroot}%{_datadir}/%{name}/%{name}.zsh
install -D -m0644 %{name}.plugin.zsh %{buildroot}%{_datadir}/%{name}/%{name}.plugin.zsh

%files
%license LICENSE
%doc README.md CHANGELOG.md
%{_datadir}/%{name}

%changelog
