# The life of a task

A desktop application is a Wimp task, which is a program that has called `Wimp_Initialise` and so takes part in the desktop. On ROSLIN the window manager is `wimpd`, and each task is a Linux process that talks to it through libriscos. The calls and their meanings are RISC OS's own. This chapter describes the life of a task, from its start to its end, in the terms that every language's binding shares.

## The outline

Every task has the same outline:

1. It calls `Wimp_Initialise`, with its name, and becomes a task. The Task Manager lists it from then on.
2. It creates its windows, and an icon on the icon bar if it has one.
3. It loops, calling `Wimp_Poll`, which waits for the next event and returns its reason code and details.
4. It handles each event, for example by drawing a window, opening a menu, loading a file or answering a message.
5. When it is told to quit, or decides to, it calls `Wimp_CloseDown` and ends.

```mermaid
sequenceDiagram
    participant T as Task
    participant W as wimpd
    T->>W: Wimp_Initialise
    W-->>T: the task handle
    T->>W: Wimp_CreateWindow, Wimp_OpenWindow
    loop until it quits
        T->>W: Wimp_Poll
        W-->>T: a reason code and its block
        T->>W: its answer, such as Wimp_RedrawWindow
    end
    T->>W: Wimp_CloseDown
```

A task that uses Declaritive or Tk has the same outline, but the library makes the calls. The program describes its windows and handles the events that the library passes on. [Declaritive windows](02-declaritive-windows.md) and [Tk](03-tk.md) describe these methods.

## The poll loop

`Wimp_Poll` returns when there is something for the task to do. Its reason codes are these:

| Reason | Event |
|---|---|
| 0 | Nothing: a null event, returned only when the task asks for them |
| 1 | A window needs redrawing |
| 2 | A window is to be opened, moved or resized |
| 3 | A window's close icon was clicked |
| 4, 5 | The pointer left or entered a window |
| 6 | A mouse click |
| 7 | A drag ended |
| 8 | A key was pressed in the window with the caret |
| 9 | A menu choice was made |
| 10 | A scroll request |
| 11, 12 | The caret left or entered a window |
| 13 | The poll word changed |
| 17, 18 | A message from another task, 18 asking for a reply |
| 19 | A message was not answered |

A task masks out the null event unless it needs one, so that it uses no processor time while it waits. A task that must act at intervals, such as a clock, calls `Wimp_PollIdle`, which returns a null event no sooner than a given time.

A task must return to `Wimp_Poll` promptly. While it is busy elsewhere, its windows are not redrawn and its menus do not open.

## Windows and redraw

A window has a work area, the area that the program draws in, measured in [OS units](../glossary.md#o) with y counting upwards. A desktop pixel is 2 OS units. The window shows part of the work area, through its visible area and its scroll offsets.

When part of a window must be drawn, the task receives reason 1. It calls `Wimp_RedrawWindow`, draws, and calls `Wimp_GetRectangle` until there is nothing more to draw. To change a window's contents at another time, the task calls `Wimp_ForceRedraw` for the area, and draws in the next redraw.

On ROSLIN the task draws its windows into surfaces, which are pictures in shared memory that `wimpd` composes onto the screen. The library keeps the redraw calls' RISC OS meanings, so a program written for RISC OS draws as it did there.

## Menus

A click with the Menu button arrives as reason 6, with the buttons 2. The task opens its menu with `Wimp_CreateMenu`. A choice arrives as reason 9, with the numbers of the items chosen. `Wimp_CreateMenu` with -1 closes the menus. Menus on ROSLIN are those of RISC OS. They open on the Menu button, at the pointer, and there is no menu bar.

## The icon bar

`Wimp_CreateIcon` with the window handle -1 places an icon on the right of the icon bar, where applications appear, and -2 places it on the left, where discs appear. A click on it arrives as reason 6, with the window handle -2. By RISC OS convention, Select on an application's icon opens its main window and Menu opens a menu with Info and Quit.

## Messages and files

Tasks talk to each other with messages, which arrive as reasons 17 and 18. The word at offset 16 of the block is the message's action.

| Action | Message | Meaning |
|---|---|---|
| 0 | `Message_Quit` | The desktop asks every task to end, for example at shut-down |
| 1 | `Message_DataSave` | Another task offers a file to be saved into this one |
| 2 | `Message_DataSaveAck` | The answer to a save, with the name to save to |
| 3 | `Message_DataLoad` | A file was dropped on one of the task's windows or its icon |
| 4 | `Message_DataLoadAck` | The answer to a load |
| 5 | `Message_DataOpen` | A file was double-clicked, and this task may open it |

On ROSLIN the file names in these messages are Linux paths. A task written for RISC OS that works with RISC OS names is given the names it expects by its language's binding, as that language's manual describes.

## Templates

A RISC OS template file, of type &FEC, contains windows designed in a template editor. BBC BASIC loads them with `Wimp_OpenTemplate` and `Wimp_LoadTemplate`, as on RISC OS. ROSLIN's other languages describe their windows with Declaritive, which replaces templates.

## Quitting

A task decides for itself when to end. This is usually when the user chooses Quit from its menu, when its main window is closed and it has no icon on the icon bar, or when it receives `Message_Quit`, which it must always obey. It then calls `Wimp_CloseDown` and exits.

## The bindings

| Language | The task's calls |
|---|---|
| BBC BASIC | `SYS "Wimp_Initialise"` and the other Wimp SWIs, with blocks made with `DIM` |
| C and C++ | The typed calls of `riscos_wimp.h`, which have the Wimp's names in lower case, such as `wimp_initialise()`, `wimp_poll()` and `wimp_close_down()`; the SWIs through `_swix()`; or Declaritive's `declaritive.h` |
| Mojo | The modules `riscos.wimp`, `riscos.desktop` and `riscos.declaritive` |
| Lua, BCPL, Modula-2, Forth, Scheme | The Wimp's SWIs, and a Declaritive library |
| Tcl, Lisp, FasterBASIC | Declaritive |
| Beef | Declaritive windows and SWIs, through its library `RiscOs` |
| Dylan, Logo | Declaritive |
| Oberon | The module `Wimp`, whose windows are Declaritive's |
| Python | Declaritive windows, through `declaritive`, and Tk, through `tkinter` |
| Smalltalk | Its own window classes |
| Erlang, Elixir, Gleam | None. A program serves a web page instead, which `!Browser` shows |
| Pascal | None |

[Targets by language](../languages/01-targets-by-language.md#desktop-applications) lists the chapter of each manual.

A short complete BBC BASIC task that opens a window and draws circles in it is in the BBC BASIC manual's chapter [Desktop programs](../../bbcbasic/riscos/04-wimp-programs.md).

## See also

- [Declaritive windows](02-declaritive-windows.md)
- [Tk](03-tk.md)
- [ROSAPPS engines](04-rosapps-engines.md)
- [Application directories and file types](../guide/03-applications-and-file-types.md)
