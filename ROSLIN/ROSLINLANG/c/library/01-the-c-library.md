# The C library

The C library on ROSLIN is musl, linked statically into every program. It provides the standard library of C17 and most of C23's, and the interfaces of POSIX, through which a program uses Linux: files, directories, processes, threads, sockets and time. This chapter lists its headers and what each declares. The chapters after it describe the parts a program uses most.

The headers are in the SDK's `usr/include`, and clang's own (`stdarg.h`, `stddef.h`, `stdint.h`, `float.h`, `limits.h`, the processor's intrinsics) are in `usr/lib/clang/22/include`. A program includes them by name, `#include <stdio.h>`, with no `-I`.

## The standard headers

| Header | Declares |
|---|---|
| `assert.h` | `assert`, and `static_assert` |
| `complex.h` | Complex numbers and their functions: `cabs`, `cexp`, `csqrt` ... |
| `ctype.h` | Classifying and converting characters: `isalpha`, `isdigit`, `isspace`, `toupper` ... |
| `errno.h` | `errno`, and the error numbers `ENOENT`, `EACCES` ... |
| `fenv.h` | The floating point environment: rounding, exception flags |
| `float.h` | The limits of the floating types: `DBL_MAX`, `FLT_EPSILON` ... |
| `inttypes.h` | `printf` and `scanf` formats for `stdint.h`'s types (`PRId64`), `strtoimax` |
| `iso646.h` | `and`, `or`, `not` as macros |
| `limits.h` | The limits of the integer types: `INT_MAX`, `CHAR_BIT`, `PATH_MAX` ... |
| `locale.h` | `setlocale`, `localeconv` |
| `math.h` | Mathematical functions: `sqrt`, `sin`, `pow`, `floor`, `fabs`, `round` ... |
| `setjmp.h` | `setjmp`, `longjmp` |
| `signal.h` | `signal`, `raise`, and with POSIX `sigaction`, `kill` |
| `stdalign.h` | `alignas`, `alignof` |
| `stdarg.h` | `va_list`, `va_start`, `va_arg`, `va_end` |
| `stdatomic.h` | Atomic types and operations |
| `stdbool.h` | `bool`, `true`, `false` |
| `stddef.h` | `size_t`, `ptrdiff_t`, `NULL`, `offsetof`, `max_align_t` |
| `stdint.h` | Integers of fixed widths: `int32_t`, `uint8_t`, `intptr_t` ... |
| `stdio.h` | Streams, files, `printf`, `scanf` |
| `stdlib.h` | Memory, numbers from strings, sorting, random numbers, the environment, ending the program |
| `stdnoreturn.h` | `noreturn` |
| `string.h` | Strings and blocks of memory: `strlen`, `strcmp`, `memcpy` ... |
| `tgmath.h` | Mathematical functions chosen by their arguments' type |
| `threads.h` | C11's threads: `thrd_create`, `mtx_lock`, `cnd_wait` ... |
| `time.h` | Time and dates: `time`, `clock_gettime`, `localtime`, `strftime` |
| `uchar.h` | `char16_t`, `char32_t`, and converting them |
| `wchar.h`, `wctype.h` | Wide characters and strings |

## The POSIX and Linux headers

| Header | Declares |
|---|---|
| `unistd.h` | `read`, `write`, `close`, `lseek`, `unlink`, `rmdir`, `chdir`, `getcwd`, `sleep`, `usleep`, `fork`, `execv`, `pipe`, `dup2`, `getpid`, `isatty`, `access`, `getopt` |
| `fcntl.h` | `open` and its flags, `fcntl` |
| `sys/stat.h` | `stat`, `fstat`, `mkdir`, `chmod`, and the file mode bits |
| `sys/types.h` | `pid_t`, `off_t`, `ssize_t`, `mode_t` ... |
| `dirent.h` | `opendir`, `readdir`, `closedir` |
| `glob.h`, `fnmatch.h`, `ftw.h` | Matching names with wildcards; walking a tree of directories |
| `libgen.h` | `basename`, `dirname` |
| `sys/wait.h` | `waitpid` and the macros that read its status |
| `spawn.h` | `posix_spawn`: starting a program |
| `pthread.h` | POSIX threads, mutexes, condition variables, read-write locks |
| `semaphore.h` | Semaphores |
| `sched.h` | `sched_yield`, processor affinity |
| `sys/mman.h` | `mmap`, `munmap`, `mprotect`, `shm_open` |
| `sys/time.h`, `sys/times.h`, `sys/resource.h` | Times of day and of the processor; resource limits |
| `sys/socket.h`, `netinet/in.h`, `netinet/tcp.h`, `arpa/inet.h`, `netdb.h` | Sockets, addresses, `getaddrinfo` |
| `sys/un.h` | Unix sockets, between processes on the machine |
| `poll.h`, `sys/select.h`, `sys/epoll.h` | Waiting on several descriptors |
| `sys/eventfd.h`, `sys/timerfd.h`, `sys/signalfd.h`, `sys/inotify.h` | Linux's descriptors for events, timers, signals and changes to files |
| `termios.h`, `sys/ioctl.h`, `pty.h` | Terminals |
| `regex.h` | POSIX regular expressions: `regcomp`, `regexec` |
| `iconv.h` | Converting between character sets |
| `getopt.h` | `getopt_long` |
| `dlfcn.h` | `dlopen`: not usable in a static program |
| `pwd.h`, `grp.h` | Users and groups |
| `syslog.h` | The system log |
| `err.h` | `err`, `warn`: messages with the program's name |
| `byteswap.h`, `endian.h` | Byte order: `htole32`, `be16toh`, `bswap_32` |
| `linux/*.h`, `asm/*.h` | Linux's own: device `ioctl`s, `input.h`, `futex.h` and the rest |

## Feature macros

`-std=gnu17`, the default of `*CC` and `!Code`, makes every header declare everything it has. With a strict `-std=c17`, the headers declare only C's standard names. To have POSIX's and Linux's too, define `_POSIX_C_SOURCE=200809L`, or `_DEFAULT_SOURCE`, or `_GNU_SOURCE` for everything, before the first `#include`.

## How musl differs

musl follows the standards closely, and is small. A program written for another Linux C library (glibc) usually builds unchanged. A program may meet these differences:

- **The shell is small.** `system()` and `popen()` run their command through `/bin/sh`, which is busybox's on an installed machine. A program should not depend on it. Use `posix_spawn()` instead, or `os_cli()` for a `*` command. See [Linux calls](05-linux-calls.md#running-other-programs).
- **Static programs.** A program cannot `dlopen` a library unless it is [linked dynamically](../riscos/12-libroslin-and-linking.md#a-dynamically-linked-program), because `dlopen` fails in a static program.
- **Locales.** `setlocale(LC_ALL, "")` works, and `LC_CTYPE` with UTF-8 is honoured, but a named locale sorts and classifies with the C locale's rules. `strcoll` is `strcmp`.
- **No time zone database.** `localtime` follows the `TZ` environment variable when it is set in POSIX form (`TZ=GMT0BST,M3.5.0/1,M10.5.0`). ROSLIN sets it when the machine starts, to the zone chosen in `!Network`. If it is not set, local time is UTC.
- **Threads' stacks** are 128 KB unless the program asks for more (`pthread_attr_setstacksize`), much smaller than glibc's 8 MB, so a thread with large local arrays needs a larger stack.
- **No `<execinfo.h>`**: `backtrace()` is not available. The debugger shows the stack instead.
- `printf` of a floating value is exact, and `strtod` correctly rounded, as the standard requires.

## See also

- [C input and output](02-c-input-and-output.md)
- [C strings, memory and utilities](03-c-strings-memory-and-utilities.md)
- [C mathematics and time](04-c-mathematics-and-time.md)
- [Linux calls](05-linux-calls.md)
