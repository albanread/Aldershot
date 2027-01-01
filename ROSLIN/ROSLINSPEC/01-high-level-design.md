# ROSLIN high-level design

This document is the high-level design (HLD) of ROSLIN. It describes what ROSLIN is for, the principles it is held to, its structure, and how its parts work together. Each component named here has a specification of its own, listed in [the component table](#16-the-components). The threat model and the security of the whole system are in [ROSLIN security](02-security.md). Terms are defined in the [glossary](glossary.md).

## 1. Purpose and scope

ROSLIN is a desktop inspired by RISC OS, made of ordinary Linux programs. RISC OS is the operating system that Acorn wrote for its ARM computers. Its desktop is the Wimp (the Window, Icon, Menu and Pointer system): a window manager that runs every desktop program as a co-operative task. ROSLIN is not RISC OS. It gives the user a desktop that works in the same way, with a window manager that has evolved from RISC OS 5.30's Wimp into a compositing one, and gives programs the same calls, on a Linux kernel.

Linux is the operating system. ROSLIN adds no kernel code. It has no RISC OS modules, no shared module area and no emulator for its own programs. Each application is a Linux process, scheduled pre-emptively by Linux and protected from every other process by Linux.

ROSLIN covers:

- the window server and the library through which programs use it;
- the RISC OS system calls (SWIs) that programs written for RISC OS make, answered inside each program;
- the drawing of the desktop, its themes, sprites and fonts;
- process 1 of a ROSLIN machine, and the services it starts;
- the service manager, the inbound firewall, and the hardware key that guards the user's home;
- the desktop's own applications, and the applications, languages and tools that ROSLIN carries;
- the build, packaging, installation and test of all of these.

ROSLIN runs only programs that its build makes from source. A BBC BASIC program is data to ROSLIN's BASIC interpreter, and so counts as one of its own. A classic ARM program is run by [runarm32](minor/M14-runarm32.md), or by [runarm26](minor/M19-runarm26.md) when it is 26-bit code, and both are built from source.

ROSLIN is a project beside BOX. BOX is RISC OS translated to C and run over Linux as one process. ROSLIN reads BOX's themes, sprites and fonts, and compiles some of BOX's sources unchanged. It does not depend on BOX at run time.

## 2. Principles

ROSLIN is a pre-emptive, multi-tasking, memory-protected desktop on Linux. Five principles govern every part of it.

1. **Nothing is shared by default.** A program's memory is its own. A fault in a program ends that program only.
2. **What is shared is named, small and guarded.** Every structure that two processes or two threads use is listed in [the shared state](#8-the-shared-state), with its writer, its readers and its guard.
3. **There is no global lock.** No program waits for another program's work. A program waits only for the one structure it needs.
4. **No program can hold up the desktop.** A task that computes, sleeps, stops reading or dies costs the other tasks nothing.
5. **The server does not do a program's work.** A program draws its own windows and icons in its own process.

Two further rules follow from the platform:

- A program written for RISC OS keeps its RISC OS calls and memory layouts. The system adapts to the program, not the program to the system.
- One process owns each device. soundd owns the sound output, the presenter owns the display card, and roslin-netd owns the radio.

## 3. Design requirements

The requirements below apply to the whole system. The component specifications refine them, and [the component table](#16-the-components) shows which component meets each one.

### 3.1 Processes and sharing

- **HLD-R01** Each application shall run as a separate Linux process that Linux schedules pre-emptively.
- **HLD-R02** No memory shall be writable by two processes except the structures listed in [the shared state](#8-the-shared-state).
- **HLD-R03** Each shared structure shall be guarded by its own mechanism, and no lock shall be held across more than one structure.
- **HLD-R04** A fault in one program shall end that program and no other.

### 3.2 The window server

- **HLD-R05** wimpd shall never block on a task's socket, event ring or surface.
- **HLD-R06** A task that stops reading, sleeps or dies shall not delay the events of any other task.
- **HLD-R07** A task that exceeds one of wimpd's limits shall have its connection closed, and every other task shall continue.
- **HLD-R08** A task shall draw its windows' work areas and icons in its own process.
- **HLD-R09** A task shall receive its events in the Wimp's order: queued events first, then redraws, then a null event.
- **HLD-R10** wimpd's compose thread shall draw only from a scene that does not change after it is made, and wimpd's Wimp thread shall never wait for a frame.
- **HLD-R11** wimpd shall stop waiting for a presenter that has not acknowledged a frame within 250 ms.
- **HLD-R12** wimpd shall obey control requests only when it was started with `--control`.
- **HLD-R13** System variables shall be held in wimpd and shall be the same for every task.

### 3.3 Programs

- **HLD-R14** The register layer shall translate RISC OS blocks into the typed calls and back, and shall hold no window state that changes the Wimp's behaviour.
- **HLD-R15** A program written for RISC OS shall run in a 32-bit-clean process, in which every address the program can hold lies below 2 GB.
- **HLD-R16** When wimpd ends, every task shall end with exit status 71, except a task that has asked to be told instead.
- **HLD-R17** An engine shall own its document and draw its page, and its shell shall own its windows.

### 3.4 Devices and services

- **HLD-R18** Only soundd shall open a sound output device.
- **HLD-R19** Only one process shall be DRM master of the display card: the presenter when there is one, and otherwise wimpd.
- **HLD-R20** roslin-init shall start the heat guard before it starts any other service.
- **HLD-R21** roslin-init shall restart wimpd and the session when wimpd dies, and shall stop at the fifth death in a minute.

### 3.5 Security

- **HLD-R22** The programs that read packets from the network (the DHCP client, the SNTP client and roslin-netd) shall run as users other than root, with only the capabilities they need.
- **HLD-R23** A helper that reads untrusted data shall run in a cell when its starter asks for one.
- **HLD-R24** Nothing runnable inside the user's Downloads folder shall be run or booted.
- **HLD-R25** The filer shall run an application's `!Boot` file only when the application lies under a trusted root.
- **HLD-R29** A home partition protected by a hardware key shall be opened only with an enrolled key's PIN and touch, or with its recovery code, and the desktop shall not start until it is open.
- **HLD-R30** While the screen is locked, no task's window shall be shown and no input shall reach any task, and only the hardware key's helper shall unlock it.
- **HLD-R31** An inbound connection from another machine shall be refused unless a rule of the firewall lets it in.
- **HLD-R32** A background service shall run as a user of its own in a cell, and shall see only the parts of Home its description names.
- **HLD-R33** Pixels of the screen shall be given to one program, which wimpd starts itself and the user drives, and to no program while the screen is locked or a window asks for a secret.

### 3.6 Files

- **HLD-R26** A file's RISC OS file type shall be carried in its Linux name, as a `,xxx` suffix of three hexadecimal digits, or shall be inferred from its name.

### 3.7 Build and test

- **HLD-R27** Every program shall build for `aarch64` and `x86_64` Linux as a musl program, static or on ROSLIN's own shared library, and every program that does not need memory below 2 GB shall also build for the Mac host.
- **HLD-R28** Every test suite shall be named in `tests/suites.tab`, and a suite that is not run shall be counted with the failures.

## 4. System context

ROSLIN sits between the Linux kernel and the user. It uses resources made by BOX, and it is built and tested from a Mac.

```mermaid
flowchart TD
    User["The user"]
    ROSLIN["ROSLIN: wimpd, libriscos, services, applications"]
    Kernel["Linux kernel"]
    HW["Machine: CPU, GPU, panel, keyboard, pointer, sound, radio"]
    BOX["BOX checkout: themes, sprites, fonts, sources, kernel and initramfs"]
    Mac["Mac: build host and host tests"]
    Net["The network: DHCP, time servers, web, printers, SMB shares"]
    User -- "keys, pointer, sight, sound" --> HW
    HW --> Kernel
    Kernel -- "DRM, evdev, ALSA, sockets, files" --> ROSLIN
    BOX -- "read at build time" --> ROSLIN
    Mac -- "builds images and updates" --> ROSLIN
    ROSLIN -- "through the kernel" --> Net
```

The parts of the context are:

- **The Linux kernel.** ROSLIN uses BOX's kernel and the busybox and OpenSSH programs in BOX's built-in initramfs. It uses only standard kernel interfaces: DRM for the display, evdev for input, ALSA ioctls for sound, Unix and Internet sockets, shared memory, namespaces and the ordinary file system.
- **The machines.** ROSLIN runs on its own disc on Intel Macs (the 16-inch MacBook Pro of 2019, the Mac mini of 2018 and the Mac Pro of 2013), beside macOS on an M4 MacBook Air, and in QEMU virtual machines ("boxes") on Arm and Intel Macs. It also runs in a QEMU virtual machine with a Metal window on a Mac, and from an SD card on the Raspberry Pi 4 and Pi 5 ([QEMU and the Raspberry Pi](minor/M29-qemu-and-pi.md)). The [machine specification](key/K12-init.md) describes each kind of boot.
- **The user.** RISC OS has one user and no login, and ROSLIN keeps this. The machine starts straight into the desktop. On a machine with no hardware key, the keyring's passphrase is the one question the system asks. On a machine whose Home is protected by a hardware key, the key's PIN and a touch at the start, and at the lock screen, are the questions, and they also open the keyring.
- **BOX.** BOX supplies the themes, the Wimp's sprites, the fonts and the wallpapers that `res/` links to. It also supplies sources that ROSLIN compiles unchanged: the Draw module, ColourTrans, SpriteExtend, BBC BASIC's translation, the Synth core, the game pane, Declaritive's portable part, the ARM container, and the platform files for heat, DHCP and time. ROSLIN only reads BOX's trees.
- **The Mac.** The build runs on a Mac. It makes the Linux programs with zig and the Mac programs with clang. The Mac build runs the host test suites.
- **The network.** ROSLIN reaches the network through the kernel. It uses DHCP, network time, web servers, IPP printers and SMB shares.

## 5. Architecture in layers

ROSLIN is built in layers. A layer uses only the layers below it.

```mermaid
flowchart TD
    Apps["Applications: desktop tasks, ROSAPPS shell, RISC OS programs, languages"]
    Widgets["Declaritive widgets and the ROSAPPS engine link"]
    Reg["Register layer: SWIs on RISC OS blocks, the VDU, 32-bit-clean process"]
    Typed["Typed calls: libriscos Wimp client and OS layer"]
    Look["Look library: themes, sprites, fonts, vector icons on Skia"]
    Wire["Wire: packets, event rings, mirror, surfaces"]
    Server["wimpd: window server and compose thread"]
    Display["Display back ends and the presenter"]
    Services["Services: soundd, roslin-netd, keyring keeper, print queue, service manager, mount service"]
    Init["roslin-init: process 1"]
    Kernel["Linux kernel"]
    Apps --> Widgets
    Apps --> Reg
    Widgets --> Typed
    Reg --> Typed
    Typed --> Look
    Typed --> Wire
    Wire --> Server
    Server --> Look
    Server --> Display
    Typed --> Services
    Display --> Kernel
    Services --> Kernel
    Init --> Kernel
```

The layers are these:

| Layer | What it does | Specified in |
|---|---|---|
| Applications | The programs the user runs | [the desktop tasks](minor/M01-desktop-tasks.md), [the shell](key/K14-rosapps.md), [RISC OS's applications](minor/M10-riscos-apps.md), [languages](minor/M08-languages.md) |
| Widgets | Windows declared as JSON, and the link to engine processes | [Declaritive](key/K13-declaritive.md), [ROSAPPS](key/K14-rosapps.md) |
| Register layer | RISC OS's SWIs and memory blocks, translated into typed calls | [the SWI layer](key/K05-swi-layer.md), [Wimp and VDU](key/K06-swi-wimp-vdu.md), [graphics SWIs](key/K07-swi-graphics.md), [system SWIs](key/K08-swi-system.md) |
| Typed calls | The Wimp client and the OS layer that every program links | [the Wimp client](key/K03-libriscos-wimp.md), [the OS layer](key/K04-libriscos-os.md) |
| Look | Drawing of furniture, icons, sprites and text | [the look](key/K10-gfx-look.md) |
| Wire | The protocol and the shared memory between a task and wimpd | [the Wimp protocol](key/K02-wimp-protocol.md) |
| Server | The window stack, input, menus, messages and the composed screen | [wimpd](key/K01-wimpd.md) |
| Display | Pixels to the panel, input from devices | [the presenter](key/K11-presenter-display.md) |
| Services | Sound, network, secrets, printing, background services and the firewall, the hardware key | [sound](key/K16-sound.md), [networking](key/K17-netd.md), [the keyring](minor/M03-network-keyring.md), [printing](key/K19-printing.md), [services and the firewall](key/K21-services.md), [the hardware key](minor/M17-hardkey.md) |
| Process 1 | Boot, supervision and power | [roslin-init](key/K12-init.md) |

libriscos has two surfaces into the same Wimp. The typed calls (`libriscos/riscos_wimp.h`, `libriscos/riscos_os.h`) use LP64 structures and are used by ROSLIN's own programs. The register layer (`libriscos/swix.c` and the other `swix_*` files) accepts RISC OS's SWIs, with RISC OS's 32-bit memory blocks, and is used by programs written for RISC OS. The register layer is a veneer over the typed calls (HLD-R14).

## 6. Architecture as processes

At run time ROSLIN is a set of Linux processes. They talk only through sockets, pipes and named shared memory.

```mermaid
flowchart LR
    Init["roslin-init, PID 1"]
    Wimpd["wimpd"]
    Present["roslin-present"]
    Soundd["soundd"]
    Synth["roslin-synth"]
    Netd["roslin-netd"]
    Keeper["roslin-keyring"]
    Task["A task: libriscos"]
    Shell["ROSAPPS shell"]
    Engine["Engine process"]
    Helper["Cell helper: roslin-fetch or roslin-tls"]
    Services["roslin-services"]
    Service["A service, in a cell"]
    Mount["roslin-shares serve"]
    HK["roslin-hardkey"]
    Init -- "starts, restarts, reaps" --> Wimpd
    Init --> Present
    Init --> Soundd
    Init --> Netd
    Init --> Keeper
    Task -- "socket, ring, mirror, surfaces" --> Wimpd
    Shell -- "socket, ring, mirror, surfaces" --> Wimpd
    Wimpd -- "layer list" --> Present
    Shell -- "fd 3 lines, fd 4 page" --> Engine
    Task -- "ASND ring" --> Soundd
    Synth -- "ASND ring" --> Soundd
    Task -- "netd protocol" --> Netd
    Task -- "SEQPACKET" --> Keeper
    Task -- "descriptors" --> Helper
    Init --> Services
    Init --> Mount
    Services -- "starts in a cell" --> Service
    Init -- "socket pairs" --> HK
    HK -- "lock helper" --> Wimpd
    HK -- "the link" --> Keeper
```

The processes are these:

| Process | Program | Role |
|---|---|---|
| roslin-init | `init/roslin-init.cpp`, `init/machine.c` | Process 1. It mounts, starts the services and the desktop, reaps every process and powers the machine off |
| wimpd | `wimpd/wimpd.cpp`, `wimpd/compose.cpp` | The window server. It has a Wimp thread and a compose thread |
| roslin-present | `presenter/roslin-present.c` | The GPU presenter. It shows wimpd's layer list on the panel. It runs only on a machine with a GPU presenter |
| soundd | `soundd/soundd.cpp` | The only owner of the sound output. It mixes clips and rings |
| roslin-synth | `synth/roslin-synth.c` | The music service. A program starts it on demand |
| roslin-netd | `netd/netd.cpp` | The owner of the Wi-Fi radio. It drives wpa_supplicant |
| roslin-keyring | `apps/keyring/keeper.c` | The keyring's keeper. It holds the store of secrets |
| A task | any program that links libriscos and calls `wimp_initialise()` | A Wimp task |
| A ROSAPPS shell | `apps/rosapp/rosapp.cpp` | The task that owns an application's windows |
| An engine | an application's `Engine-<cpu>` | The process that owns a document and draws its page |
| A cell helper | `netd/fetch.c`, `netd/tls.c` | A short-lived confined process that does one network job |
| roslin-services | `services/roslin-services.cpp` | The service manager. It runs each background service as a user of its own in a cell, binds its ports and opens them in the firewall |
| A service | a service directory's program | A background program, such as `!Backup` or the Livebook service |
| The mount service | `netd/shares.c` (`roslin-shares serve`) | Mounts removable discs as they are put in, and lets them go |
| roslin-btd | `btd/btd.cpp` | The owner of the Bluetooth radio and of what is paired |
| beatdropd | `init/desktop.c` starts it | The speakers' safety daemon, on an Apple silicon Mac |
| roslin-media | `roslin-media serve` | Only in our QEMU on a Mac: gives programs the Mac's video decoder and encoder |
| roslin-hardkey | `apps/hardkey/hardkey.c` | The hardware key's helper: the start-up prompt's, the lock screen's, and `!HardKey`'s and `!Keyring`'s. It is the only program that talks to the key |

## 7. How the parts work together

### 7.1 How a program becomes a task

A program becomes a Wimp task when it calls `wimp_initialise()` (or the SWI `Wimp_Initialise`). The steps are these:

1. The program connects to wimpd's Unix stream socket. The socket is `$ROSLIN_WIMPD`, or `/run/roslin/wimp/sock` on Linux when the variable is unset.
2. The program sends `WD_INITIALISE`, with the wire version `WD_VERSION` (8), its task name, and `$ROSLIN_START_TOKEN` if a parent started it with `Wimp_StartTask`.
3. wimpd gives the connection a task handle. The low 12 bits of the handle are non-zero and are unique among the live tasks.
4. wimpd replies with the handle and a descriptor for the mirror, which the task may only read.
5. libriscos asks for the task's event ring with `WD_OPEN_RING`. wimpd replies with the ring's descriptor. wimpd writes the ring and the task reads it.
6. wimpd broadcasts Message_TaskInitialise (`0x400C2`) to the other tasks.
7. libriscos maps the mirror and the ring, and loads the look (the theme, the user's overrides and the sprites) from `$ROSLIN_RES`.
8. At the task's first poll, libriscos sends `WD_POLLED`. If a parent is waiting in `Wimp_StartTask`, wimpd answers the parent then.

From then on the task polls. `wimp_poll()` reads events from the ring without a system call. When the ring is empty, the task sets the ring's `sleeping` word and waits on its socket. wimpd writes `WD_KICK` on the socket only to wake a sleeping task. Requests that need no answer are marked `WD_NOREPLY` and are sent in a batch before the task next waits. A null event is made inside the task. The [Wimp protocol](key/K02-wimp-protocol.md) specifies the packets and the shared memory, and the [Wimp client](key/K03-libriscos-wimp.md) specifies the task's side.

### 7.2 How a window reaches the screen

A window's work area is drawn by its task into the window's surface. A surface is shared memory with a 4096-byte header and two pixel buffers, each sized for the largest screen mode. One buffer is on show while the task draws the other. wimpd draws the window's furniture (title bar, scroll bars and borders) itself, with the look library, and composes the screen on its compose thread.

```mermaid
sequenceDiagram
    participant T as Task (libriscos)
    participant W as wimpd Wimp thread
    participant C as wimpd compose thread
    participant P as Presenter or display
    T->>W: WD_CREATE_WINDOW
    W-->>T: handle and surface descriptor
    T->>W: WD_OPEN_WINDOW (no reply)
    W->>W: mark the visible area invalid
    W-->>T: ring redraw_seq raised
    T->>W: WD_POLL
    W-->>T: Redraw_Window_Request with rectangles
    T->>T: draw into the back buffer
    T->>T: set WD_SURF_PENDING and the damage box
    T->>W: WD_REDRAW_DONE (no reply)
    W->>C: new scene
    C->>C: exchange buffers, compose the damaged region
    C->>P: frame or layer list
    P-->>C: acknowledgement
```

The steps are these:

1. The task creates the window. wimpd makes the window's surface and passes its descriptor to the task.
2. The task opens the window. wimpd places it in the window stack and marks its visible area as invalid.
3. wimpd raises the ring's `redraw_seq`. At its next poll, after its queued events, the task fetches the redraw with `WD_POLL`. The redraw is one event that carries all its rectangles, up to 2048.
4. libriscos copies into the back buffer any pixels it lacks from the newest frame. It then clears the work area, calls the program's painter, and draws the icons and the caret.
5. libriscos marks the buffer as pending, records the area it changed, and sends `WD_REDRAW_DONE`.
6. wimpd's Wimp thread builds a new scene: an immutable description of the layers back to front. It hands the scene to the compose thread.
7. The compose thread takes the pending buffer by exchanging the surface's state word. It draws the damaged region of the screen: the backdrop, the furniture, the work areas from the surfaces, the menus, the drags and the pointer.
8. The frame goes to the display back end. With a GPU presenter, wimpd publishes a layer list instead, and the presenter shows each window's pixels from its surface directly.

Because a surface holds the whole visible work area, moving a window or uncovering it needs no redraw from the task. Only opening, scrolling, resizing and a forced redraw do. The [wimpd specification](key/K01-wimpd.md) describes the redraw logic, and [the presenter specification](key/K11-presenter-display.md) describes the compose thread and the displays.

### 7.3 How input reaches a task

wimpd reads the keyboard and the pointer. On a real machine it reads evdev devices. With a GPU presenter it still reads them itself. It turns them into Wimp events: clicks, drags, keys, Pointer_Entering and Pointer_Leaving, and scroll requests from the wheel. It writes each event into the ring of the task that owns the window. A key goes to the task with the caret, and wimpd delivers each key only after the task that took the previous key has polled again. A key that no task uses is offered to hot-key windows and then given a default action.

### 7.4 How tasks talk to each other

Tasks exchange Wimp messages through wimpd. A message can go to one task, to a window's owner, to an icon bar icon's owner, or to every task. A recorded message that no task answers before the sender polls again comes back to the sender as an acknowledgement (reason 19). Data transfer uses the RISC OS protocols: DataSave, DataSaveAck, DataLoad and DataLoadAck through a file, and RAMFetch and RAMTransmit through memory. For a memory transfer, wimpd grants the receiver permission to write into the sender's named buffer, and copies the bytes itself.

## 8. The shared state

Every structure that more than one process or thread uses is listed here (HLD-R02, HLD-R03). wimpd's own state (the stack, the queues, the menus) is touched only by its Wimp thread and needs no lock. No other process waits on that thread, because tasks read the mirror and their rings and send requests without waiting for answers.

| Structure | Writer | Readers | Guard |
|---|---|---|---|
| The mirror: window states, stack, pointer, focus, menus, icon bar, Hourglass, theme | wimpd | every task | A sequence count (seqlock). A reader retries and never blocks wimpd. The task's descriptor is read-only |
| A task's event ring | wimpd | that task | One writer and one reader with atomic head and tail, and a `sleeping` word for the wake. wimpd keeps its own copy of the head and size |
| A window's surface | its task draws; wimpd shows | the compose thread, a presenter | An atomic state word exchanged by compare-and-swap. The task never draws the buffer on show. Inside wimpd, a lock of the surface's own round the exchange, and a count of readers |
| The scene | the Wimp thread | the compose thread | Never changed once made. It is passed as a counted pointer |
| The hand-over between wimpd's threads | both threads | both threads | One small lock held for a few assignments, a condition to wake the compose thread and a pipe to wake the Wimp thread |
| The layer list and the composed layer | the compose thread | the presenter | A sequence count, and the presenter's acknowledgement before the pixels change again |
| A GPU layer's block (`wl_gpu_block`) | the program writes `posted`; the presenter writes `shown` | the other | Atomic whole words, one writer each. The program waits on `shown` as a futex with a time limit |
| An engine's page | the engine | its shell | The ROSAPPS protocol's `damage` and `shown` lines |
| A sound ring | one program | soundd | One writer and one reader |
| The music service's tunes | the service's request thread | its ring thread | One lock inside roslin-synth |
| System variables | wimpd, on request | tasks, on request | wimpd's Wimp thread |
| Files | Linux | Linux | Linux |

```mermaid
flowchart LR
    W["wimpd"]
    M["Mirror: seqlock"]
    R["Event ring: one writer, one reader"]
    S["Surface: CAS state word"]
    T["Task"]
    L["Layer list: seqlock and ack"]
    P["Presenter"]
    W -- writes --> M
    T -- reads --> M
    W -- writes --> R
    T -- reads --> R
    T -- draws --> S
    W -- shows --> S
    W -- publishes --> L
    P -- reads --> L
    P -- reads --> S
```

## 9. The boot sequence

The Linux kernel starts `roslin-init` as process 1 from an initramfs. The same program serves a disc boot, in which ROSLIN is the machine's operating system, and a virtual-machine boot, in which its files come from a 9p share. A boot is a disc boot when the kernel command line has `roslin.sysuuid`.

```mermaid
sequenceDiagram
    participant K as Linux kernel
    participant I as roslin-init
    participant H as Heat guard
    participant S as Services
    participant W as wimpd
    participant D as Session tasks
    K->>I: start /init as PID 1
    I->>I: mount /dev, /proc, /sys, /tmp, /dev/pts
    I->>H: start the heat guard
    I->>I: disc boot: mount /roslin read-only, and a plain /home
    I->>S: firewall, control shell, DHCP, SNTP, GPU driver
    I->>I: protected Home: the prompt, then mount /home
    I->>S: roslin-netd, roslin-btd, the mount service
    I->>S: the service manager, soundd and the keyring keeper
    I->>W: start wimpd with --theme, --display, --choices
    I->>I: start the presenter, if the display uses one
    I->>D: roslin.run, the Session file, or the default tasks
    W-->>I: exit status
    I->>I: restart, show the restart box, or power off
```

The steps are these:

1. roslin-init mounts `/dev` (devtmpfs), `/proc`, `/sys`, `/tmp` (a tmpfs of mode 1777) and `/dev/pts`, and takes the console as its standard descriptors.
2. It starts the heat guard, which keeps the processor package at or below its temperature limit (HLD-R20).
3. On a disc boot it finds the partitions by their GPT identifiers, mounts the system partition read-only on `/roslin`, moves a clock that starts wrong up to the last time known right, and keeps the kernel's log on the EFI partition. It mounts a plain home on `/home` at once. A home protected by a hardware key waits for step 4. On a virtual-machine boot it mounts the host's share on `/host`.
4. On a disc boot it loads the inbound firewall, and starts the control shell (sshd on port 2222) if a key has been let in, DHCP and network time as unprivileged processes, the laptop keys and lid, and the GPU driver. With a protected home it then draws the start-up prompt, and mounts the home once the key or the recovery code has opened it (HLD-R29). A home that cannot be mounted, even after a repair, is replaced by an empty one in memory, and a box asks what to do before the desktop starts. It then starts the Wi-Fi driver and roslin-netd, Bluetooth's owner and the mount service for removable discs.
5. It sets the environment that every program inherits: `PATH`, `HOME`, `ROSLIN_HOME`, `ROSLIN_RES`, `ROSLIN_WIMPD`, `ROSLIN_SOUNDD`, `ROSLIN_SOUND` and `TZ`.
6. It gives the home to the desktop's user and starts the service manager. It then starts the speakers' safety daemon on an Apple silicon Mac, soundd and the keyring's keeper. It restarts each of these three when it ends: at once up to five times in a minute, then once a minute. When the start-up prompt opened the home with the key, it gives the keeper the key's answer, so that the keyring is open.
7. It starts wimpd with the theme, the display and the user's `Choices/Appearance` file. With a GPU presenter it also passes the panel size and the presenter's socket, and then starts `roslin-present` in the Mesa root.
8. If the user has a keyring that is still locked, it starts !Keyring to ask for the passphrase. With a protected home it gives wimpd the lock screen's helper.
9. It starts the session. The session is the command in `roslin.run`, otherwise each line of the file `Session`, otherwise the default tasks: the Pinboard, the filer, the Display Manager, the Task Manager, and then the icon bar's small tasks (!Clock, !Battery on a machine with a battery, !Lights on one with a light to set, and !CPUMon), a fifth of a second apart, and !Keyboard when more than one layout is chosen. !Clipboard starts first, in every session, unless its choices turn it off. On a disc boot !Network asks for the time zone if none has been chosen, and `homemerge` brings the release's files in the home up to date after an update.
10. It reaps every process until wimpd ends. It then acts on wimpd's exit status.

| wimpd exit status | Value | What roslin-init does |
|---|---|---|
| `WD_EXIT_QUIT` | 0 | Powers the machine off |
| `WD_EXIT_SHUTDOWN` | 10 | Starts wimpd again with only the restart box when the Task Manager is installed, and otherwise powers the machine off |
| `WD_EXIT_EXIT` | 11 | Starts the desktop and its session again |
| `WD_EXIT_RESTART` | 12 | Restarts the machine |
| `WD_EXIT_POWEROFF` | 13 | Powers the machine off |
| any other status, or a signal | - | Ends every remaining program and starts soundd, wimpd and the session again; at the fifth death in a minute it powers off, or on a disc boot keeps the machine up for the control shell |

When wimpd ends, every task finds that its socket has closed. libriscos ends the task with exit status 71, unless the task has asked to be told (HLD-R16). The [roslin-init specification](key/K12-init.md) describes the boot in full.

## 10. Security and privilege

### 10.1 The model

RISC OS has one user and no login. ROSLIN keeps this: the machine starts straight into the desktop, and the desktop's programs all run as one user with the same rights. Linux's process protection keeps programs apart. The design adds privilege separation where a program reads data from outside the machine. [ROSLIN security](02-security.md) gives the threat model this answers, the state of each mitigation, and the risks that remain.

### 10.2 Who runs as whom

| Program | Runs as | What it keeps |
|---|---|---|
| roslin-init, the heat guard, the control shell | root | everything |
| The DHCP client (`roslin-init --dhcp`) | user net, 103 | `CAP_NET_ADMIN`, `CAP_NET_RAW`, `CAP_NET_BIND_SERVICE` |
| The SNTP client (`roslin-init --sntp`) | user time, 104 | `CAP_SYS_TIME` |
| roslin-netd | user net, 103 | `CAP_NET_ADMIN`, `CAP_NET_RAW`, `CAP_SYS_CHROOT` |
| roslin-present | root, chrooted in the Mesa root `/roslin/gl` | `no_new_privs` |
| The keyring's keeper | the user roslin-init starts it as | its memory locked, and not dumpable |
| The service manager, `roslin-services` | root | an exact capability set and `no_new_privs` |
| A service | a user of its own, 20000 to 29999, in a cell | no capabilities, only the parts of Home its description names (HLD-R32) |
| The mount service, `roslin-shares serve` | root | `CAP_SYS_ADMIN` and `CAP_DAC_READ_SEARCH` alone, and `no_new_privs` |
| The hardware key's helper, `roslin-hardkey` | root, started by roslin-init on socket pairs | the only program that talks to the key |
| soundd | 102 (sound) | No capability, no other group, `no_new_privs`. roslin-init hands it its socket, its Choices file and the sound devices, open |
| beatdropd, on an Apple silicon Mac | 106 (speakers) | `CAP_SYS_RAWIO`, `CAP_SYS_NICE` and `CAP_IPC_LOCK`. It keeps the speakers within safe limits, and is given only its sound card's nodes |
| roslin-btd | 107 (bt) | `CAP_NET_ADMIN` and `CAP_NET_BIND_SERVICE`, `no_new_privs`. It owns the Bluetooth radio and the keys of what is paired ([M34](minor/M34-game-controllers.md)) |
| roslin-media, in our QEMU on a Mac | 108 (media) | No capability. roslin-init hands it its socket and QEMU's media port |
| wimpd, the session, `!Keyring`, and every task, application and engine wimpd starts | the desktop's user, 1000 on a machine (root with `roslin.priv=off`, `roslin.desktop=root`, or a system on a USB disc) | no capabilities, `no_new_privs`, groups render and desk; wimpd not dumpable, its input devices and card handed to it by roslin-init |
| A cell (roslin-fetch, roslin-tls, confined engines) | uid 200 in its own namespaces when root starts it; the desktop's user, in a user namespace mapping only that user, when a desktop program does | no capabilities, a seccomp filter, only the descriptors handed to it |

roslin-init starts each network-facing program with `roslin_spawn_as()` (`init/drop.c`), which sets the user, the group and an exact capability set (HLD-R22). roslin-init starts the desktop with `roslin_spawn_drop()` and the desktop's groups (`init/desktop.c`; `docs/ROOT-REVIEW.md`). With `roslin.priv=off` on the kernel command line, all of these run as root.

### 10.3 Cells

A cell is a sandbox made from Linux namespaces (`libriscos/cell.c`). It has a read-only root built in a tmpfs, private `/dev`, `/proc` and `/tmp`, no network unless its starter asks for one, no capabilities, `no_new_privs` and a seccomp filter. It sees only the descriptors handed to it. URL fetches and TLS sessions run in cells, and so do engines whose application asks for one in its `AppConfig` (HLD-R23). A file reaches a cell only as a descriptor that the shell opened after the user chose it. The [shared libraries specification](minor/M16-shared-libraries.md) describes cells.

### 10.4 What a program may run

- The filer runs an application's `!Boot` file only when the application lies under a trusted root: the system's `Apps`, the user's home, or the roots that `Choices/Boot` lists. Elsewhere it loads only the application's `!Sprites` (HLD-R25).
- Nothing that runs code is run or booted from inside the user's `Downloads` folder, archives included (HLD-R24).
- The keyring's keeper names each client by its executable's full path, gives a manager's rights only to connections that roslin-init hands it, and refuses interpreters.
- wimpd obeys control requests (moving the pointer, typing keys, taking pictures) only when it was started with `--control` (HLD-R12). roslin-init passes `--control` only with `roslin.control` on the command line or in developer mode.
- wimpd accepts requests on its presenter socket only from its own user, and only `WD_CTL_LAYERS`.

### 10.5 The firewall, the hardware key and the lock screen

- roslin-init loads the inbound firewall before any interface but loopback is up. It refuses every inbound connection that no rule lets in (HLD-R31). The service manager opens a service's ports while the service runs. A firewall that cannot be loaded leaves the network open and says so. [Services and the firewall](key/K21-services.md) specifies both.
- A home protected by a hardware key is a LUKS2 volume. It opens with an enrolled FIDO2 key's PIN and a touch, or with a recovery code (HLD-R29). The system partition and the EFI partition stay plain.
- With a key enrolled, the screen locks 30 s after it blanks, when the lid shuts, when `ros lock` asks and when the key is taken out. While it is locked wimpd shows only the backdrop and its own box, and gives no input to any task (HLD-R30). The keyring locks with the screen and opens with the same answer. [The hardware key](minor/M17-hardkey.md) specifies the volume, the prompt, the lock screen and `!HardKey`.

## 11. The file system and naming

### 11.1 The layout of a machine

| Place | What it holds | How it is mounted |
|---|---|---|
| `/roslin` | The system: `bin/` (programs and the desktop's own tasks), `Apps/` (applications), `res/` (themes, Wimp sprites, fonts, wallpapers, dictionaries, sounds), `sdk/`, `gl/` (the Mesa root) | read-only |
| `/home` | The user's home, `$ROSLIN_HOME`: `Choices/`, `Printers/`, `Downloads/`, `Documents/`, `projects/`, `Notebooks/`, `.roslin/` (logs, the keyring, Wi-Fi state, the services' state) | read-write; from `/dev/mapper/roslin-home` when it is protected |
| `/esp` | The EFI partition: kernel, initrd, boot loader entries, the boot logs, the last time known right and the mark that asks for Home to be encrypted | read-write for roslin-init |
| `/run/roslin` | wimpd's socket, and sockets and status files of the services | tmpfs, mode 0711 |
| `/tmp` | soundd's socket, scratch files | tmpfs, mode 1777 |
| `/run/roslin-shares/NAME` | An SMB share, shown by the filer as a disc | cifs |
| `/run/roslin-discs/NAME` | A removable disc, shown by the filer as a disc | FAT, exFAT or ext4, `nosuid,nodev` |
| `/roslin/Services`, `/home/Services` | The system's and the user's services, `System.Services` and `Home.Services` | with the system, and with the home |

On a virtual-machine boot, the system and the home are one folder on the share, by default `/host/RL`.

### 11.2 RISC OS names on Linux files

RISC OS names files differently from Linux. A RISC OS path uses `.` to separate directories, a file type instead of an extension, and names such as `Resources:` and `HostFS::Disc.$` for roots. ROSLIN keeps Linux files as they are and translates names in libriscos (`libriscos/os.cpp`), following BOX's HostFS conventions:

- A file's RISC OS type is a three-digit hexadecimal suffix on its Linux leaf name: `Notes,fff` is a Text file called `Notes`. A file without a suffix gets a type from its extension, then &FE6 if it is executable, and otherwise &FFD (data). A directory whose leaf starts with `!` is an application (HLD-R26).
- The desktop shows a Linux leaf without its suffix, and shows each `.` in it as `/`.
- A RISC OS name is turned into a Linux path by expanding path variables (`X$Path`), matching leaves without regard to case, and finding the typed suffix.
- RISC OS access attributes are kept in the Linux mode bits and in the extended attribute `user.riscos.attr`.
- A save keeps the type by naming the file with its suffix, and writes it atomically: a temporary file, `fsync()`, then a rename.

The [OS layer specification](key/K04-libriscos-os.md) describes these rules exactly.

### 11.3 Application directories

An application is a directory whose name starts with `!`. It holds `!Boot` and `!Run` Obey files (files of `*` commands), `!Sprites,ff9` for its icons, and its program, usually `!RunImage`. A ROSAPPS application also holds `AppConfig` and one `Engine-<cpu>` for each processor. The filer boots an application under the rules of [section 10.4](#104-what-a-program-may-run).

## 12. The kinds of program

ROSLIN runs five kinds of program. All of them are Linux processes, and all of them reach the Wimp through libriscos.

```mermaid
flowchart TD
    Own["ROSLIN's own C and C++ programs"]
    Decl["Declaritive programs"]
    Shell["ROSAPPS shell and engines"]
    RO["RISC OS programs built 32-bit clean"]
    Basic["BBC BASIC programs"]
    Lang["Language runtimes"]
    Arm["Classic ARM programs under runarm32 or runarm26"]
    Typed["Typed calls"]
    Reg["Register layer"]
    Own --> Typed
    Decl --> Typed
    Shell --> Decl
    RO --> Reg
    Basic -- "SYS bridge" --> Reg
    Lang --> Reg
    Arm --> Reg
    Reg --> Typed
```

| Kind | How it is built | How it reaches the Wimp | Specified in |
|---|---|---|---|
| ROSLIN's own programs | Ordinary LP64 programs, static or on `libroslin.so.0` | The typed calls, often through Declaritive | [the Wimp client](key/K03-libriscos-wimp.md), [Declaritive](key/K13-declaritive.md) |
| RISC OS programs built 32-bit clean | RISC OS's C sources, staged with asserted edits, linked static and non-PIE with `libriscos/lowmem.c` | SWIs through the register layer | [the SWI layer](key/K05-swi-layer.md), [RISC_OSLib](key/K09-risc-oslib.md) |
| BBC BASIC | RISC OS 5's BASIC, translated to C, in the engine `basengine` | `SYS` through the SWI bridge | [BBC BASIC](key/K15-bbc-basic.md) |
| ROSAPPS applications | A shared shell, `apps/rosapp`, and BOX's Rust engines, unchanged | The shell uses Declaritive; the engine draws a page in shared memory | [ROSAPPS](key/K14-rosapps.md) |
| Language runtimes | Static Linux programs in application directories | 64-bit SWIs, Declaritive, Tk, or the engine link | [language runtimes](minor/M08-languages.md), [Tk](minor/M18-tk.md) |
| Services | Programs in a service directory, run by the service manager | None: they serve the network or the machine, and `!Services` shows them | [services and the firewall](key/K21-services.md) |

A 32-bit-clean process is a 64-bit Linux process whose image, heap, stack and arguments all lie below 2 GB (HLD-R15). RISC OS's C code keeps addresses in 32-bit `int`s throughout. In such a process every address fits, so the code compiles almost unchanged. Pointer fields of RISC OS's blocks are declared `__ptr32 __uptr`, so that each block keeps RISC OS's 32-bit layout. This kind of process runs only on Linux, because macOS maps nothing below 4 GB.

A classic ARM program (an Absolute, an AIF image, a Utility or a module) is run by `runarm32`, which executes its ARM code under BOX's dynarmic container in a 32-bit-clean process. Its SWIs go to the same register layer. The [runarm32 specification](minor/M14-runarm32.md) describes it. A 26-bit program, written for the processors before RISC OS 5, is run by `runarm26`, which is runarm32's sources built over a 26-bit mode of the same engine, with the guest's code below 64 MB ([runarm26](minor/M19-runarm26.md)).

## 13. The build and the targets

One GNU Makefile at the root of `src/ROSLIN` builds every ROSLIN program. The [build specification](key/K20-build-test.md) describes it in full. Above it, the repository's layered build makes the toolchains, the libraries, the languages, the kernels and the images in seven layers, inside a builder virtual machine with no network; [the layered build](key/K22-layered-build.md) specifies it.

| Target | Compiler | Output | Used for |
|---|---|---|---|
| `host` | Apple clang | `out/host` | The Mac build of every program that does not need memory below 2 GB, and the host test suites |
| `check`, `tsan` | Apple clang with sanitizers | `out/check`, `out/tsan` | Address, undefined-behaviour and thread sanitizer builds |
| `aarch64` | zig 0.15, `aarch64-linux-musl` | `out/aarch64` | Arm boxes and Arm machines |
| `x86_64` | zig 0.15, `x86_64-linux-musl` | `out/x86_64` | Intel boxes and Intel machines |

The build has these properties:

- Every Linux program is linked against musl (HLD-R27). wimpd, soundd and the 32-bit-clean programs are static. Most of the desktop's own programs share `/roslin/lib/libroslin.so.0`, which holds libriscos, Declaritive, the look and Skia, and are started by musl's loader beside it (docs/DYNLOAD.md). The exceptions are the programs that run inside the glibc Mesa root: the presenter, the GPU helpers and the WebKit engine.
- Every Linux link goes through `tools/zigwrap/zig`, which adds a build ID. `tools/debug-split.sh` keeps each program's debugging data apart, so that `tools/symbolise.sh` can turn a fault's offsets into source lines.
- Sources from BOX and RISC OS are staged into `out/gen` by `tools/*-stage.py` scripts. Each script asserts that every edit it makes has taken place.
- Skia m157 is used on the processor only, from prebuilt static libraries.
- ROSAPPS engines are Rust programs built with cargo for the two musl targets.
- `tools/build-image.sh` makes a bootable GPT disc image with an EFI partition, a read-only ext4 system partition and an ext4 home partition. `tools/push-update.sh` and `roslin-update` update an installed machine, check the files by SHA-256, and can undo the update.

## 14. How the system is tested

The tests are programs and scripts under `tests/`. One table, `tests/suites.tab`, names every suite, the program it runs, its arguments, its tags and its time limits (HLD-R28). Three runners read the table:

| Runner | Where it runs suites |
|---|---|
| `tests/run-host.sh` | On the Mac, each suite with its own wimpd and soundd |
| `tests/run-box.sh arm` or `intel` | Inside a QEMU box, from a staged shared folder, holding one of four box slots |
| `tests/run-metal.sh` | On a real machine, through its control shell, under a machine lock and a heat check |

`tests/gate.sh quick` and `tests/gate.sh full` run the runners in turn. Each runner ends with a line of the form `GATE <target>: N passed, M failed`. A suite that could not run, because a part it needs is missing, is counted with the failures. A runner refuses to run on binaries older than their sources.

The tests drive the desktop through wimpd's control connection, so they move the pointer, press keys and take pictures as a user would. Graphics and VDU output are compared with RISC OS 5.30 running on emulated Raspberry Pi 4 machines (the farm). `tests/robusttest` stops and kills tasks in every state and kills wimpd under them, and `tests/wirefuzz` sends malformed packets to wimpd under the sanitizers.

## 15. Where each concern is specified

| Concern | Document |
|---|---|
| The window stack, input, menus, messages, limits | [wimpd](key/K01-wimpd.md) |
| Packets, the mirror, the ring, surfaces, the layer list | [the Wimp protocol](key/K02-wimp-protocol.md) |
| Polling, icons, drawing, menus and messages in a task | [the Wimp client](key/K03-libriscos-wimp.md) |
| File types, names, running files, the command line | [the OS layer](key/K04-libriscos-os.md) |
| SWI dispatch, low memory, faults | [the SWI layer](key/K05-swi-layer.md) |
| Boot, services, power | [roslin-init](key/K12-init.md) |
| Background services, the firewall, Erlang, Gleam and Elixir | [services and the firewall](key/K21-services.md) |
| The hardware key, the protected home, the lock screen | [the hardware key](minor/M17-hardkey.md) |
| Removable discs | [netd and networking](key/K17-netd.md), [the Filer](key/K18-filer.md) |
| Composing and showing the screen | [the presenter](key/K11-presenter-display.md) |
| Sandboxes | [shared libraries](minor/M16-shared-libraries.md) |
| The threat model, the mitigations and their state, the risks that remain | [ROSLIN security](02-security.md) |
| The build and the tests | [build and test](key/K20-build-test.md) |
| The layered build, the builder, the step cache and the test box | [the layered build](key/K22-layered-build.md) |
| The machine's `*` commands and the network tools | [the machine's commands](minor/M27-machine-commands.md) |
| ROSLIN in QEMU on a Mac, and on the Raspberry Pi | [QEMU and the Raspberry Pi](minor/M29-qemu-and-pi.md) |
| Pictures and recordings of the screen | [!Capture](minor/M30-capture.md) |
| Films played | [!Reel](minor/M31-reel.md) |

## 16. The components

| Id | Component | Kind | Main code | Requirements met |
|---|---|---|---|---|
| K01 | [wimpd, the window server](key/K01-wimpd.md) | key | `wimpd/` | HLD-R05, R06, R07, R09, R10, R12, R13, R29, R30, R33 |
| K02 | [The Wimp protocol, the mirror and event rings](key/K02-wimp-protocol.md) | key | `proto/` | HLD-R02, R03, R05 |
| K03 | [libriscos: the Wimp client library](key/K03-libriscos-wimp.md) | key | `libriscos/wimp.cpp`, `libriscos/ctl.cpp` | HLD-R08, R09, R16 |
| K04 | [libriscos: the OS layer](key/K04-libriscos-os.md) | key | `libriscos/os.cpp`, `libriscos/commands.cpp`, `libriscos/cliparse.cpp` | HLD-R24, R25, R26 |
| K05 | [The SWI layer and the 32-bit-clean process](key/K05-swi-layer.md) | key | `libriscos/swix.c`, `libriscos/lowmem.c` | HLD-R04, R14, R15 |
| K06 | [The Wimp and VDU on RISC OS blocks](key/K06-swi-wimp-vdu.md) | key | `libriscos/swix_wimp.c`, `libriscos/swix_vdu.cpp`, `apps/graphtask/vdu.cpp` | HLD-R14 |
| K07 | [Graphics SWIs](key/K07-swi-graphics.md) | key | `libriscos/swix_draw.c`, `libriscos/swix_fontmgr.cpp`, `rlib/drawshim` | HLD-R14, R15 |
| K08 | [System SWIs](key/K08-swi-system.md) | key | `libriscos/swix_fs.c`, `libriscos/swix_os.c`, `libriscos/swix_toolbox.c` | HLD-R14, R26 |
| K09 | [RISC_OSLib and RISC OS's own C programs](key/K09-risc-oslib.md) | key | `rlib/`, `tools/rlib-stage.py` | HLD-R15 |
| K10 | [Graphics: the look](key/K10-gfx-look.md) | key | `gfx/` | HLD-R08 |
| K11 | [The presenter and the displays](key/K11-presenter-display.md) | key | `wimpd/compose.cpp`, `wimpd/display*.cpp`, `presenter/roslin-present.c` | HLD-R10, R11, R19 |
| K12 | [roslin-init and the machine](key/K12-init.md) | key | `init/` | HLD-R20, R21, R22, R29, R30 |
| K13 | [Declaritive: declared windows](key/K13-declaritive.md) | key | `declaritive/` | HLD-R08 |
| K14 | [ROSAPPS: the application shell and engines](key/K14-rosapps.md) | key | `apps/rosapp/`, `libriscos/rosapps.cpp` | HLD-R01, R17, R23 |
| K15 | [BBC BASIC](key/K15-bbc-basic.md) | key | `apps/basic/` | HLD-R14, R17 |
| K16 | [Sound](key/K16-sound.md) | key | `soundd/`, `synth/`, `libriscos/sound.cpp` | HLD-R18 |
| K17 | [netd and networking](key/K17-netd.md) | key | `netd/`, `libriscos/swix_socket.c` | HLD-R22, R23 |
| K18 | [The Filer and Filer_Action](key/K18-filer.md) | key | `apps/filer/`, `apps/filer_action/` | HLD-R24, R25, R26 |
| K19 | [Printing](key/K19-printing.md) | key | `libriscos/pdriver.cpp`, `libriscos/printers.cpp`, `apps/printers/` | HLD-R01 |
| K20 | [Build, packaging and test system](key/K20-build-test.md) | key | `Makefile`, `tools/`, `tests/` | HLD-R27, R28 |
| K21 | [Services, the firewall and the BEAM runtimes](key/K21-services.md) | key | `services/`, `netd/fw.c`, `apps/services/`, `apps/erlang/`, `apps/gleam/` | HLD-R22, R23, R31, R32 |
| K22 | [The layered build: the tree, the layers, the builder and the test box](key/K22-layered-build.md) | key | `Makefile`, `build/`, `config/`, `import/`, `manifest.txt`, `locks/` (at the repository's root) | HLD-R27, R28 |
| M01 | [Task Manager, Free, Pinboard and the Hourglass](minor/M01-desktop-tasks.md) | minor | `apps/taskmanager/`, `apps/free/`, `apps/pinboard/` | HLD-R21 |
| M02 | [Appearance and Display](minor/M02-appearance-display.md) | minor | `apps/appearance/`, `apps/display/` | HLD-R13 |
| M03 | [Network settings and the Keyring](minor/M03-network-keyring.md) | minor | `apps/network/`, `apps/keyring/` | HLD-R22 |
| M04 | [Help, StrongHelp and the manuals](minor/M04-help.md) | minor | `apps/help/`, `apps/stronghelp/`, `tools/mkmanuals.py` | HLD-R15 |
| M05 | [TaskWindow and Throwback](minor/M05-taskwindow-throwback.md) | minor | `apps/taskwindow/`, `libriscos/throwback.c` | HLD-R01 |
| M06 | [GraphTask](minor/M06-graphtask.md) | minor | `apps/graphtask/` | HLD-R17 |
| M07 | [The game pane](minor/M07-gamepane.md) | minor | `apps/gamepane/`, `libriscos/gamepane.c` | HLD-R17, R18 |
| M08 | [Language runtimes](minor/M08-languages.md) | minor | `apps/langs/`, `apps/tcl/`, `apps/lua/`, `apps/python3/` | HLD-R01 |
| M09 | [Development tools](minor/M09-dev-tools.md) | minor | `apps/code/`, `apps/make/`, `apps/git/`, `apps/mojo/`, `apps/ide/`, `apps/project/` | HLD-R27 |
| M10 | [RISC OS's applications](minor/M10-riscos-apps.md) | minor | `apps/edit/`, `apps/draw/`, `apps/paint/`, `apps/stronged/`, `apps/pipedream/` | HLD-R15 |
| M11 | [Web and documents](minor/M11-web-documents.md) | minor | `apps/netsurf/`, `apps/browser/`, `apps/pdf/` | HLD-R17, R23 |
| M12 | [Music](minor/M12-music.md) | minor | `apps/music/` | HLD-R17, R18 |
| M13 | [Desktop gadgets](minor/M13-gadgets.md) | minor | `apps/clock/`, `apps/cpumon/`, `apps/battery/`, `apps/barkit/` | HLD-R08 |
| M14 | [runarm32](minor/M14-runarm32.md) | minor | `apps/runarm32/` | HLD-R04, R15 |
| M15 | [Games and scene presenters](minor/M15-games-scenes.md) | minor | `gfx/tower`, `gfx/tiles`, `gfx/scene`, `gfx/gpulayer` | HLD-R17, R19 |
| M16 | [Shared libraries](minor/M16-shared-libraries.md) | minor | `libriscos/cell.c`, `libriscos/workers.cpp`, `libriscos/arccell.c`, `libriscos/sparkbox.c`, `libriscos/faultid.h` | HLD-R04, R23 |
| M17 | [The hardware key, the protected Home and the lock screen](minor/M17-hardkey.md) | minor | `apps/hardkey/`, `apps/unlock/`, `wimpd/locker.h`, `init/luks_home.h` | HLD-R29, R30 |
| M18 | [Tk: the toolkit and its programs](minor/M18-tk.md) | minor | `apps/tk/`, `apps/wish/`, `apps/weather/`, `apps/pyapps/` | HLD-R01, R08 |
| M19 | [runarm26](minor/M19-runarm26.md) | minor | `apps/runarm32/arm26/`, `apps/runarm32/` with `RUNARM_ARM26` | HLD-R04, R15 |
| M20 | [Livebook and Elixir](minor/M20-livebook.md) | minor | `apps/livebook/`, `apps/elixir/` | HLD-R23, R32 |
| M21 | [Board games: !Chess and !Go](minor/M21-board-games.md) | minor | `apps/chess/`, `apps/go/`, `apps/boardgames/`, `tools/build-chess-engines.sh` | HLD-R01, R06, R08 |
| M22 | [Arcade games: Reefhawk, Hivebane, Galaxigans, Lamplighter, Puttlewick, Daredown, Puttlewick 3D, Lamplighter 3D, Reefhawk 3D, Hivebane 3D, Winter Games, Kerbtide, Surftide, Driftwing, Sandspoke, Rimemere, Combfell, Sixpaw, Drone Defender, Leewhistle, Shoalglass, Tugwhistle, Winterflight, Galaxigans 3D, Tidewind 3D, Slipwake and Volleytide](minor/M22-arcade-games.md) | minor | `apps/reefhawk/`, `apps/hivebane/`, `apps/galaxigans/`, `apps/galaxigans3d/`, `apps/tidewind3d/`, `apps/lamplighter/`, `apps/puttlewick/`, `apps/daredown/`, `apps/puttlewick3d/`, `apps/lamplighter3d/`, `apps/reefhawk3d/`, `apps/hivebane3d/`, `apps/wintergames/`, `apps/kerbtide/`, `apps/surftide/`, `apps/driftwing/`, `apps/sandspoke/`, `apps/rimemere/`, `apps/combfell/`, `apps/sixpaw/`, `apps/dronedefender/`, `apps/leewhistle/`, `apps/shoalglass/`, `apps/tugwhistle/`, `apps/slipwake/`, `apps/winterflight/`, `apps/volleytide/`, `apps/winterkit/` | HLD-R01, R08, R15, R27 |
| M23 | [Editors as engines: Nvim, NZap and Lem](minor/M23-editors.md) | minor | `apps/nvim/`, `apps/nzap/`, `apps/lem/` | HLD-R01, R04, R06, R17 |
| M24 | [Office applications from RISC OS: Fireworkz, Ovation Pro, Impression Style and Maestro](minor/M24-office-ports.md) | minor | `apps/fireworkz/`, `apps/maestro/`, `tools/fireworkz-stage.py`, `tools/hd4-stage.py` | HLD-R04, R15, R26 |
| M25 | [System utilities: Install, GPU, DiskUsage and Ferry](minor/M25-system-utilities.md) | minor | `apps/install/`, `apps/gpu/`, `init/bootnext.c`, `apps/diskusage/`, `apps/ferry/` | HLD-R01, R08, R19, R26 |
| M26 | [Chat, Maps, ViewHelp and the manuals shelf](minor/M26-chat-maps-viewhelp.md) | minor | `apps/chat/`, `apps/maps/`, `apps/viewhelp/`, `ROSLINLANG/` | HLD-R17, R31, R32 |
| M27 | [The machine's commands: network tools, Wi-Fi, shares, desktop and sound](minor/M27-machine-commands.md) | minor | `libriscos/netcmds.cpp`, `libriscos/syscmds.cpp`, `libriscos/deskcmds.cpp`, `libriscos/inetres/` | HLD-R13, R18, R22 |
| M28 | [Starting programs and the debug channel](minor/M28-spawn-debug.md) | minor | `libriscos/spawn.cpp`, `libriscos/rosdebug.cpp` | HLD-R01, R04 |
| M29 | [ROSLIN in QEMU and on the Raspberry Pi](minor/M29-qemu-and-pi.md) | minor | `wimpd/hostchan.cpp`, `tools/run-qemu-arm.sh`, `tools/run-qemu-x86.sh`, `tools/rpi-disc.sh` | HLD-R05, R19, R27 |
| M30 | [!Capture: pictures and recordings of the screen](minor/M30-capture.md) | minor | `apps/capture/`, `wimpd/capture.h` | HLD-R30, R33 |
| M31 | [!Reel: films played](minor/M31-reel.md) | minor | `apps/reel/`, `rosapps/reel-engine/` | HLD-R17 |
| M32 | [FasterBASIC: the compiler, its runtime and workers](minor/M32-fasterbasic.md) | minor | `apps/langs/fasterbasic.c`, `src/zfb2026/lib/compiler/basic/`, `src/zfb2026/box/` | HLD-R01, R04, R14, R27 |
| M33 | [BCPL: the compiler, its type inference and memory](minor/M33-bcpl.md) | minor | `apps/langs/bcpl.c`, `apps/langs/lib/bcpl/`, `src/MacBCPL/src/`, `src/MacBCPL/box/` | HLD-R01, R04, R14, R26, R27 |
| M33a | BCPL: list cells collected by MMTk (a design for rr22, not yet built) | minor | `src/MacBCPL/src/newbcpl-runtime/`, `src/roslin-gc/` | HLD-R04, R27 |
| M34 | [Game controllers](minor/M34-game-controllers.md) | minor | `wimpd/pads.cpp`, `libriscos/gamepad.c`, `btd/`, `apps/controllers/` | HLD-R04, R22, R33 |
| M35 | [An application's data, fetched when it is first wanted](minor/M35-big-data.md) | minor | `apps/getdata/`, `src/Antiquity/crates/antiq-engine/src/broker/data.rs`, `src/Antiquity/crates/antiq-engine/src/broker/frontend/data_window.rs` | HLD-R23 |
| M36 | [The 3D view](minor/M36-3d-view.md) | minor | `gfx/gl3d/`, `declaritive/decl_3d*`, `apps/python3/scene3d.py` | HLD-R04, R06, R08, R10, R23, R27 |
| M37 | [!PageTurner, a reader of electronic books](minor/M37-pageturner.md) | minor | `apps/pageturner/`, `src/pageturner/`, `src/roslin-html/src/strip.rs` | HLD-R23 |
| M38 | [!Purlin, engineering calculations](minor/M38-purlin.md) | minor | `apps/purlin/` | |
| M39 | [!CloseUp, the magnifier](minor/M39-closeup.md) | minor | `apps/closeup/`, `proto/wimpd_lens.h` | HLD-R33 |
| M40 | [!Cards, card games](minor/M40-cards.md) | minor | `apps/cards/` | HLD-R23 |
| M41 | [!Diorama, the maker of 3D scenes](minor/M41-diorama.md) | minor | `apps/diorama/` | HLD-R23 |
| M42 | [!Snazzy, textures and text effects](minor/M42-snazzy.md) | minor | `apps/snazzy/` | HLD-R22, R23 |
| M43 | [!FlickBook, a pad of pages that move](minor/M43-flickbook.md) | minor | `apps/flickbook/` | HLD-R23 |
| M44 | [!Trammel, the diagram editor](minor/M44-trammel.md) | minor | `apps/trammel/`, `src/trammel-pdf/` | HLD-R04, R23, R27 |
| M44a | [!Trammel's stencils](minor/M44a-trammel-stencils.md) | minor | `apps/trammel/Stencils/` | HLD-R23 |
| M45 | [!ModulaIDE, Modula-2's IDE](minor/M45-modulaide.md) | minor | `apps/modulaide/`, `src/MacModula2/box/src/lsp.rs`, `src/MacModula2/src/newm2-llvm/src/debug.rs`, `samples/modula2/` | HLD-R04 |
| M46 | [Lisp's classes for the desktop](minor/M46-lisp-classes.md) | minor | `apps/lisp/lisp/desktop.lisp` | |

In the last column, "R07" stands for HLD-R07, and so on.

Ovation Pro, Impression Style and Maestro (M24) are other people's programs, and are not distributed with ROSLIN. M24 describes how a copy that the user has is run.

Security is not a component of its own. [ROSLIN security](02-security.md) draws together the parts of the components above that answer HLD-R22 to HLD-R25 and HLD-R29 to HLD-R32.
