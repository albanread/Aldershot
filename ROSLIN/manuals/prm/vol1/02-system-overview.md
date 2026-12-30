# System overview

## Introduction and Overview

At run time ROSLIN is a set of Linux processes. Process 1 is `roslin-init`. It starts the services, the window server wimpd and the desktop's first tasks. Every desktop program is a separate process that links libriscos and communicates with wimpd. The processes communicate only through Unix sockets, pipes and named shared memory.

This chapter describes the processes, the layers of code inside a program, and how a program becomes a Wimp task and gets its windows onto the screen. The details of each part are in the chapters and volumes named at the end of each section.

## Technical details

### The design principles

Five rules govern the whole system, and a program can rely on them:

1. Nothing is shared by default. A program's memory is its own, and a fault in a program ends that program only.
2. What is shared is named, small and guarded. Each structure that two processes use has one writer and its own guard.
3. There is no global lock. A program waits only for the one structure it needs.
4. No program can hold up the desktop. A task that computes, sleeps, stops reading or dies has no effect on the other tasks.
5. wimpd does not do a program's work. A program draws its own windows' work areas and icons in its own process.

Two further rules follow. A program written for RISC OS keeps its RISC OS calls and memory layouts, and the system adapts to it. One process owns each device: soundd owns the sound output, the presenter (or wimpd, when there is no presenter) owns the display card, roslin-netd owns the Wi-Fi radio, and roslin-btd owns the Bluetooth radio.

### The processes

```mermaid
flowchart TD
    Init[roslin-init]
    Wimpd[wimpd]
    Present[roslin-present]
    Soundd[soundd]
    Services[Other services]
    Task[A task]
    Engine[Engine process]
    Init --> Wimpd
    Init --> Soundd
    Init --> Services
    Wimpd -->|layer list| Present
    Task -->|socket and memory| Wimpd
    Task -->|sound ring| Soundd
    Task -->|lines and page| Engine
```

*The main processes of a running ROSLIN machine*

| Process | Program | Role |
|---|---|---|
| roslin-init | `init/roslin-init.cpp`, `init/machine.c` | Process 1. It mounts the discs, starts the services and the desktop, reaps every process and powers the machine off |
| wimpd | `wimpd/wimpd.cpp`, `wimpd/compose.cpp` | The window server. It has a Wimp thread and a compose thread |
| roslin-present | `presenter/roslin-present.c` | The GPU presenter. It shows wimpd's layer list on the panel. It runs only on a machine that uses it |
| soundd | `soundd/soundd.cpp` | The only owner of the sound output. It mixes clips and rings |
| roslin-synth | `synth/roslin-synth.c` | The music service, started on demand |
| roslin-netd | `netd/netd.cpp` | The owner of the Wi-Fi radio |
| roslin-btd | `btd/btd.cpp` | The owner of the Bluetooth radio, for game controllers |
| roslin-keyring | `apps/keyring/keeper.c` | The keyring's keeper, which holds the store of secrets |
| roslin-services | `services/roslin-services.cpp` | The service manager, which runs each background service in a cell |
| roslin-shares serve | `netd/shares.c` | The mount service for removable discs |
| A task | any program that links libriscos and calls `wimp_initialise()` | A Wimp task |
| A ROSAPPS shell | `apps/rosapp/rosapp.cpp` | The task that owns a ROSAPPS application's windows |
| An engine | an application's `Engine-<cpu>` | The process that owns a document and draws its page |
| A cell helper | `netd/fetch.c`, `netd/tls.c` | A short-lived confined process that does one network job |

The kernel starts roslin-init. roslin-init starts roslin-netd, roslin-btd, the mount service, the service manager, soundd and the keyring's keeper, then wimpd, then the presenter if the display uses one, then the session's tasks. It restarts soundd and the keeper when they end, and wimpd and the session when wimpd dies. Chapter *Booting* gives the order in full.

### The layers inside a program

The code that a desktop program runs is built in layers. Each layer uses only the layers below it.

```mermaid
flowchart TD
    Apps[Applications]
    Reg[Register layer]
    Typed[Typed calls]
    Wire[Wire]
    Server[wimpd]
    Display[Display and presenter]
    Services[Services]
    Kernel[Linux kernel]
    Apps --> Reg
    Apps --> Typed
    Reg --> Typed
    Typed --> Wire
    Typed --> Services
    Wire --> Server
    Server --> Display
    Display --> Kernel
    Services --> Kernel
```

*The layers of code between a program and the kernel*

| Layer | What it does | Where it is described |
|---|---|---|
| Applications | The programs a person runs | Volume 5 |
| Widgets | Windows declared as JSON (Declaritive), and the link to ROSAPPS engine processes | Volume 2 (Declaritive), Volume 5 (the engines) |
| Register layer | RISC OS's SWIs and memory blocks, translated into typed calls | chapters *The SWI layer* and *System SWIs*, Volumes 2 and 3 |
| Typed calls | The Wimp client and the OS layer that every program links | Volume 2, chapter *The program environment* |
| Look | Drawing of furniture, icons, sprites and text | Volume 3 |
| Wire | The packets and shared memory between a task and wimpd | Volume 2 |
| Server | The window stack, input, menus, messages and the composed screen | Volume 2 |
| Display | Pixels to the panel, input from devices | Volume 3 |
| Services | Sound, network, secrets, printing, background services | Volume 4 |
| Process 1 | Boot, supervision and power | chapter *Booting* |

libriscos has two surfaces into the same Wimp:

- The *typed calls* (`libriscos/riscos_wimp.h`, `libriscos/riscos_os.h` and the other `riscos_*.h` headers) use ordinary C structures in the program's own (LP64) layout. ROSLIN's own programs use them.
- The *register layer* (`libriscos/swix.c` and the other `swix_*` files) accepts RISC OS's SWIs, with RISC OS's 32-bit memory blocks. Programs written for RISC OS use it, and so do the language runtimes. It is a veneer over the typed calls, and holds no window state of its own that changes the Wimp's behaviour.

A program may use either surface, or both.

### The kinds of program

ROSLIN runs these kinds of program. All of them are Linux processes, and all of them reach the Wimp through libriscos.

| Kind | How it is built | How it reaches the Wimp |
|---|---|---|
| ROSLIN's own programs | Ordinary LP64 C or C++ programs. Most of the desktop's share the library `libroslin.so.0`, and the others are static | The typed calls, often through Declaritive |
| RISC OS programs built 32-bit clean | RISC OS's C sources, linked static and not position-independent with `libriscos/lowmem.c` | SWIs through the register layer |
| BBC BASIC programs | Data for the BASIC interpreter, which is RISC OS 5's BASIC translated to C | `SYS` through the SWI bridge |
| ROSAPPS applications | A shared shell, `apps/rosapp`, and an engine for each processor | The shell uses Declaritive, and the engine draws a page in shared memory |
| Language runtimes | Static Linux programs in application directories | SWIs on arrays of registers, Declaritive, Tk or the engine link |
| Classic ARM programs | Run by `runarm32`, or `runarm26` for 26-bit code | Their SWIs go to the register layer |
| Services | Programs in a service directory, run by the service manager | None, because they serve the network or the machine |

A *32-bit-clean process* is a 64-bit Linux process whose image, heap, stack and arguments all lie below 2 GB. RISC OS's C code keeps addresses in 32-bit `int`s throughout, and in such a process every address fits. This kind of process exists only on Linux, because macOS maps nothing below 4 GB. Chapter *The SWI layer* describes it.

### What is shared between processes

wimpd's own state (the window stack, the queues, the menus) is touched only by its Wimp thread and needs no lock. A task never waits on that thread for a read, because it reads shared memory that wimpd writes.

| Structure | Writer | Readers | Guard |
|---|---|---|---|
| The mirror: window states, the stack, the pointer, the focus, menus, the icon bar, the theme | wimpd | every task | A sequence count. A reader retries and never blocks wimpd. A task's descriptor for it is read-only |
| A task's event ring | wimpd | that task | One writer and one reader, with atomic head and tail, and a `sleeping` word for the wake |
| A window's surface | its task draws; wimpd shows | the compose thread, a presenter | An atomic state word exchanged by compare-and-swap. The task never draws the buffer on show |
| The layer list | wimpd's compose thread | the presenter | A sequence count, and the presenter's acknowledgement before the pixels change again |
| A sound ring | one program | soundd | One writer and one reader |
| System variables | wimpd, on request | tasks, on request | wimpd's Wimp thread |
| Files | Linux | Linux | Linux |

## How a program becomes a task

A program becomes a Wimp task when it calls `wimp_initialise()`, or the SWI Wimp_Initialise.

```mermaid
sequenceDiagram
    participant T as Task
    participant W as wimpd
    participant O as Other tasks
    T->>W: WD_INITIALISE
    W-->>T: handle and mirror
    T->>W: WD_OPEN_RING
    W-->>T: event ring
    W->>O: Message_TaskInitialise
    T->>W: WD_POLLED
```

*How a program becomes a Wimp task*

The steps are these:

1. The program connects to wimpd's Unix stream socket, which is `$ROSLIN_WIMPD` or, when that is unset, `/run/roslin/wimp/sock` on Linux (`/tmp/roslin-wimpd.sock` on the Mac, which has no `/run`).
2. It sends `WD_INITIALISE` with the wire version `WD_VERSION` (8, in `proto/wimpd_proto.h`), its task name, and `$ROSLIN_START_TOKEN` if a parent started it with Wimp_StartTask. wimpd refuses any other version.
3. wimpd assigns the connection a task handle. The low 12 bits of the handle are non-zero and unique among the live tasks.
4. wimpd replies with the handle and a read-only descriptor for the mirror.
5. libriscos asks for the task's event ring with `WD_OPEN_RING`, and wimpd replies with the ring's descriptor.
6. wimpd broadcasts Message_TaskInitialise (&400C2) to the other tasks.
7. libriscos maps the mirror and the ring, and loads the look (the theme, the overrides of `Choices/Appearance`, the sprites) from `$ROSLIN_RES`.
8. At the task's first poll, libriscos sends `WD_POLLED`. If a parent is waiting in Wimp_StartTask, wimpd answers the parent then.

From then on the task polls. `wimp_poll()` reads events from the ring without a system call. When the ring is empty, the task sets the ring's `sleeping` word and waits on its socket, and wimpd writes `WD_KICK` on the socket only to wake a sleeping task. Requests that need no answer are marked `WD_NOREPLY` and sent in a batch before the task next waits. A null event is generated inside the task.

Events reach a task in the Wimp's order: queued events first, then redraws, then a null event.

### Errors that come late

Many requests are sent to wimpd without waiting for an answer: opening and closing windows, forcing a redraw, setting the extent, the title or the caret, and sending messages. libriscos checks their handles first. Such a call can still fail in wimpd if the object it names has disappeared in the meantime. That *late error* is reported at the task's next `wimp_poll()` or `wimp_sync()`, through the handler set with `wimp_set_error_handler()`. Volume 2 describes these calls.

### When wimpd goes

When wimpd ends, every task's socket closes. libriscos detects this at the task's next call that needs wimpd, writes a line to standard error and ends the task with exit status 71 (`WIMP_EXIT_DESKTOP_GONE`). A program that must outlive wimpd can call `wimp_on_desktop_gone()` to be notified instead. Every later call that needs wimpd then returns `WE_NO_TASK` immediately.

## How a window reaches the screen

A window's work area is drawn by its own task into the window's *surface*. A surface is shared memory with a 4096-byte header and two pixel buffers, each sized for the largest screen mode. One buffer is on show while the task draws the other. wimpd draws the window's furniture (the title bar, scroll bars and borders) itself, and composes the screen on its compose thread.

1. The task creates the window. wimpd creates the window's surface and passes its descriptor to the task.
2. The task opens the window. wimpd places it in the window stack and marks its visible area as invalid.
3. wimpd raises the ring's `redraw_seq`. At its next poll, after its queued events, the task fetches the redraw with `WD_POLL`. The redraw is one event that carries all its rectangles.
4. libriscos copies into the back buffer any pixels it lacks from the newest frame, clears the work area, calls the program's painter, and draws the icons and the caret.
5. libriscos marks the buffer as pending, records the area it changed, and sends `WD_REDRAW_DONE`.
6. wimpd's Wimp thread builds a new *scene*, an unchanging description of the layers from back to front, and hands it to the compose thread.
7. The compose thread takes the pending buffer by exchanging the surface's state word, and draws the damaged region of the screen.
8. The frame is sent to the display. With a GPU presenter, wimpd publishes a layer list instead, and the presenter shows each window's pixels from its surface directly.

Because a surface holds the whole visible work area, moving a window or uncovering it needs no redraw from the task. Only opening, scrolling, resizing and a forced redraw do. Volume 3 describes the compose thread and the presenter.

## How input reaches a task

wimpd reads the keyboard and the pointer. On a real machine it reads the evdev devices itself, even when a GPU presenter shows the screen. It turns them into Wimp events (clicks, drags, keys, Pointer_Entering and Pointer_Leaving, and scroll requests from the wheel) and writes each event into the ring of the task that owns the window. A key is sent to the task that has the caret. wimpd delivers each key only after the task that took the previous key has polled again. A key that no task uses is offered to hot-key windows and then given a default action.

## How tasks talk to each other

Tasks exchange Wimp messages through wimpd. A message can be sent to one task, to a window's owner, to an icon bar icon's owner, or to every task. A recorded message that no task answers before the sender polls again is returned to the sender as reason 19. Data transfer uses the RISC OS protocols: DataSave, DataSaveAck, DataLoad and DataLoadAck through a file, and RAMFetch and RAMTransmit through memory. For a memory transfer, wimpd grants the receiver permission to write into the sender's named buffer and copies the bytes itself. Volume 2 describes the messages.

## How a program reaches the other services

A program reaches each service through a library call that hides the connection:

| Service | Connection | Calls |
|---|---|---|
| wimpd | Stream socket `$ROSLIN_WIMPD`, the mirror, the event ring, surfaces | `libriscos/riscos_wimp.h` (Volume 2) |
| soundd | Stream socket `$ROSLIN_SOUNDD`, and a shared ring for each stream | `libriscos/riscos_sound.h` (Volume 4) |
| roslin-netd | Its own protocol (`proto/netd_proto.h`) | Volume 4 |
| The keyring's keeper | A `SOCK_SEQPACKET` socket | Volume 4 |
| A cell helper | Descriptors handed to it | chapter *Privilege and cells* |
| An engine | Lines on descriptor 3 and a page on descriptor 4 | Volume 5 |

System variables are held in wimpd and are the same for every task. `*Set` in one task is seen immediately by every other task. Chapter *The program environment* describes them.

## The environment a program inherits

roslin-init sets these environment variables for every program it starts, and a program started from the desktop inherits them:

| Variable | Value |
|---|---|
| `PATH` | `$home/bin`, where `$home` is ROSLIN's own directory, which is `/roslin` on a disc boot |
| `HOME`, `ROSLIN_HOME` | The home directory. On a disc boot both are `/home` |
| `ROSLIN_RES` | `$home/res`: themes, Wimp sprites, fonts, wallpapers |
| `ROSLIN_WIMPD` | `/run/roslin/wimp/sock`, in a folder that only the desktop's user can use (0700) |
| `ROSLIN_SOUNDD` | `/tmp/roslin-soundd.sock` |
| `ROSLIN_SOUND` | soundd's output, from `roslin.sound`, or `choice` |
| `ROSLIN_DISCS` | `Home=/home;System=/roslin`, on a disc boot |
| `TZ` | The time zone named in `$ROSLIN_HOME/Choices/Time`, when it names one |

A program started by Wimp_StartTask also receives `ROSLIN_START_TOKEN`, which it passes back to wimpd in `WD_INITIALISE` so that wimpd can answer the parent at the new task's first poll.

## The layout of a machine

| Place | What it contains | How it is mounted |
|---|---|---|
| `/roslin` | The system: `bin/` (programs and the desktop's own tasks), `Apps/` (applications), `res/` (themes, Wimp sprites, fonts, wallpapers, dictionaries, sounds), `sdk/`, `gl/` (the Mesa root) | Read-only |
| `/home` | The home, `$ROSLIN_HOME`: `Choices/`, `Printers/`, `Downloads/`, `Documents/`, `projects/`, `.roslin/` | Read-write |
| `/esp` | The EFI partition: kernel, initrd, boot loader entries, the boot logs | Read-write for roslin-init |
| `/run/roslin` | Sockets and status files of the services | tmpfs, mode 0711. The folders in it that hold the desktop's sockets have mode 0700 |
| `/tmp` | soundd's socket, scratch files | tmpfs, mode 1777 |
| `/run/roslin-shares/NAME` | An SMB share, which the filer shows as a disc | cifs |
| `/run/roslin-discs/NAME` | A removable disc, which the filer shows as a disc | FAT, exFAT or ext4 |

On a virtual-machine boot, the system and the home are one folder on a 9p share, by default `/host/RL`.

See also: Volume 2 for the Wimp protocol and the Wimp client; Volume 3, chapter *The presenter and the display*; chapter *Booting* for roslin-init.
