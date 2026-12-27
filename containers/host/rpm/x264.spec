%global debug_package %{nil}
%global _source_filedigest_algorithm 10
%global _binary_filedigest_algorithm 10

Name:           x264
Version:        %{x264_version}
Release:        1%{?dist}
Summary:        H.264/MPEG-4 AVC video encoder library (upstream stable build)
License:        GPL-2.0-or-later
URL:            https://www.videolan.org/developers/x264.html
Source0:        x264-%{x264_commit}.tar.bz2

BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  nasm
BuildRequires:  pkgconf-pkg-config

%description
Upstream x264 H.264/MPEG-4 AVC encoding library built for EL10 without EPEL or
RPM Fusion dependencies.

%package libs
Summary:        Shared library for x264

%description libs
Shared runtime library for x264.

%package devel
Summary:        Development files for x264
Requires:       %{name}-libs%{?_isa} = %{version}-%{release}

%description devel
Headers and pkg-config files for developing against x264.

%prep
%autosetup -n x264-%{x264_commit}

%build
./configure \
    --prefix=%{_prefix} \
    --libdir=%{_libdir} \
    --includedir=%{_includedir} \
    --enable-shared \
    --disable-cli \
    --enable-pic \
    --disable-opencl
%make_build

%install
%make_install

%files libs
%{_libdir}/libx264.so.*

%files devel
%{_includedir}/x264.h
%{_includedir}/x264_config.h
%{_libdir}/libx264.so
%{_libdir}/pkgconfig/x264.pc

%changelog
%include %{changelog_file}
