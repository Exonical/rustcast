%global debug_package %{nil}
%global _lto_cflags %{nil}
%global _source_filedigest_algorithm 10
%global _binary_filedigest_algorithm 10

Name:           ffmpeg
Version:        %{ffmpeg_version}
Release:        1%{?dist}
Summary:        Minimal FFmpeg libraries (libx264 + libx265 + VA-API + swscale) for EL10
License:        GPL-2.0-or-later
URL:            https://ffmpeg.org/
Source0:        ffmpeg-%{version}.tar.xz

BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  nasm
BuildRequires:  pkgconf-pkg-config
BuildRequires:  libva-devel
BuildRequires:  libdrm-devel
BuildRequires:  x264-devel
BuildRequires:  x265-devel

%description
Upstream FFmpeg %{version} shared libraries built for Flux on EL10 without EPEL
or RPM Fusion dependencies.

%package libs
Summary:        Shared libraries for FFmpeg

%description libs
Shared runtime libraries for FFmpeg (libavcodec, libavformat, libavutil,
libswscale, libswresample, libavfilter, libavdevice).

%package devel
Summary:        Development files for FFmpeg
Requires:       %{name}-libs%{?_isa} = %{version}-%{release}

%description devel
Headers and pkg-config files for developing against FFmpeg.

%prep
%autosetup -n ffmpeg-%{version}

%build
./configure \
    --prefix=%{_prefix} \
    --libdir=%{_libdir} \
    --shlibdir=%{_libdir} \
    --incdir=%{_includedir}/ffmpeg \
    --enable-shared \
    --disable-static \
    --disable-programs \
    --disable-doc \
    --disable-debug \
    --enable-gpl \
    --enable-libx264 \
    --enable-libx265 \
    --enable-vaapi \
    --enable-libdrm \
    --enable-pic
%make_build

%install
%make_install

%files libs
%{_libdir}/libavcodec.so.*
%{_libdir}/libavdevice.so.*
%{_libdir}/libavfilter.so.*
%{_libdir}/libavformat.so.*
%{_libdir}/libavutil.so.*
%{_libdir}/libpostproc.so.*
%{_libdir}/libswresample.so.*
%{_libdir}/libswscale.so.*
%{_datadir}/ffmpeg/

%files devel
%{_includedir}/ffmpeg/
%{_libdir}/libavcodec.so
%{_libdir}/libavdevice.so
%{_libdir}/libavfilter.so
%{_libdir}/libavformat.so
%{_libdir}/libavutil.so
%{_libdir}/libpostproc.so
%{_libdir}/libswresample.so
%{_libdir}/libswscale.so
%{_libdir}/pkgconfig/libavcodec.pc
%{_libdir}/pkgconfig/libavdevice.pc
%{_libdir}/pkgconfig/libavfilter.pc
%{_libdir}/pkgconfig/libavformat.pc
%{_libdir}/pkgconfig/libavutil.pc
%{_libdir}/pkgconfig/libpostproc.pc
%{_libdir}/pkgconfig/libswresample.pc
%{_libdir}/pkgconfig/libswscale.pc

%changelog
%include %{changelog_file}
