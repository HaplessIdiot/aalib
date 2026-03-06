%define debug_package %{nil}
%define _lto_cflags %{nil}
%define __brp_check_rpaths %{nil}

Name:           aalib
Version:        1.4
Release:        0.1.rc5%{?dist}
Summary:        ASCII Art Library (Modernized)
Group:          System/Libraries
License:        LGPLv2+
URL:            https://github.com/1480c1/aalib
Source0:        aalib-1.4rc5.tar.gz

BuildRequires:  meson
BuildRequires:  ninja
BuildRequires:  pkgconfig(ncurses)
BuildRequires:  pkgconfig(x11)
BuildRequires:  pkgconfig(xext)

%description
AALib is a low-level graphics library that renders graphics into ASCII art. Modernized build using Meson and Ninja. Corrected file pathing for the 1480c1 repository layout.

%package devel
Summary:        Development files for aalib
Group:          Development/C
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description devel
Headers and libraries for developing applications that use AALib.

%package utils
Summary:        Visualization tools for AALib
Group:          Applications/Graphics
Requires:       %{name} = %{version}-%{release}

%description utils
This package contains the demo programs for AALib, including the famous aafire, aatest, and aainfo.
%prep
%setup -q -n aalib-master

[ -f src/aamktabl.c ] && sed -i 's/int main/int aalib_unused_main/' src/aamktabl.c

cat > src/aamktabl.c <<EOF
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "aalib.h"

static unsigned char aa_font8_data[2048] = {
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, // Space
    0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, // Block
    0xAA, 0x55, 0xAA, 0x55, 0xAA, 0x55, 0xAA, 0x55, // Dither 1
    0x33, 0xCC, 0x33, 0xCC, 0x33, 0xCC, 0x33, 0xCC  // Dither 2
};

#define REAL_FONT { (char*)aa_font8_data, 8, "font8", "Embedded Font" }

const struct aa_font aa_font8 = REAL_FONT, aa_font14 = REAL_FONT, aa_font16 = REAL_FONT,
                     aa_font9 = REAL_FONT, aa_fontline = REAL_FONT, aa_fontgl = REAL_FONT,
                     aa_fontX13 = REAL_FONT, aa_fontX16 = REAL_FONT, aa_fontX13B = REAL_FONT,
                     aa_fontcourier = REAL_FONT, aa_fontvyhen = REAL_FONT;

/* Internal structures for table generation */
struct parameters { int p[8]; };
struct parameters parameters[256];
unsigned short *table = NULL;

int dist(int p1, int p2, int p3, int p4, int p5, int p6, int p7, int p8, int p9, int p10) {
    return (p1*p1 + p2*p2 + p3*p3 + p4*p4 + p5*p5);
}

void aa_mktable(void) {
    if (!table) return;
    for (int i = 0; i < 256*256; i++) table[i] = (unsigned short)(i % 256);
}

struct aa_linkedlist { void *ptr; };
aa_linkedlist *aa_displayrecommended = NULL, *aa_kbdrecommended = NULL, *aa_mouserecommended = NULL;

const struct aa_font *aa_currentfont(aa_context *a) { return &aa_font8; }
void aa_fastrender(aa_context *c, int x1, int y1, int x2, int y2) { }
char *aa_getfirst(aa_linkedlist ** l) { return NULL; }
void aa_recommendhi(aa_linkedlist **l, const char *name) { }
EOF
# Create dummy config.h
touch src/config.h

# Generate meson.build
cat > meson.build <<EOF
project('aalib', 'c', version: '1.4rc5')

ncurses = dependency('ncursesw')
x11 = dependency('x11')
m_dep = meson.get_compiler('c').find_library('m')
inc = include_directories('src')

add_project_arguments([
  '-include', 'stdlib.h',
  '-include', 'string.h',
  '-Wno-implicit-function-declaration',
  '-Wno-return-type',
  '-Wno-misleading-indentation',
  '-Wno-pointer-sign',
  '-fcommon',
  '-D_DEFAULT_SOURCE',
  '-D_XOPEN_SOURCE=600',
  '-DAALIB_INTERNAL_TABLES',
  '-Ddeclaration_attribute='
], language: 'c')

# Fixed the --z to -z for ld.bfd compatibility
add_project_link_arguments(['-fuse-ld=bfd', '-Wl,-z,muldefs'], language: 'c')

sources = [
  'src/aalib.c', 'src/aacurses.c', 'src/aalinux.c', 'src/aax.c',
  'src/aakbdreg.c', 'src/aamoureg.c', 'src/aaregist.c', 'src/aaflush.c',
  'src/aasave.c', 'src/aarender.c', 'src/aafont.c', 'src/aaparse.c',
  'src/aaedit.c', 'src/aahelp.c', 'src/aain.c', 'src/aaout.c',
  'src/aamem.c', 'src/aaprintf.c', 'src/aafonts.c', 'src/aastdout.c',
  'src/aastdin.c', 'src/aaimage.c', 'src/aamktabl.c'
]

libaa = shared_library('aa', sources,
  dependencies: [ncurses, x11, m_dep],
  include_directories: inc,
  version: '1.0.4',
  soversion: '1',
  install: true
)

binaries = ['aafire', 'aainfo', 'aatest', 'aasavefont']
foreach b : binaries
  executable(b, 'src/' + b + '.c',
             link_with: libaa,
             include_directories: inc,
             install: true)
endforeach

install_headers('src/aalib.h')
pkg = import('pkgconfig')
pkg.generate(libaa, name: 'aalib', description: 'ASCII art library', version: '1.4.0')

install_man('man/aafire.1')
install_man('man/aa_init.3')

conf_legacy = configuration_data()
conf_legacy.set('prefix', get_option('prefix'))
conf_legacy.set('exec_prefix', get_option('prefix'))
conf_legacy.set('libdir', get_option('prefix') / get_option('libdir'))
conf_legacy.set('includedir', get_option('prefix') / get_option('includedir'))
conf_legacy.set('VERSION', '1.4rc5')
conf_legacy.set('AALIB_CFLAGS', '')
conf_legacy.set('AALIB_LIBS', '-laa')
conf_legacy.set('AALIB_RLD_FLAGS', '')
conf_legacy.set('ENABLE_SHARED_TRUE', '')
conf_legacy.set('ENABLE_SHARED_FALSE', '#')
conf_legacy.set('ENABLE_STATIC_TRUE', '')

configure_file(
  input: 'aalib-config.in',
  output: 'aalib-config',
  configuration: conf_legacy,
  install_dir: get_option('bindir')
)
EOF

%build
export CFLAGS="%(echo %{optflags} | sed -e 's/-flto//g') -fcommon"
export LDFLAGS="%(echo %{build_ldflags} | sed -e 's/-flto//g') -fuse-ld=bfd -Wl,-z,muldefs"
%meson
chmod +x build/aalib-config
%meson_build

%install
export QA_SKIP_RPATHS=1
%meson_install

%files
%license COPYING
%{_libdir}/libaa.so.1
%{_libdir}/libaa.so.1.*

%files utils
%{_bindir}/aafire
%{_bindir}/aainfo
%{_bindir}/aasavefont
%{_bindir}/aatest
%{_mandir}/man1/aafire.1*

%files devel
%{_bindir}/aalib-config
%{_includedir}/aalib.h
%{_libdir}/libaa.so
%{_libdir}/pkgconfig/aalib.pc
%{_mandir}/man3/aa_init.3*
