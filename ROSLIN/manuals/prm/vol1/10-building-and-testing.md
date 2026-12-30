# Building and testing

## Introduction and Overview

ROSLIN is built from source on a Mac. One GNU Makefile at the repository's root builds every program: for the Mac itself, for which the host test suites run, and for `aarch64` and `x86_64` Linux as programs linked against musl, which run in the boxes (QEMU virtual machines) and on real machines. A program for ROSLIN can also be built on a ROSLIN machine with the SDK, from `!Code` or the `*CC`, `*C++` and `*Make` commands.

Tests drive the desktop as a person would: they move the pointer, press keys and take pictures of the screen, through wimpd's *control connection*. This chapter describes the build's targets and rules, how to build a program of your own, the control connection's calls (`libriscos/riscos_ctl.h`), `wimpctl`, and the test runners.

## Technical details

### The targets

| Target | Compiler | Output | Used for |
|---|---|---|---|
| `host` | Apple clang | `out/host` | The Mac build of every program that does not need memory below 2 GB, and the host test suites |
| `check`, `tsan` | Apple clang with sanitizers | `out/check`, `out/tsan` | Address, undefined-behaviour and thread sanitizer builds |
| `aarch64` | zig 0.15, `aarch64-linux-musl` | `out/aarch64` | Arm boxes and the M4 MacBook Air |
| `x86_64` | zig 0.15, `x86_64-linux-musl` | `out/x86_64` | Intel boxes and Intel machines |

Every Linux program is linked against musl, except those that run inside the glibc Mesa root: the presenter, the GPU helpers and the WebKit engine. Most of the desktop's programs share the library `libroslin.so.0`, and the others are static and need nothing from the root file system (chapter *Shared libraries*). Every program that does not need memory below 2 GB also builds for the Mac host.

### The make goals

| Goal | What it makes |
|---|---|
| `make`, `make all` | The host build in `out/host`: `lib.a`, every program in `PROGS`, and the application directories |
| `make linux` | The same for `TARGETS = aarch64 x86_64`, with runarm32 and runarm26, RISC OS's own programs, `roslin-init` and `roslin.cpio`, and the rest |
| `make test` | `all`, then `tests/run-host.sh` |
| `make check` | `all` again with the address and undefined-behaviour sanitizers into `out/check`, then `tests/check.sh` |
| `make tsan` | The programs in `TSAN_PROGS` with the thread sanitizer, then `tests/run-tsan.sh` |
| `make engines` | The ROSAPPS engines, with `cargo build --locked --release`, for the host and both musl targets |
| `make sdk` | `out/<cpu>/sdk` for both targets, the toolchain that runs on a ROSLIN machine |

### How a program is compiled and linked

On the host, the C++ files of libriscos are compiled with `-std=c++20 -O2`, libc++ hardening at the extensive level, and include paths for Skia, `proto`, `libriscos`, `wimpd`, `declaritive` and `gfx`. `ar` makes `out/host/lib.a`, and each program in `PROGS` links against `lib.a`, Skia's libraries and the macOS frameworks the look needs.

For each Linux target the same sources are compiled with `zig c++ -target <t>-linux-musl` and archived with `zig ar`, and each program is linked with its extra objects (`EXTRA_<t>_<prog>`). The programs in `SHARED_PROGS` are linked on `libroslin.so.0`, and the others static against `lib.a` and Skia's libraries for that target.

Every Linux link goes through `tools/zigwrap/zig`, which adds a build ID (`-Wl,--build-id=sha1`) and then calls `tools/debug-split.sh`. This script copies the debugging data to `out/<cpu>/debug/.build-id/`, strips the program, and puts the stripped program in place. `ROSLIN_DEBUG` chooses `split` (the default), `full` or `none`. Chapter *Shared libraries* describes how a fault line is turned back into source lines.

The `appdir` rule makes an application directory: it copies a program to `!Name/!RunImage.new` and renames it to `!RunImage`, so that a running copy's file is left intact, then copies `!Sprites,ff9` and makes the vector icons.

### Sources from BOX and RISC OS

Sources from BOX and from RISC OS are staged into `out/gen` by the `tools/*-stage.py` scripts. Each script asserts that every edit it makes has taken place, so that a source that has changed upstream stops the build where it would otherwise build wrongly.

### Building a RISC OS C program

A program written in C for RISC OS runs as a 32-bit-clean process (chapter *The SWI layer*). It is compiled with:

```
-Dmain=ro_main -fno-PIE -ftrivial-auto-var-init=zero
```

and, when it is built on RISC_OSLib, also with the Makefile's `RLIB_CFLAGS`:

```
-Dsignal=ro_signal -Dputs=ro_puts -Dprintf=ro_printf -Dputchar=ro_putchar
```

It is linked with `lowmem.o` (`libriscos/lowmem.c` compiled with `-fno-PIE`) using `-static -no-pie`, with the rosc set of handler files from `out/<target>/rosc`. Such a program builds only for Linux.

### Building a program with the SDK

The SDK is `/roslin/sdk` on a machine (`make sdk` assembles it as `out/<cpu>/sdk`). It contains:

| Place | Contents |
|---|---|
| `usr/bin/` | `clang`, `clang++`, `cc`, `c++`, `ld.lld`, `llvm-ar` (also as `ar` and `ranlib`), `git`, `make`, `mojo`, `mojo-lsp-server`, `clangd`, `lldb`, `lldb-dap`, `lldb-server`, `throwback`, and the configuration file for a static musl link with the SDK as the sysroot |
| `usr/include/`, `usr/lib/` | musl's and libc++'s headers and libraries |
| `roslin/include` | libriscos's `riscos_*.h`, `riscosc/` (`kernel.h`, `swis.h`), Declaritive's `decl.h` and `declaritive.h`, the game pane's `gpcanvas.h` and `gpblock.h` |
| `roslin/lib` | `libroslin.a` (libriscos, the Wimp client, Declaritive, the look), Skia's libraries, `librlib.a` |
| `roslin/rlib` | RISC_OSLib's headers |
| `roslin/mojo`, `roslin/rosbas` | The `riscos` package for Mojo programs; the headers of ROSBAS, the BBC BASIC compiler |
| `examples/` | One program of each kind, as `!Code` builds them |

`*CC` and `*C++` compile and link a program with the SDK's clang. A source that includes ROSLIN's headers is linked with ROSLIN's libraries, as a desktop program, and `--desktop` requests this explicitly. `*CC` and `*C++` refuse the options that would change the target or the sysroot, so they build only for the SDK's target. `*Make` runs a Makefile project. Chapter *Commands* gives their syntax.

The following is a minimal desktop program:

```
#include "riscos_wimp.h"

int main(void)
{
    int32_t task;
    if (wimp_initialise("Hello", &task)) return 1;
    wimp_report_error("Hello from ROSLIN", "Hello", 0);
    return 0;
}
```

It is built at a task window with:

```
*CC c.hello
```

This creates `hello` beside the `c` directory. Volume 2 describes `wimp_initialise()` and `wimp_report_error()`.

### The control connection

wimpd answers *control requests* on its ordinary socket: moving the pointer, pressing and holding keys, scrolling, taking a picture of the screen, setting the theme, listing windows and menus, locking the screen and ending wimpd. The caller is not a task, so it needs no `wimp_initialise()` and receives no events.

wimpd obeys them only when it was started with `--control`. Without it every control request is refused with `WE_NO_CONTROL` (9). While the screen is locked, the requests that list or change windows, titles, menus and the theme are also refused with `WE_NO_CONTROL`. Keys and clicks are sent to the lock's box, and a picture shows only the lock. On a machine, roslin-init passes `--control` only with `roslin.control` on the kernel command line or in developer mode. The test runners start wimpd with `--theme Classic --control`.

The requests are `WD_CTL_POINTER` (100) and those after it in `proto/wimpd_proto.h`. A program makes them through the calls of `libriscos/riscos_ctl.h`, in the C++ namespace `riscos::ctl`, or with `wimpctl` from a shell.

```mermaid
sequenceDiagram
    participant R as Test runner
    participant W as wimpd with --control
    participant T as Test program
    participant P as Program under test
    R->>W: start wimpd
    R->>T: start the test
    T->>W: click and key requests
    W->>P: Wimp events
    P->>W: redraws
    T->>W: WD_CTL_SHOT
    W-->>T: PNG written
    T->>W: WD_CTL_QUIT
```

*A test driving the desktop through the control connection*

### wimpctl

`tools/wimpctl` drives wimpd from the command line:

```
wimpctl pointer X Y B | click X Y B | drag X0 Y0 X1 Y1 B | key CODE | modifiers M
        scroll DX DY | shot FILE.png | theme NAME | stats | windows
        iconbar | menus | close H | quit
```

Coordinates are OS units. B is a button mask: 4 SELECT, 2 MENU, 1 ADJUST. `scroll` acts as a wheel, `iconbar` and `menus` list the icon bar and the open menus, and `close` asks the owner of window H to close it. The tool connects to `$ROSLIN_WIMPD`, and exits with 0 on success, 1 on an error (`wimpctl: wimpd was not started with --control, and refuses` for `WE_NO_CONTROL`), and 2 for a bad command or when wimpd is not running.

### The test suites

The tests are programs and scripts under `tests/`. One table, `tests/suites.tab`, names every suite. Each row has these columns, separated by spaces:

| Column | Meaning |
|---|---|
| suite | The suite's name |
| program | The test program, `out/<target>/<program>` |
| args | A kind (`self`, `decl`, `apps` or `engines`), then `+WORD` for each further argument |
| host | The time limit on the host in seconds, or `-` if the suite does not run there |
| box | The time limit in a box in seconds, or `-` |
| tags | Comma-separated tags, such as `quick`, `manual` and `3d` (a 3D game drawn in software, run one at a time in a box), or `-` |
| what | Free text to the end of the line |

A suite that is not run is counted with the failures.

| Command | What it does |
|---|---|
| `tests/run-host.sh [WORD...]` | Runs the chosen suites on the Mac, each with its own wimpd and soundd |
| `tests/run-box.sh arm\|intel [WORD...]` | Stages a shared folder, starts a box, and runs the chosen suites in it |
| `tests/run-metal.sh mini\|macbook\|air [WORD...]` | Runs suites on a real machine, through its control shell |
| `tests/gate.sh quick\|full [WORD...]` | Builds, then runs the runners on the gate's targets |
| `tests/repeat.sh SUITE N` | Runs one suite N times and keeps each failure |

A WORD chooses the suites whose name, program or tag it matches. With no words, every suite not tagged `manual` is chosen. A runner refuses to run on binaries older than their sources.

Each runner ends with one line:

```
GATE <target>: N passed, M failed[, K not run]
```

### A test program

A test program prints a `PASS` or `FAIL` line for each check, and ends with `ALL PASSED: 0 failed` or `FAILED: n failed`. It is run in one of two forms:

| Form | Command line |
|---|---|
| Host | `<prog> OUTDIR [APPS-OR-ENGINES-DIR] [WORD...]`, with `ROSLIN_WIMPD` and the rest of the environment set by the runner |
| Box | `<prog> --box OUTDIR WIMPD RES KIND-ARGS [WORD...]` |

In the box form the program sets `ROSLIN_RES` to RES and `ROSLIN_WIMPD` to its own socket, starts its own wimpd with `--theme Classic --control`, waits up to 5 s for the socket, runs its checks, then sends the quit control request and waits for wimpd to end.

On the host the runner gives each suite its own `ROSLIN_WIMPD`, `ROSLIN_SOUNDD`, `ROSLIN_HOME` (`<out>/home`), and `ROSLIN_SOUND=file:<out>/sound.wav`, so that sound is written to a file. A suite's logs are in `out/test/<suite>`: `test.log`, `wimpd.log`, `soundd.log`, `result` and `sound.wav`.

Graphics and VDU output are compared with RISC OS 5.30 running on emulated Raspberry Pi 4 machines (the farm). `tests/robusttest` stops and kills tasks in every state and kills wimpd under them, and `tests/wirefuzz` sends malformed packets to wimpd under the sanitizers.

## The calls

These are declared in `libriscos/riscos_ctl.h`, in the namespace `riscos::ctl`. The calls that return `int` return 0, or a `WE_` error from wimpd: `WE_NO_CONTROL` when wimpd was not started with `--control`.

### `riscos::ctl::connect()`

**Prototype**

```
bool connect();
```

**On exit**

Returns true if the connection to `$ROSLIN_WIMPD` is open.

**Use**

Connects once, and later calls return true immediately. Every other call here requires it.

### `riscos::ctl::pointer()`

**Prototype**

```
int pointer(int32_t x, int32_t y, int32_t buttons);
```

**On entry**

*x* and *y* are screen OS units. *buttons* is the mask of buttons held: 4 SELECT, 2 MENU, 1 ADJUST.

**Use**

Moves the pointer and sets the buttons, as the mouse would.

**Related calls**

`click()`, `drag()`

### `riscos::ctl::click()`

**Prototype**

```
int click(int32_t x, int32_t y, int32_t buttons);
```

**Use**

Presses the buttons at the point, then releases them.

### `riscos::ctl::drag()`

**Prototype**

```
int drag(int32_t x0, int32_t y0, int32_t x1, int32_t y1, int32_t buttons, int steps = 8);
```

**Use**

Presses the buttons at the first point, moves to the second in *steps* steps, and releases them.

### `riscos::ctl::key()`

**Prototype**

```
int key(int32_t code);
int modifiers(int32_t mods);
```

**Use**

`key()` types a key by its Wimp key code. `modifiers()` holds the modifiers in *mods* from now on: `WM_SHIFT` (1), `WM_CTRL` (2) and `WM_ALT` (4).

### `riscos::ctl::hold()`

**Prototype**

```
int hold(int32_t internal_key, bool down);
```

**Use**

Holds a key down (*down* true) or releases it, by its internal key number (`INKEY(-n)` tests key n - 1). This sets the mirror's held keys, as a real key would. Nothing is typed.

### `riscos::ctl::rawkey()`

**Prototype**

```
int rawkey(int32_t code, int32_t value);
```

**On entry**

*code* is Linux's code for the key. *value* is 1 when it is pressed, 0 when it is released and 2 when it repeats.

**Use**

Sends a keyboard's own key, as a device gives it. The layout in use makes it into the character it types.

### `riscos::ctl::scroll()`

**Prototype**

```
int scroll(int32_t dx, int32_t dy);
```

**Use**

Acts as a wheel. The window under the pointer scrolls by *dx*, *dy*, and *dy* above 0 is up.

### `riscos::ctl::shot()`

**Prototype**

```
int shot(const std::string &png);
```

**Use**

wimpd composes the screen and writes it as a PNG file at the path *png*.

### `riscos::ctl::theme()`

**Prototype**

```
int theme(const std::string &name);
```

**Use**

Sets the desktop's theme by name.

### `riscos::ctl::stats()`

**Prototype**

```
std::string stats();
```

**On exit**

Returns wimpd's statistics as text.

### `riscos::ctl::menus()`

**Prototype**

```
std::string menus();
```

**On exit**

Returns the open menus, as wimpd has them.

**Use**

The first line is `task T levels N`. Each level then gives `level L node N box x0 y0 x1 y1 title T`, or `level L dialogue H` for a dialogue box shown as the submenu, followed by its items: `item L K y y0 y1 arrow AX flags F sub S window W shaded 0|1 text T`. Coordinates are screen OS units.

### `riscos::ctl::titles()`

**Prototype**

```
std::string titles();
```

**On exit**

Returns the open windows, front first, one line each: `window H task T title ...`, with the current title.

### `riscos::ctl::windows()`

**Prototype**

```
std::string windows(int *err = nullptr);
```

**On exit**

Returns the open windows with their places, front first, one line each. `*err`, if given, receives the request's error (`WE_NO_CONTROL` from a wimpd without `--control`), and the text is then empty.

**Use**

Each line is `window H task T box X0 Y0 X1 Y1 scroll SX SY flags F parent P caret C name N title ...`. The box is the visible area in screen OS units, F the Wimp's window flags, P the parent's handle (0 for none), C 1 if the caret is in it, and N the task's name with `_` for each space.

### `riscos::ctl::iconbar()`

**Prototype**

```
std::string iconbar(int *err = nullptr);
```

**On exit**

Returns the icon bar's icons, one line each: `icon H task T box X0 Y0 X1 Y1 name N`. `*err` is as for `windows()`.

### `riscos::ctl::window()`

**Prototype**

```
int window(int32_t handle, int op);
```

**Use**

Asks a window's owner to bring it to the front (*op* 1) or to close it (*op* 2), as a click on its title bar or its close icon does.

### `riscos::ctl::frames()`

**Prototype**

```
int frames(int32_t handle, uint32_t *count, uint64_t *at_us);
int frames(int32_t handle, uint32_t *count, uint64_t *at_us,
           uint64_t *forced_us, uint64_t *fetched_us);
```

**On exit**

`*count` is the number of frames of the window that wimpd has shown, and `*at_us` when it showed the last one, in microseconds. `*forced_us` is when a redraw of it was last asked for and `*fetched_us` when its task last fetched one.

**Use**

Lets a test measure how soon a change reaches the screen.

### `riscos::ctl::lock()`

**Prototype**

```
std::string lock(int op, int helper = -1, int *err = nullptr);
```

**On entry**

*op* 1 locks the screen immediately, and 0 only queries its state. *helper*, if 0 or more, is a test's stand-in for the hardware key's helper, a socket wimpd keeps.

**On exit**

Returns the lock's state, as `NAME VALUE` lines: `state locked|unlocked`, `why`, `keys enrolled|none`, `helper yes|no`, `onblank`, `onkey`, `taken N`, `busy 0|1`, `say TEXT`. `*err`, if given, receives the request's error.

**Use**

Volume 4 describes the hardware key and the lock screen. A stand-in helper is refused when roslin-init gave wimpd the real one.

### `riscos::ctl::quit()`

**Prototype**

```
int quit();
```

**Use**

Ends wimpd with `WD_EXIT_QUIT` (0). Every task then ends with exit status 71.

## Application notes

### A test that drives a program

A test in a box starts its own wimpd with `--control`, starts the program under test as a task, and drives it:

```
using namespace riscos;
if (!ctl::connect()) return fail("no wimpd");
ctl::click(400, 600, 4);                  /* SELECT on the icon */
ctl::key('A');
std::string w = ctl::windows();
if (w.find("title Untitled") == std::string::npos) fail("no new window");
ctl::shot(out + "/after.png");
ctl::quit();
```

The pictures it takes can be compared with pictures of the same program on RISC OS 5.30.

### Waiting for wimpd

`wimp_sync()` (Volume 2) waits until wimpd has handled everything a task has sent, including requests sent without waiting for an answer. A test that is itself a task calls it before taking a picture of the screen.
