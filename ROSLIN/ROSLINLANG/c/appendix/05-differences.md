# Differences

C and C++ on ROSLIN are the standard languages, compiled by clang for 64-bit Linux. This appendix lists how that differs from C on RISC OS, for a programmer or a program coming from there, and from C and C++ on other Linux systems.

## From C on RISC OS

| On RISC OS | On ROSLIN |
|---|---|
| A 32-bit ARM program: `int`, `long` and pointers are 4 bytes | A 64-bit program on AArch64 or x86-64: `long` and pointers are 8 bytes |
| An address fits in an `int` | It does not. A RISC OS block's words stay 32 bits, so an address stored in a block must be static data, below 4 GB. A program linked with `lowmem.o` (RISC_OSLib's) keeps every address below 2 GB |
| `char` is unsigned | Unsigned on AArch64, signed on x86-64: `-funsigned-char` makes it unsigned everywhere |
| The DDE's `cc` or GCCSDK's `gcc`; `amu` | clang 22 (`cc`, `*CC`); the SDK's make, which reads `amu`'s RISC OS names and suffix rules |
| The SharedCLibrary, `stubs` | musl, linked into each program |
| `c.main`, `h.main`, `o.main` | The same names; on the disc `c/main`, `h/main`, `o/main`. The compilers and make understand both |
| `_swix`, `_swi`, `_kernel_swi` | The same calls, in `swis.h` and `kernel.h`, answered by libriscos inside the program. `_kernel_swi` only in a `lowmem.o` program, whose addresses fit an `int`. `_BLOCK` is not supported |
| SWIs answered by the kernel and modules | Answered by libriscos's table; one that ROSLIN lacks reports `SWI &<number> not known`, and is logged |
| A task shares the machine's memory | Each task is a Linux process: no RMA, no modules, no shared workspace. A fault ends only the task that caused it |
| The desktop is co-operative | Pre-emptive: a busy task holds up only itself |
| Wimp_Poll's null events | Paced: a task that only polls again receives its next null after 5 ms |
| `WimpSlot` in a `!Run` file | Accepted and ignored: a process has its own memory |
| Templates files made with a template editor | Loaded with Wimp_LoadTemplate as before; new programs describe their windows with Declaritive |
| OS_File loads a file at the address it was saved from | Not supported (`Loading '<file>' at its own address is not on ROSLIN`): load into a buffer of the program's, or read with `fopen` |
| Throwback through DDEUtils | The same messages, sent by libriscos; `cc -throwback` works |
| `*` commands from `system()` or `OS_CLI` | `os_cli()` or OS_CLI. `system()` runs a Linux command through `/bin/sh`, not a `*` command |
| File types in the catalogue | In the Linux name, as a `,xxx` suffix |
| A file name is a RISC OS name | Linux paths underneath: `ro_host_path()` converts one to the other, and a Wimp message's file name reaches a `riscos_wimp.h` program as a Linux path |
| Escape sets a flag, and the C library raises SIGINT | Escape in a task window sends SIGINT |

## From C and C++ on other Linux systems

| Elsewhere | On ROSLIN |
|---|---|
| glibc, and programs linked dynamically | musl, and programs static unless [asked otherwise](../riscos/12-libroslin-and-linking.md#a-dynamically-linked-program) |
| `gcc` | clang (it accepts most of GCC's options) |
| libstdc++ | libc++ |
| A shell, `/bin/sh`, and the Unix tools | `/bin/sh` is busybox's, and `ls`, `cat` and the like are inside it, not programs that can be started. `bash` is in the SDK |
| `/etc/ssl/certs` | `/roslin/Apps/!NetSurf/Resources/ca-bundle.txt` |
| `/usr/share/zoneinfo` | None. `TZ` is set in POSIX's form, to the zone chosen in `!Network` |
| Locales with their own rules | The C locale's rules |
| Threads' stacks of 8 MB | 128 KB |
| `backtrace()` (`execinfo.h`) | Not available |
| `dlopen` | Not in a static program |
| `-fsanitize=address` with no other option | A dynamically linked program: see [the sanitizers](../guide/06-debugging.md#the-sanitizers) |
| X11 or Wayland for windows | The desktop is RISC OS's: Declaritive, `riscos_wimp.h`, the Wimp's SWIs, or Tk |
| A terminal emulator | A task window, a `vt100` of its own |
| The program's home in `$HOME`, its settings in `~/.config` | `$HOME` too; settings in `<Choices$Write>.<App>` by RISC OS's convention |
| `gdb` | lldb, through `!Code`'s Debug pane or at a prompt (`/roslin/sdk/usr/bin/lldb`) |

## See also

- [How a program reaches RISC OS](../riscos/01-how-a-program-reaches-riscos.md)
- [The C library](../library/01-the-c-library.md#how-musl-differs)
- [Limits](04-limits.md)
