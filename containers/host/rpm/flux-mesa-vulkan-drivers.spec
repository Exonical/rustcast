%global debug_package %{nil}
%global _source_filedigest_algorithm 10
%global _binary_filedigest_algorithm 10

Name:           flux-mesa-vulkan-drivers
Version:        %{mesa_version}
Release:        1%{?dist}
Summary:        Mesa Vulkan drivers (RADV + ANV) with hardware video codecs enabled
License:        MIT
URL:            https://www.mesa3d.org/
Source0:        mesa-%{version}.tar.xz

Requires:       libdrm >= 2.4.133
Requires:       vulkan-loader
Provides:       mesa-vulkan-drivers = %{version}-%{release}
Provides:       mesa-vulkan-drivers%{?_isa} = %{version}-%{release}
Obsoletes:      mesa-vulkan-drivers < %{version}-%{release}
Conflicts:      mesa-vulkan-drivers

%description
Upstream Mesa %{version} Vulkan drivers (AMD RADV and Intel ANV) built with
VK_KHR_video_* codecs enabled (-Dvideo-codecs=all) for Flux hardware video
encoding on EL10.

%prep
%autosetup -n mesa-%{version}

%build
meson setup build \
    --prefix=%{_prefix} \
    --libdir=%{_libdir} \
    --buildtype=release \
    -Db_ndebug=true \
    -Dplatforms= \
    -Dglx=disabled \
    -Degl=disabled \
    -Dgbm=disabled \
    -Dopengl=false \
    -Dgles1=disabled \
    -Dgles2=disabled \
    -Dgallium-drivers= \
    -Dvulkan-drivers=amd,intel \
    -Dvulkan-layers= \
    -Dintel-rt=disabled \
    -Dvideo-codecs=all \
    -Dllvm=enabled \
    -Dmesa-clc=enabled \
    -Dtools= \
    -Dbuild-tests=false \
    -Dlibunwind=disabled \
    -Dlmsensors=disabled \
    -Dvalgrind=disabled \
    -Dzstd=enabled
ninja -C build

%install
DESTDIR=%{buildroot} ninja -C build install
# Avoid colliding with stock mesa-dri-drivers, which owns 00-mesa-defaults.conf.
rm -f %{buildroot}%{_datadir}/drirc.d/00-mesa-defaults.conf

%files
%{_libdir}/libvulkan_radeon.so
%{_libdir}/libvulkan_intel.so
%{_datadir}/vulkan/icd.d/radeon_icd.*.json
%{_datadir}/vulkan/icd.d/intel_icd.*.json
%{_datadir}/drirc.d/*.conf

%changelog
%include %{changelog_file}
