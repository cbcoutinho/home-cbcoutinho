#
# spec file for package argo-workflows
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


%define executable_name argo
%define go_pkg github.com/argoproj/argo-workflows/v4

Name:           argo-workflows
Version:        4.1.7
Release:        0
Summary:        CLI for the Argo Workflows engine for Kubernetes
License:        Apache-2.0
URL:            https://github.com/argoproj/argo-workflows
Source0:        %{name}-%{version}.tar.gz
Source1:        vendor.tar.zst
Source100:      %{name}-rpmlintrc
BuildRequires:  golang(API) >= 1.26
BuildRequires:  zstd
Provides:       argo = %{version}

%description
Argo Workflows is an open source container-native workflow engine for
orchestrating parallel jobs on Kubernetes, implemented as a Kubernetes CRD.

This package contains the argo command line client.

%prep
%autosetup -p1 -a1

%build
export CGO_ENABLED=0
export GOFLAGS="-mod=vendor"
# Reproducible build stamp: prefer SOURCE_DATE_EPOCH when rpm provides it.
build_date=$(date -u -d "@${SOURCE_DATE_EPOCH:-$(date +%%s)}" +%%Y-%%m-%%dT%%H:%%M:%%SZ)
# ui/embed.go embeds dist/app, which only exists after a JS build. The CLI
# never serves the UI, so an empty placeholder satisfies the embed.
mkdir -p ui/dist/app
touch ui/dist/app/index.html
go build \
    -buildmode=pie \
    -trimpath \
    -ldflags "-X %{go_pkg}.version=v%{version} \
              -X %{go_pkg}.gitTag=v%{version} \
              -X %{go_pkg}.gitTreeState=clean \
              -X %{go_pkg}.buildDate=${build_date}" \
    -o %{executable_name} \
    ./cmd/argo

%install
install -D -m0755 %{executable_name} %{buildroot}%{_bindir}/%{executable_name}

export HOME=%{_builddir}
./%{executable_name} completion bash > %{executable_name}.bash
./%{executable_name} completion zsh > %{executable_name}.zsh
./%{executable_name} completion fish > %{executable_name}.fish
install -D -m0644 %{executable_name}.bash %{buildroot}%{_datadir}/bash-completion/completions/%{executable_name}
install -D -m0644 %{executable_name}.zsh %{buildroot}%{_datadir}/zsh/site-functions/_%{executable_name}
install -D -m0644 %{executable_name}.fish %{buildroot}%{_datadir}/fish/vendor_completions.d/%{executable_name}.fish

%check
./%{executable_name} version --short | grep -F "v%{version}"

%files
%license LICENSE
%doc README.md
%{_bindir}/%{executable_name}
# The completion directories are owned here as well: nothing guarantees bash,
# zsh or fish is installed in a minimal build root, and an unowned directory
# is an rpmlint error.
%dir %{_datadir}/bash-completion
%dir %{_datadir}/bash-completion/completions
%{_datadir}/bash-completion/completions/%{executable_name}
%dir %{_datadir}/zsh
%dir %{_datadir}/zsh/site-functions
%{_datadir}/zsh/site-functions/_%{executable_name}
%dir %{_datadir}/fish
%dir %{_datadir}/fish/vendor_completions.d
%{_datadir}/fish/vendor_completions.d/%{executable_name}.fish

%changelog
