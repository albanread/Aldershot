# How a program reaches RISC OS

On RISC OS a program calls the operating system through SWIs, and the desktop through the Window Manager's SWIs. ROSLIN has the same calls, but its kernel is Linux and has no SWIs. This chapter explains how a C or C++ program on ROSLIN reaches RISC OS's calls, which libraries and headers it uses for them, and how to choose among them.

## A program on ROSLIN

A ROSLIN program is a Linux process. It can use the whole of Linux through the C library: files, sockets, threads and the clock. What makes it a RISC OS program is libriscos, the library in `libroslin.a`, with which it is linked:

- **libriscos's OS layer** provides RISC OS's view of the system: file types, RISC OS names such as `Home.Documents.Notes`, system variables, `*` commands, and running files as the Filer does.
- **libriscos's Wimp client** makes the program a task on the desktop. The window manager is `wimpd`, a separate program, and each task communicates with it over a socket and shared memory. The calls keep the Window Manager's names and meanings.
- **The SWI layer** answers SWIs inside the program itself. A call of `_swix(Wimp_CreateWindow, ...)` does not trap into a kernel. Instead, libriscos looks the SWI up in a table, converts its registers into one of its own calls, and returns RISC OS's result. More than 400 SWIs are answered, whole or in part.
- **Declaritive** builds windows from a description, over the Wimp client.
- **The look** draws the desktop's windows and icons with Skia, in the program's own process, into a surface that `wimpd` displays on the screen.

```mermaid
flowchart TD
    P["Your program"] -->|"_swix()"| S["The SWI layer"]
    P -->|"dk_ calls"| D["Declaritive"]
    P -->|"wimp_ and ro_ calls"| L["libriscos"]
    S --> L
    D --> L
    L -->|"socket and shared memory"| W["wimpd, the window manager"]
    L -->|"the C library"| K["The Linux kernel"]
```

All of this runs in the program's own process. A desktop program is one process, plus `wimpd`, which every task shares.

## The ways in

A C or C++ program reaches RISC OS's calls in one of five ways. All of them link the same library, and a program may use more than one.

| Way | Header | What it is like | Use it for |
|---|---|---|---|
| Declaritive | `declaritive.h` | Windows described in JSON; the program answers named events | Most desktop programs: forms, lists, tables, buttons, menus, save boxes, canvases |
| The Wimp's typed calls | `riscos_wimp.h` | C functions with the Window Manager's names: `wimp_create_window()`, `wimp_poll()`, `wimp_redraw()` | A program that draws its own windows, with ROSLIN's painting calls |
| The SWIs | `swis.h`, `kernel.h` | `_swix(Wimp_Poll, ...)`, as in RISC OS's C library | A program written as for RISC OS, or one that needs a SWI no other header provides |
| RISC_OSLib | `wimpt.h`, `event.h`, `win.h` ... | RISC OS's own C library for desktop programs | Programs written for RISC_OSLib on RISC OS, or new ones in its style |
| The OS calls | `riscos_os.h` | `ro_host_path()`, `ro_file_type()`, `os_cli()` | File types, RISC OS names and `*` commands, in any program |

A command-line program that only reads and writes files needs none of these, because the C library is enough. It may still use `riscos_os.h` to read file types or RISC OS names.

## The headers

ROSLIN's headers are in `/roslin/sdk/roslin/include`, which `*CC`, `*C++` and `!Code` put on the include path. A Makefile names it with `-I$(SDK)/roslin/include`. `kernel.h` and `swis.h` are in `riscosc` inside it, which is on the path too, so a program includes them as RISC OS programs do: `#include "swis.h"`. Every header compiles as C and as C++.

| Header | Provides |
|---|---|
| `riscosc/kernel.h` | `_kernel_oserror`, `_kernel_swi`, `_kernel_osbyte` and RISC OS's other `_kernel_` calls |
| `riscosc/swis.h` | `_swix`, `_swi`, the register masks, and the numbers of the SWIs ROSLIN answers |
| `declaritive.h` | Declaritive for C and C++: the whole library, in the header |
| `decl_app.hpp` | Declaritive for C++ as `!CppIDE`'s programs use it, over `decl_roslin.h` |
| `decl_3d_scene.h`, `decl_3d.h`, `decl_3d.hpp` | 3D views: a scene, or OpenGL ES (see [3D views](07-declaritive.md#3d-views)) |
| `decl.h`, `json.h` | Declaritive's lower layer, which ROSLIN's own programs use |
| `riscos_os.h` | File types, names, access, running files, `*` commands, `OS_ReadArgs` |
| `riscos_wimp.h` | The Wimp: tasks, windows, icons, menus, the icon bar, messages, redraw and painting, system variables |
| `wimpd_proto.h` | The structures of the Wimp's protocol, which `riscos_wimp.h` uses |
| `riscos_gamepane.h` | The game pane's calls |
| `gpcanvas.h`, `gpblock.h` | The game pane's canvas, for a program that draws its pixels itself |
| `riscos_gamepad.h` | Game controllers |
| `riscos_clip.h` | The clipboard, with several formats offered at once |
| `riscos_unsaved.h` | The question about work that is not saved |
| `riscos_stroke.h` | The pointer's whole path, for a program that draws as it moves |
| `riscos_taskwindow.h` | Task windows |
| `riscos_spawn.h` | Starting programs with their output captured |
| `riscos_throwback.h` | Throwback: sending errors to an editor |
| `riscos_workers.h` | A pool of worker threads, like RISC OS's Worker module |
| `riscos_sound.h`, `riscos_synth.h` | Sound and the synthesiser |
| `riscos_drawfile.h` | Drawing a DrawFile |
| `riscos_pdriver.h` | Printing |
| `riscos_archive.h` | Archives as directories, in ROSLIN's own programs |
| `riscos_lang.h`, `riscos_spell.h` | Spelling and grammar, with `-lroslin_lang` |
| `riscos_colourpicker.h` | The colour picker |
| `riscos_lineedit.h` | A line editor for a command-line program |
| `riscos_taskmanager.h` | The Task Manager's view of the tasks |
| `riscos_debug.h` | The debug channel to `!Code` |
| `riscos_automate.h`, `riscos_rosapps.h`, `riscos_cell.h`, `riscos_ctl.h` | ROSLIN's own: automation, ROSAPPS engines, cells, the desktop's control socket |
| `tk/roslin_tk.h` | Tk, the toolkit, from C |

The header files themselves are the reference for each call, because every function has a comment that describes what it does, what it takes and what it returns. Open them in `!Code`, where F4 on a call goes to its declaration.

## What is the same as RISC OS, and what is not

The calls keep RISC OS's names, numbers and meanings. These are the differences that a C programmer meets:

- **Registers are 64 bits, blocks are 32.** A RISC OS block, such as a window definition or a poll block, is made of 32-bit words. An address stored in a block must fit in 32 bits, so a block, and whatever it points at, is kept in static data, which in a static program lies below 4 GB. Pointers passed in registers are passed whole. See [Calling SWIs](02-calling-swis.md#32-bit-words-in-blocks).
- **Names are Linux paths underneath.** RISC OS names are converted to Linux paths, and a file's type is a `,xxx` suffix on its Linux name. A file name in a Wimp message is a Linux path when it reaches a program through `riscos_wimp.h`. See [Files, names and types](03-files-names-and-types.md).
- **Every task is a process.** A task cannot read another's memory, and a fault ends only the task that caused it. There is no Relocatable Module Area and there are no modules. The work of RISC OS's modules is done by libriscos inside the program, or by a service.
- **The desktop is pre-emptive.** A task that does not poll prevents its own windows from being redrawn and its menus from opening, but does not delay any other task.
- **Not every SWI is answered.** A SWI that ROSLIN does not know is answered with RISC OS's error `SWI &<number> not known` (&1E6), and recorded in the program's [SWI log](../guide/06-debugging.md#the-log-of-missing-swis).

## Choosing

- For a new desktop program, start with Declaritive. It handles the poll loop, the layout, the redraws, menus, save boxes and the clipboard, so a program is a few dozen lines. The `c-wimp` and `cpp-wimp` templates use it.
- For a program that draws its own window, such as a game or a chart, use a Declaritive `canvas` or `surface`, or `riscos_wimp.h` and its painting calls.
- For a program brought from RISC OS, keep its SWIs, because `swis.h` answers them as RISC OS's C library does. A program on RISC_OSLib is built with RISC_OSLib.
- For a program that draws as BBC BASIC draws, write VDU codes and run it in `!GraphTask`. For an arcade game, use the game pane.

## See also

- [Calling SWIs](02-calling-swis.md)
- [Declaritive](07-declaritive.md)
- [libroslin and linking](12-libroslin-and-linking.md)
