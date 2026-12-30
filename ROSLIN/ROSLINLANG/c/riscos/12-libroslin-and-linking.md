# libroslin and linking

A desktop program built with the SDK is linked with ROSLIN's library, `libroslin.a`, and with the libraries it uses, all statically. This chapter describes what is in the library, the order of the libraries on the link line and the reason for it, why a program is static, and how it relates to `libroslin.so.0`, the shared library ROSLIN's own programs use.

## What is in libroslin.a

`/roslin/sdk/roslin/lib/libroslin.a` contains:

| Part | Does |
|---|---|
| libriscos's OS layer | File types, RISC OS names, `*` commands, running files, system variables (`riscos_os.h`) |
| The Wimp's client | The connection to `wimpd`, windows, icons, menus, redraw, messages (`riscos_wimp.h`) |
| The SWI layer | `_swix`, `_swi`, `_kernel_swi`, and the SWIs' handlers (`swis.h`, `kernel.h`) |
| Declaritive | Windows from specs, and its SWIs (`declaritive.h`, `decl.h`) |
| The look | Drawing windows, icons, menus and text in the desktop's theme, with Skia |
| The game pane, throwback, task windows, spawning, workers, sound, the synthesiser's client, printing, the colour picker, the line editor | Their headers' calls |

Parts of it are written in C++, so every desktop program, even one in C, links the C++ library.

## The link line

```
-L/roslin/sdk/roslin/lib -lroslin -lskpdf -lskia -lfreetype2 -lpng -lzlib -lskcms -lc++ -lc++abi -lunwind
```

| Library | Is | Needed by |
|---|---|---|
| `libroslin.a` | ROSLIN's library | The program |
| `libskpdf.a` | Skia's PDF back end | Printing |
| `libskia.a` | Skia, the 2D graphics library | The look |
| `libfreetype2.a` | FreeType, which reads fonts | Skia |
| `libpng.a`, `libzlib.a` | PNG pictures, and compression | Skia |
| `libskcms.a` | Skia's colour management | Skia |
| `libc++.a`, `libc++abi.a`, `libunwind.a` | The C++ library | libroslin, Skia |

The linker reads the libraries in order and takes from each only what the program, and the libraries before it, have requested so far. A library therefore comes after everything that uses it: the program's own objects first, then `-lroslin`, then what `libroslin.a` uses. A program's own static library goes before `-lroslin`. Tk's libraries go between the program and `-lroslin`: `-ltkroslin -ltk9.1 -ltcl9.1`.

A program that does not include any of ROSLIN's headers needs none of these, and is linked with the C library alone (and libc++ for C++).

## Why programs are static

Every program the SDK builds is static, which means that the parts it uses of each library are copied into it at link time.

- **It runs anywhere.** A static program needs nothing from the disc but the Linux kernel. A program built on one ROSLIN machine runs on every ROSLIN machine of the same processor, whatever is installed there.
- **It starts quickly.** There is nothing to load and nothing to resolve.
- **It is larger.** A desktop program contains 6 to 9 MB of ROSLIN's library and Skia. On a machine's disc that is small, and it is the price of independence.

A static program contains the version of ROSLIN's library it was built with. After an update of ROSLIN, build it again to obtain the library's newer version.

## libroslin.so.0

ROSLIN's own desktop programs (the Filer, the Task Manager, the clock and the other small tools on the icon bar) share one copy of the library, `libroslin.so.0` in `/roslin/lib`, through musl's dynamic loader there. Sharing the library saves disc space across some thirty programs that come and go with ROSLIN. Your own program does not use it, because the SDK includes `libroslin.a` only, and ROSLIN may change the shared library's names with each release of the system.

## A dynamically linked program

The SDK has the settings for a dynamically linked program, `/roslin/sdk/usr/bin/roslin-shared.cfg`, used in place of the default settings:

```
clang --no-default-config --config=/roslin/sdk/usr/bin/roslin-shared.cfg prog.c -o prog
```

Such a program is loaded by musl's loader at `/roslin/lib/ld-musl-<cpu>.so.1`, which is also its C library, and finds its libraries in `/roslin/lib`. Mojo uses it for programs that load Python. A C program needs it only when it must load a shared library while it runs, with `dlopen`, which a static program cannot do, or when it is built with a [sanitizer](../guide/06-debugging.md#the-sanitizers) that needs it. Every ROSLIN machine has the loader, but none of the SDK's libraries is shared, so the program brings its own shared libraries with it.

## See also

- [Building programs](../guide/03-building-programs.md)
- [The SDK](../guide/02-the-sdk.md)
