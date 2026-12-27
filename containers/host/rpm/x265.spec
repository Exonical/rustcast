%global debug_package %{nil}
%global _source_filedigest_algorithm 10
%global _binary_filedigest_algorithm 10

Name:           x265
Version:        %{x265_version}
Release:        1%{?dist}
Summary:        H.265/HEVC video encoder library (upstream build)
License:        GPL-2.0-or-later
URL:            https://www.videolan.org/developers/x265.html
Source0:        x265_%{version}.tar.gz

BuildRequires:  cmake
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires:  nasm
BuildRequires:  numactl-devel

%description
Upstream x265 H.265/HEVC encoding library built for EL10 without EPEL or RPM
Fusion dependencies.

%package libs
Summary:        Shared library for x265

%description libs
Shared runtime library for x265.

%package devel
Summary:        Development files for x265
Requires:       %{name}-libs%{?_isa} = %{version}-%{release}

%description devel
Headers and pkg-config files for developing against x265.

%prep
%autosetup -n x265_%{version}

%build
cmake -S source -B build \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_PREFIX=%{_prefix} \
    -DLIB_INSTALL_DIR=lib64 \
    -DENABLE_SHARED=ON \
    -DENABLE_CLI=OFF \
    -DCMAKE_POLICY_VERSION_MINIMUM=3.5
cmake --build build --parallel

%install
DESTDIR=%{buildroot} cmake --install build
rm -f %{buildroot}%{_libdir}/libx265.a

%files libs
%{_libdir}/libx265.so.*

%files devel
%{_includedir}/x265.h
%{_includedir}/x265_config.h
%{_libdir}/libx265.so
%{_libdir}/pkgconfig/x265.pc

%changelog
%include %{changelog_file}
