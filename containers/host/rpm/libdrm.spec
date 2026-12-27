%global debug_package %{nil}
%global _source_filedigest_algorithm 10
%global _binary_filedigest_algorithm 10

Name:           libdrm
Version:        %{libdrm_version}
Release:        1%{?dist}
Summary:        Direct Rendering Manager runtime library (upstream build for Mesa 26.x)
License:        MIT
URL:            https://dri.freedesktop.org/libdrm/
Source0:        libdrm-%{version}.tar.xz

BuildRequires:  gcc
BuildRequires:  meson
BuildRequires:  ninja-build
BuildRequires:  pkgconf-pkg-config
BuildRequires:  libpciaccess-devel
BuildRequires:  kernel-headers

%description
Direct Rendering Manager runtime library built from upstream libdrm %{version}
to satisfy Mesa 26.x amdgpu/RADV requirements on EL10.

%package devel
Summary:        Direct Rendering Manager development package
Requires:       %{name}%{?_isa} = %{version}-%{release}
Requires:       kernel-headers

%description devel
Direct Rendering Manager development headers and pkg-config files.

%prep
%autosetup -n libdrm-%{version}

%build
meson setup build \
    --prefix=%{_prefix} \
    --libdir=%{_libdir} \
    --buildtype=release \
    -Dintel=enabled \
    -Dradeon=enabled \
    -Damdgpu=enabled \
    -Dnouveau=enabled \
    -Dvmwgfx=disabled \
    -Domap=disabled \
    -Dexynos=disabled \
    -Dfreedreno=disabled \
    -Dtegra=disabled \
    -Dvc4=disabled \
    -Detnaviv=disabled \
    -Dcairo-tests=disabled \
    -Dman-pages=disabled \
    -Dvalgrind=disabled \
    -Dtests=false \
    -Dudev=true
ninja -C build

%install
DESTDIR=%{buildroot} ninja -C build install

%files
%{_libdir}/libdrm.so.2*
%{_libdir}/libdrm_amdgpu.so.1*
%{_libdir}/libdrm_intel.so.1*
%{_libdir}/libdrm_nouveau.so.2*
%{_libdir}/libdrm_radeon.so.1*
%{_datadir}/libdrm/

%files devel
%{_includedir}/xf86drm.h
%{_includedir}/xf86drmMode.h
%{_includedir}/libsync.h
%{_includedir}/libdrm/
%{_libdir}/libdrm.so
%{_libdir}/libdrm_amdgpu.so
%{_libdir}/libdrm_intel.so
%{_libdir}/libdrm_nouveau.so
%{_libdir}/libdrm_radeon.so
%{_libdir}/pkgconfig/libdrm.pc
%{_libdir}/pkgconfig/libdrm_amdgpu.pc
%{_libdir}/pkgconfig/libdrm_intel.pc
%{_libdir}/pkgconfig/libdrm_nouveau.pc
%{_libdir}/pkgconfig/libdrm_radeon.pc

%changelog
%include %{changelog_file}
