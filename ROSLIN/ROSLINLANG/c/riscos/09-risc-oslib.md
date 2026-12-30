# RISC_OSLib

RISC_OSLib is RISC OS's own C library for desktop programs, and Edit, Draw and Paint are written with it. It provides an event loop that dispatches the Wimp's events to a handler for each window, menus built from a short description, dialogue boxes from a Templates file, icon bar icons, the data transfer protocol, text windows, sprites and fonts. ROSLIN builds RISC_OSLib from RISC OS's sources, and the SDK includes it, so that a program written for it on RISC OS builds on ROSLIN with its sources unchanged, or nearly so, and new programs can be written in its style. This chapter describes how such a program is built and runs on ROSLIN. RISC_OSLib's own functions are described in its headers.

## In the SDK

| Part | Where |
|---|---|
| The headers | `/roslin/sdk/roslin/rlib/include`: `wimp.h`, `wimpt.h`, `win.h`, `event.h`, `baricon.h`, `menu.h`, `dbox.h`, `template.h`, `res.h`, `resspr.h`, `msgs.h`, `werr.h`, `saveas.h`, `xfersend.h`, `xferrecv.h`, `txt.h`, `sprite.h`, `font.h`, `flex.h`, `heap.h`, `os.h`, `bbc.h`, `colourtran.h`, `drawfobj.h` and the rest |
| The library | `/roslin/sdk/roslin/lib/librlib.a`; `librlib_g.a` is the same built for the debugger |
| The 32-bit-clean start | `/roslin/sdk/roslin/lib/lowmem.o` |
| The sources | `/roslin/sdk/roslin/rlib/src`, for the debugger to show RISC_OSLib's own lines |

Each header begins with a comment that describes its calls, as RISC OS's manuals do. `README.h` lists the modules.

## Building

`*CC` and `!Code` recognise a RISC_OSLib program by its `#include` lines. A source that includes `"wimpt.h"`, `"wimp.h"`, `"event.h"`, `"win.h"`, `"baricon.h"`, `"dbox.h"`, `"werr.h"`, `"template.h"`, `"resspr.h"`, `"saveas.h"`, `"xfersend.h"`, `"xferrecv.h"`, `"visdelay.h"`, `"txt.h"`, `"menu.h"`, `"res.h"` or `"msgs.h"` (in double quotes) is built with RISC_OSLib. RISC_OSLib is a C library, so a C++ source is not built this way.

```
*CC c.hello
```

The options it is built with are these, after the usual ones:

| Options | Why |
|---|---|
| `-fms-extensions` | RISC_OSLib's blocks have 32-bit pointer fields, written `__ptr32 __uptr` |
| `-funsigned-char` | RISC OS's compiler's `char` is unsigned |
| `-fno-PIE`, and `-no-pie` when linking | The program is loaded at a fixed, low address |
| `-Wno-int-conversion` | RISC OS's C passes addresses as `int`s |
| `-DFIELDNUM -DBIG_WINDOWS -DSETOPTIONS -DALLOW_OLD_PATTERNS -DSET_MISC_OPTIONS -DSIGOSERROR=SIGUSR1` | RISC_OSLib's own build options |
| `-ftrivial-auto-var-init=zero` | A SWI's output is written as one 32-bit word, so the upper half of a local variable that receives an address must be zero |
| `-Dmain=ro_main -Dsignal=ro_signal` | The program's `main` and `signal` are renamed, so that `lowmem.o`'s run first |
| `-Dputs=ro_puts -Dprintf=ro_printf -Dputchar=ro_putchar` | What the program prints is drawn in the window while a redraw is open, and otherwise goes to standard output |
| `-I/roslin/sdk/roslin/rlib/include -include stddef.h -include swinames.h -include rl_names.h` | RISC_OSLib's headers, RISC OS's SWI names, and the renaming of RISC_OSLib's functions whose names libriscos also uses |

The program is then linked with `lowmem.o`, `-lrlib` and the desktop's libraries. In a Makefile, the SDK's `rlib.mk` gives all of this. It sets `CC`, and adds what is needed to `CFLAGS`, `LDFLAGS` and `LIBS`, as the SDK's example `counterproj` shows:

```make
include $(SDK)/roslin/rlib/rlib.mk

CFLAGS += -O1 -g -Wall

!Hello/!RunImage: hello.o
	$(CC) $(LDFLAGS) hello.o $(LIBS) -o $@
```

Put your own options after the `include`, with `+=`. A Makefile can also name the options itself:

```make
RL      = $(SDK)/roslin/rlib/include
CFLAGS  = -O1 -g -Wall -I$(SDK)/roslin/include -I$(SDK)/roslin/include/riscosc \
          -fms-extensions -fno-PIE -funsigned-char -Wno-int-conversion \
          -ftrivial-auto-var-init=zero \
          -DFIELDNUM -DBIG_WINDOWS -DSETOPTIONS -DALLOW_OLD_PATTERNS -DSET_MISC_OPTIONS \
          -DSIGOSERROR=SIGUSR1 -Dsignal=ro_signal -Dmain=ro_main \
          -I$(RL) -include stddef.h -include $(RL)/swinames.h -include $(RL)/rl_names.h
LIBS    = -no-pie $(SDK)/roslin/lib/lowmem.o -L$(SDK)/roslin/lib -lrlib \
          -lroslin -lskpdf -lskia -lfreetype2 -lpng -lzlib -lskcms -lc++ -lc++abi -lunwind

!Hello/!RunImage: hello.o
	$(CC) hello.o $(LIBS) -o $@
```

For the debugger, link `-lrlib_g` in place of `-lrlib`. `!Code` does this itself when F5 builds a RISC_OSLib program.

## The 32-bit-clean process

RISC OS's C code keeps addresses in `int`s, and RISC_OSLib's blocks lay pointers out as 32-bit words. On ROSLIN a 64-bit program keeps these working by running with every address it can hold below 2 GB, as a *32-bit-clean process*. `lowmem.o` sets this up:

- its `main` copies the program's arguments into low memory, maps a 16 MB stack at &10000000, and calls the program's own `main`, renamed `ro_main`, on a thread on that stack;
- its `malloc`, `free`, `calloc` and `realloc` allocate memory from a 1 GB heap at &20000000;
- the program is linked static and not position-independent, so its code and data are low too.

| Limit | Value |
|---|---|
| The heap | 1 GB, at &20000000 |
| The stack | 16 MB, at &10000000 |
| Every address the program holds | Below 2 GB |

A RISC_OSLib program may therefore store any address in a block, or in an `int`, as on RISC OS, and `_kernel_swi`, whose registers are `int`s, works for it.

## A program

```c
/* Hello: a RISC_OSLib program. An icon on the icon bar; Select on it
 * says hello, Menu on it gives Quit. */
#include <stdlib.h>

#include "wimp.h"
#include "wimpt.h"
#include "win.h"
#include "event.h"
#include "baricon.h"
#include "menu.h"
#include "werr.h"

static menu bar_menu;

static void bar_click(wimp_i icon)
{
    (void)icon;
    werr(0, "Hello from RISC_OSLib");
}

static void bar_choice(void *handle, char *hit)
{
    (void)handle;
    if (hit[0] == 1) exit(0);           /* the first item: Quit */
}

int main(void)
{
    wimpt_init("Hello");
    baricon("application", 1, bar_click);
    bar_menu = menu_new("Hello", "Quit");
    event_attachmenu(win_ICONBAR, bar_menu, bar_choice, 0);
    for (;;)
        event_process();
}
```

- `wimpt_init()` makes the program a task.
- `baricon()` adds an icon to the icon bar, from a sprite in the Wimp's pool (sprite area 1), and names the function a Select click calls.
- `menu_new()` creates a menu from a title and a description: items separated by commas, `|` for a dotted line after an item, `>` before an item that leads to a dialogue box.
- `event_attachmenu()` attaches a menu to a window, here `win_ICONBAR`, the icon bar. The function receives the choice as a string of item numbers, one for each level, counting from 1.
- `event_process()` polls once and passes the event to the handlers, and is the program's whole loop.
- `werr()` reports an error in a box. With a first argument of 1, it then ends the program.

The SDK's example `counter.c`, written with `wimpt`, `win` and `event`, is a window made from a block, with an indirected icon whose count increases at each click.

## Resources

A RISC_OSLib application keeps its resources in its application directory, as on RISC OS:

| File | Read by |
|---|---|
| `Messages` | `msgs_init()`, then `msgs_lookup()` |
| `Templates` | `template_init()`, then `dbox_new()` for each dialogue box |
| `Sprites` | `resspr_init()` |

`res_init("Hello")` tells RISC_OSLib the program's name, by which it finds its directory through `Hello$Dir`. A `!Run` for such a program sets the variables RISC_OSLib reads:

```
Set Hello$Dir <Obey$Dir>
Set Hello$Path <Hello$Dir>.
Set RISC_OSLibrary$Path <Hello$Dir>.Library.
IconSprites <Hello$Dir>.!Sprites
Run <Hello$Dir>.!RunImage %*0
```

## Faults

A program linked with `lowmem.o` reports a fault as RISC OS's C library does. The error box shows `Internal error: abort on data transfer at &<address>` (a bad pointer), `Internal error: undefined instruction at &<address>`, `Divide by zero` or `Floating point exception`, and the program ends. A handler the program sets with `signal()` for SIGSEGV, SIGBUS, SIGILL or SIGFPE is called first, with the error set. On AArch64, a read from the first 4 KB of memory reads as zero, as page zero does on RISC OS.

## What differs from RISC OS

- RISC_OSLib's functions whose names libriscos also has (its `wimp_poll`, for example) are renamed inside the library by `rl_names.h`. A program uses RISC_OSLib's names as RISC_OSLib spells them, and does not mix them with `riscos_wimp.h`.
- `flex`, RISC_OSLib's shifting heap, is ROSLIN's own version, in which blocks are ordinary heap memory and nothing moves.
- `wimp_save_fp_state_on_poll()` and `wimp_corrupt_fp_state_on_poll()` do nothing, because each task is its own process.
- A local variable of pointer size whose address is passed for a SWI's output register has only its low 32 bits written. `-ftrivial-auto-var-init=zero`, which `*CC`, `!Code` and `rlib.mk` give, keeps the upper half zero.

## See also

- [How a program reaches RISC OS](01-how-a-program-reaches-riscos.md)
- [A Wimp task on SWIs](06-a-wimp-task-on-swis.md)
- [Building programs](../guide/03-building-programs.md#what-a-program-is-linked-with)
