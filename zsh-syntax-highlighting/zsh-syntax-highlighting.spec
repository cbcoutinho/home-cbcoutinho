#
# spec file for package zsh-syntax-highlighting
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


Name:           zsh-syntax-highlighting
Version:        0.8.0
Release:        0
Summary:        Fish shell like syntax highlighting for Zsh
License:        BSD-3-Clause
URL:            https://github.com/zsh-users/zsh-syntax-highlighting
Source0:        %{name}-%{version}.tar.gz
BuildRequires:  make
Requires:       zsh
BuildArch:      noarch

%description
zsh-syntax-highlighting highlights commands as they are typed at the Zsh
prompt, which helps catch syntax errors before running them. Enable it by
sourcing %{_datadir}/%{name}/%{name}.zsh at the end of ~/.zshrc.

%prep
%autosetup -p1

%build
%make_build

%install
%make_install PREFIX=%{_prefix} DOC_DIR=%{buildroot}%{_docdir}/%{name}

%files
%license COPYING.md
%{_docdir}/%{name}
%{_datadir}/%{name}

%changelog
