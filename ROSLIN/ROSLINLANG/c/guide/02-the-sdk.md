# The SDK

ROSLIN's SDK is the toolchain that runs on a ROSLIN machine itself. It is part of the system, at `/roslin/sdk`, and it is the same on every machine with the same processor. AArch64 machines have an SDK that builds AArch64 programs, and x86-64 machines have one that builds x86-64 programs. This chapter lists what is in it, where each part is, and how the compilers are set up.

## Finding the SDK

The tools look for the SDK in this order:

1. the environment variable `ROSLIN_SDK`;
2. the system variable `ROSLIN$SDK`, which the `*` commands read and `!Code` does not;
3. `/roslin/sdk`.

A directory is treated as an SDK when it contains `usr/bin/clang`. `!Code` also has its own small SDK directory, with ROSLIN's headers, so that clangd can check a desktop program on a machine without the full SDK. Building such a program needs the full SDK.

The SDK's `README` states which processor it is for and which build of ROSLIN it came from.

## What is in it

| Path | What it is |
|---|---|
| `usr/bin/llvm` | clang 22.1.2 and lld, one static program |
| `usr/bin/clang`, `clang++`, `cc`, `c++`, `clang-cpp`, `ld.lld`, `ld` | The compiler, the C++ compiler, the preprocessor and the linker, each a small program that runs `llvm` by that name |
| `usr/bin/clang.cfg`, `clang++.cfg`, `<cpu>-unknown-linux-musl.cfg` | The compilers' settings: the target, a static link, lld, compiler-rt, and the SDK as the system root |
| `usr/bin/roslin-shared.cfg` | Settings for a dynamically linked program, on musl's loader in `/roslin/lib` |
| `usr/bin/llvm-ar`, `ar`, `ranlib`, `llvm-ranlib` | The archiver, for static libraries |
| `usr/bin/make` | ROSLIN's make (also `/roslin/bin/make`) |
| `usr/bin/gmake`, `bash` | GNU make 4.4.1 and bash 5.3 |
| `usr/bin/cmake`, `ctest`, `cpack`, `ninja`, `gn` | CMake 4.0.3, ninja 1.13.2 and gn, with CMake's modules in `usr/share/cmake-4.0` |
| `usr/bin/clangd` | The C and C++ language server |
| `usr/bin/lldb-dap`, `lldb-server`, `lldb` | The debugger as `!Code` drives it, and its command line |
| `usr/bin/throwback` | Runs a command and sends its compiler errors to the desktop's editor |
| `usr/bin/git` | git (boxgit, over libgit2), as `!Git` has it |
| `usr/bin/rosbas`, `mojo`, `mojo-lsp-server` | The BBC BASIC and Mojo compilers, and Mojo's language server |
| `usr/include` | musl's headers, Linux's headers for programs (`linux/`, `asm/`), OpenSSL's (`openssl/`), Boost's (`boost/`) |
| `usr/include/c++/v1` | libc++'s headers |
| `usr/lib` | musl's start files and libraries (`libc.a`, `libm.a`, `libpthread.a` ...), `libc++.a`, `libc++abi.a`, `libunwind.a`, `libssl.a`, `libcrypto.a`, `libboost_*.a`, and Boost's CMake files in `cmake` |
| `usr/lib/clang/22` | clang's own headers (`stdarg.h`, `stddef.h`, `arm_neon.h`, `immintrin.h` and the rest), compiler-rt's built-in functions, and the [sanitizers'](06-debugging.md#the-sanitizers) libraries |
| `usr/share/libc++/v1` | libc++'s module sources, for `import std;` |
| `usr/share/boost`, `usr/share/openssl` | Boost's and OpenSSL's licences |
| `roslin/include` | ROSLIN's headers: libriscos's `riscos_*.h`, `riscosc/kernel.h` and `riscosc/swis.h`, `declaritive.h` (with `decl.h` and `json.h`), `decl_app.hpp` for C++ programs made with `!CppIDE` (over `decl_roslin.h`), the 3D view's `decl_3d.h`, `decl_3d_scene.h` and `decl_3d.hpp` with OpenGL ES's in `GLES3/`, `wimpd_proto.h`, the game pane's `gpcanvas.h` and `gpblock.h`, and Tk's in `tk/` |
| `roslin/lib` | ROSLIN's libraries: `libroslin.a` (libriscos, the Wimp's client, Declaritive, the look), Skia's (`libskia.a`, `libskpdf.a`, `libfreetype2.a`, `libpng.a`, `libzlib.a`, `libskcms.a`), Tk's (`libtkroslin.a`, `libtk9.1.a`, `libtcl9.1.a`), RISC_OSLib's (`librlib.a`, `librlib_g.a`, `lowmem.o`), the spelling checker's (`libroslin_lang.a`), `app-sprites,ff9` |
| `roslin/rlib/include` | RISC_OSLib's headers. `roslin/rlib/src` contains its sources, for the debugger, and `roslin/rlib/rlib.mk` its options, for a Makefile to include |
| `examples` | The example programs |
| `README` | The processor, the build, and the licences |

`roslin/lib` also contains the runtimes of the other compiled languages (Mojo's, ROSBAS's, Modula-2's), which a C program does not use.

## The compilers

`clang`, `clang++`, `cc` and `c++` are the same compiler. `clang` and `cc` compile C, and `clang++` and `c++` compile C++ and link with libc++. Each reads a configuration file beside it, which supplies these settings:

| Setting | Meaning |
|---|---|
| `--target=<cpu>-unknown-linux-musl` | A 64-bit Linux program on musl, for this machine's processor |
| `-static` | Linked statically, so the program needs no library on the disc to run |
| `--rtlib=compiler-rt` | LLVM's run-time helpers, not GCC's |
| `-fuse-ld=lld` | LLVM's linker |
| `--sysroot=<the SDK>` | Headers and libraries come from the SDK, wherever it is |
| `-stdlib=libc++ --unwindlib=libunwind` | For C++: LLVM's C++ library and unwinder |

Therefore `clang hello.c -o hello` in a task window builds a static program for the machine with no other options. The configuration does not choose a language standard, warnings or optimisation. `*CC`, `*C++`, `!Code` and the templates' Makefiles add those (see [building programs](03-building-programs.md#the-flags)).

The compilers do three things besides what clang does:

- `-throwback` (or `-Throwback`), as RISC OS's own C compiler accepts it, runs the compile under `throwback`, which sends each error with its file and line to the editor that has asked for them (`!Code`, StrongED).
- A source in RISC OS's layout (`c/main`, with no extension) is given its language (`-x c`, or `-x c++` in a `cpp`, `c++`, `cc` or `cxx` directory), and the `h` directory beside it is searched for `#include "name.h"`. A RISC OS name such as `c.main` or `o.main` on the command line is read as `c/main` or `o/main`.
- When the environment variable `ROSLIN_DEBUG_BUILD` is set (and is not `0`), `-g -O0` is added after the program's own options, so that a Makefile project is built for the debugger without a change to its Makefile.

## The C library

The C library is musl, linked statically. It provides the C17 standard library, most of C23's, and POSIX: files, directories, processes, signals, threads (`pthread.h` and C11's `threads.h`), sockets, `poll`, `epoll` (with Linux's headers), time, locales (in the C locale's rules), `iconv` and `regex.h`. Its headers are in `usr/include`, and [the C library](../library/01-the-c-library.md) lists them.

Linux's own headers for programs (`linux/*.h`, `asm/*.h`, `sys/epoll.h` and the like through musl) are in the SDK too, for programs that use a device's `ioctl`s, `inotify` or futexes.

## The C++ library

The C++ library is libc++ 22 (`_LIBCPP_VERSION` 220102), with libc++abi, which provides C++'s exceptions and run-time type information, and libunwind, which unwinds the stack for an exception. libc++abi's parts are also inside `libc++.a`, so `-lc++` links the whole library. [The C++ library](../library/06-the-cpp-library.md) lists its headers and the parts of C++23 it lacks.

## Boost and OpenSSL

The SDK includes Boost 1.89.0, complete except for Boost.Python, Boost.MPI and the parallel graph library, and OpenSSL 3.6.4. Their headers are found with no `-I`, so `#include <boost/...>` and `#include <openssl/...>` work directly. A program links a compiled Boost library with `-lboost_<name>` and OpenSSL with `-lssl -lcrypto`. See [Boost and OpenSSL](../library/12-boost-and-openssl.md).

## ROSLIN's libraries

A program that uses the desktop is linked with `libroslin.a` and the libraries it uses:

```
-L/roslin/sdk/roslin/lib -lroslin -lskpdf -lskia -lfreetype2 -lpng -lzlib -lskcms -lc++ -lc++abi -lunwind
```

`libroslin.a` contains libriscos (RISC OS's OS calls, the SWI layer, the Wimp's client), Declaritive and the look, which draws the desktop's windows with Skia. It is written partly in C++, so even a C desktop program links libc++. `*CC`, `*C++` and `!Code` add these libraries themselves to a program that includes one of ROSLIN's headers. A Makefile names them itself. See [libroslin and linking](../riscos/12-libroslin-and-linking.md).

## Size

The SDK occupies about 700 MB on each processor. The largest parts are Boost's headers (about 180 MB), the libraries in `usr/lib` (about 160 MB, Boost's among them), the compiler (one program of about 65 MB), the debugger's adapter (about 60 MB) and clangd (about 30 MB).

Programs are static, so each contains the parts of the libraries that it uses. A C program that prints a line is about 16 KB, a C++ program that writes with `std::cout` is about 1.3 MB, and a desktop program is 6 to 9 MB, because it contains libriscos, Declaritive and Skia.

## Licences

The SDK's README lists the licences of its parts: LLVM's (clang, lld, clangd, libc++, libc++abi, libunwind, compiler-rt) are Apache 2.0 with LLVM's exceptions, musl's is MIT, Boost's the Boost Software License 1.0, OpenSSL's Apache 2.0, Skia's BSD, and ROSLIN's own MIT. A program built with the SDK contains parts of musl, libc++ and, for a desktop program, ROSLIN's libraries and Skia, all under permissive licences.

## See also

- [Building programs](03-building-programs.md)
- [Make and CMake](04-make-and-cmake.md)
- [Command reference](../appendix/02-command-reference.md)
