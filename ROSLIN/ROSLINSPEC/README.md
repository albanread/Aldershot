# ROSLINSPEC: the software design description of ROSLIN

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](../applications/README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

ROSLINSPEC is the software design description (SDD) of ROSLIN. ROSLIN is a desktop inspired by RISC OS, made of ordinary Linux programs. Each application is a Linux process. A window server, `wimpd`, plays the part of the RISC OS window manager. A library, `libriscos`, gives every program the RISC OS calls it expects.

These documents describe the system as ROSLIN rr38's code builds it. They state what each part does, what it offers to the other parts, what it uses, and the rules it keeps. They do not record how the system came to be, and they do not describe plans.

## 1. Who the documents are for

The documents are written for three kinds of reader:

- a programmer who changes ROSLIN and needs to know what a part must keep doing;
- a programmer who writes a program for ROSLIN and needs to know what the system gives it;
- a reviewer who checks that the code does what the design says.

The reader is assumed to know Linux and C well. The reader is not assumed to have used RISC OS. Every RISC OS term is explained where it first appears, or in the [glossary](glossary.md).

## 2. How to read them

Start with the [high-level design](01-high-level-design.md). It explains the purpose of ROSLIN, the principles it is held to, its layers and processes, and how the parts fit together. It ends with a table of every component and a link to its specification.

Then read the specification of the component you need. The key components are the parts that the rest of the system is built on. Read [wimpd](key/K01-wimpd.md), [the Wimp protocol](key/K02-wimp-protocol.md) and [the Wimp client library](key/K03-libriscos-wimp.md) first, because almost every other part depends on them. The minor components are applications and libraries that use the key components and that nothing else depends on.

Use the [glossary](glossary.md) whenever a term is not clear. Each entry links to the document that specifies the term.

## 3. Conventions

### 3.1 Document identifiers

Each document has an identifier:

| Identifier | Kind | Folder |
|---|---|---|
| HLD | the high-level design | this folder |
| K01 to K22 | the specification of a key component | `key/` |
| M01 to M46 | the specification of a minor component | `minor/` |

### 3.2 Requirements

A requirement is one testable sentence that uses the word "shall". Its number starts with the identifier of the document that states it, followed by `-R` and a two-digit count. For example, HLD-R05 is the fifth requirement of the high-level design, and K01-R07 is the seventh requirement of the wimpd specification. A number is never reused for a different requirement.

A component specification refers to the high-level requirements that it meets by their numbers, and links to them.

### 3.3 Links

Every reference to another document is a relative markdown link to the file, and where it helps, to a section of it. For example, a link from a key specification to the ring's layout is written as `[the event ring](../key/K02-wimp-protocol.md#7-data-structures)`. A section anchor is the heading in lower case, with spaces turned into hyphens and other punctuation removed. No document refers to another by its identifier alone.

### 3.4 Code references

- A file or folder of ROSLIN's own source is written as its path from the source's root, in backticks: `wimpd/wimpd.cpp`, `libriscos/`, `docs/OLE.md`.
- A function is written with empty brackets, in backticks: `wimp_poll()`.
- A constant, a type, a request or a variable is written in backticks as the code spells it: `WD_KICK`, `struct wd_ring`, `$ROSLIN_HOME`.
- A file outside the repository is written as an absolute path, or as a path inside a named outside tree, for example "BOX's `platform/heat_linux.c`".
- Numbers are given as the code gives them, with their units. RISC OS hexadecimal numbers are written with `&`, as RISC OS writes them (`&400C0`). Numbers taken from C source are written with `0x`.

### 3.5 Diagrams

Diagrams are drawn in Mermaid. A flowchart shows structure, a sequence diagram shows an interaction, and a state diagram shows a lifecycle.

## 4. Index

### 4.1 The top

| Document | What it describes |
|---|---|
| [High-level design](01-high-level-design.md) | The purpose, principles, architecture, shared state, boot, security, file system, build and tests of ROSLIN, and the table of components |
| [ROSLIN security](02-security.md) | The threat model, what ROSLIN does against attack from the network, hostile documents and theft, and what it leaves open |
| [Glossary](glossary.md) | Every RISC OS and ROSLIN term used in these documents, with a link to where it is specified |

### 4.2 Key components

| Id | Document | What it describes |
|---|---|---|
| K01 | [wimpd, the window server](key/K01-wimpd.md) | The process that keeps the window stack, input, menus, the icon bar, messages and the composed screen |
| K02 | [The Wimp protocol, the mirror and event rings](key/K02-wimp-protocol.md) | The packets between a task and wimpd, and the shared memory they both use |
| K03 | [libriscos: the Wimp client library](key/K03-libriscos-wimp.md) | The task side of the Wimp: connecting, polling, icons, drawing, menus and messages |
| K04 | [libriscos: the OS layer](key/K04-libriscos-os.md) | File types, RISC OS file names, running files, Obey files, the `*` command line and system variables |
| K05 | [The SWI layer and the 32-bit-clean process](key/K05-swi-layer.md) | How a program written for RISC OS calls SWIs, and the low-memory process it runs in |
| K06 | [The Wimp and VDU on RISC OS blocks](key/K06-swi-wimp-vdu.md) | The Wimp SWIs on RISC OS's own memory layouts, and the VDU drivers for a program's drawing |
| K07 | [Graphics SWIs](key/K07-swi-graphics.md) | Draw, DrawFile, sprites, ColourTrans, the Font Manager and JPEG for RISC OS's own programs |
| K08 | [System SWIs](key/K08-swi-system.md) | FileSwitch, MessageTrans, Territory, the Toolbox, sockets, TLS, URL fetching and the rest |
| K09 | [RISC_OSLib and RISC OS's own C programs](key/K09-risc-oslib.md) | How RISC OS's C library and its Edit, Draw and Paint are staged and built |
| K10 | [Graphics: the look](key/K10-gfx-look.md) | Themes, window furniture, sprites, outline fonts and vector icons, drawn with Skia |
| K11 | [The presenter and the displays](key/K11-presenter-display.md) | Composing the screen, the display back ends, input devices and the GPU presenter |
| K12 | [roslin-init and the machine](key/K12-init.md) | Process 1, the boot, the protected Home's start, the services it starts and restarts, and the tools that install a machine |
| K13 | [Declaritive: declared windows](key/K13-declaritive.md) | The widget library in which a window is described as JSON |
| K14 | [ROSAPPS: the application shell and engines](key/K14-rosapps.md) | The shared shell program and the engine processes that own documents |
| K15 | [BBC BASIC](key/K15-bbc-basic.md) | RISC OS's BBC BASIC interpreter as an engine, its SWI bridge and the BASIC compiler's support |
| K16 | [Sound](key/K16-sound.md) | soundd, the music service and the sound calls for programs |
| K17 | [netd and networking](key/K17-netd.md) | The Wi-Fi service, the network helpers, SMB shares, the mount service for removable discs and the network SWIs |
| K18 | [The Filer and Filer_Action](key/K18-filer.md) | The desktop filer and its file-operation helper |
| K19 | [Printing](key/K19-printing.md) | The printer driver, the print queue and !Printers |
| K20 | [Build, packaging and test system](key/K20-build-test.md) | The Makefile, the targets, disc images, machine updates and the test suites |
| K21 | [Services, the firewall and the BEAM runtimes](key/K21-services.md) | The service manager, service descriptions, the inbound firewall, !Services, and Erlang, Elixir and Gleam as service languages |
| K22 | [The layered build](key/K22-layered-build.md) | The whole of ROSLIN built from source in layers, the build machine, the step cache and the test box |

### 4.3 Minor components

| Id | Document | What it describes |
|---|---|---|
| M01 | [Task Manager, Free, Pinboard and the Hourglass](minor/M01-desktop-tasks.md) | The task display, the services' tree and shutdown, disc space, the backdrop and the busy pointer |
| M02 | [Appearance and Display](minor/M02-appearance-display.md) | Choosing the desktop's look and the screen mode |
| M03 | [Network settings and the Keyring](minor/M03-network-keyring.md) | The network control panel and the store of secrets |
| M04 | [Help, StrongHelp and the manuals](minor/M04-help.md) | Interactive help, the StrongHelp viewer and the manuals built with the system |
| M05 | [TaskWindow and Throwback](minor/M05-taskwindow-throwback.md) | Command lines inside the desktop, and compiler errors sent to an editor |
| M06 | [GraphTask](minor/M06-graphtask.md) | A RISC OS screen for a program that writes VDU codes |
| M07 | [The game pane](minor/M07-gamepane.md) | The fixed indexed-colour game display and its API |
| M08 | [Language runtimes](minor/M08-languages.md) | Lua, Tcl, Python 3, Forth, Lisp, Scheme, Smalltalk and the compiled languages |
| M09 | [Development tools](minor/M09-dev-tools.md) | !Code, new projects, the small IDE, make, Git and Mojo |
| M10 | [RISC OS's applications](minor/M10-riscos-apps.md) | Edit, Draw, Paint, StrongED, PipeDream and ChangeFSI |
| M11 | [Web and documents](minor/M11-web-documents.md) | NetSurf, the WebKit browser and the PDF viewer |
| M12 | [Music](minor/M12-music.md) | The music player and its engine |
| M13 | [Desktop gadgets](minor/M13-gadgets.md) | The clock, the battery and CPU monitors, and the kit they share |
| M14 | [runarm32](minor/M14-runarm32.md) | Running classic 32-bit ARM RISC OS programs, with ArtWorks and GDraw drawn natively |
| M15 | [Games and scene presenters](minor/M15-games-scenes.md) | Tidewind, the BASIC games, and the processor and GPU drawers of engine pictures |
| M16 | [Shared libraries](minor/M16-shared-libraries.md) | Cells, workers, archives, spelling, automation and fault reports |
| M17 | [The hardware key, the protected Home and the lock screen](minor/M17-hardkey.md) | A FIDO2 key that opens an encrypted Home, locks and unlocks the screen and opens the keyring, and !HardKey |
| M18 | [Tk: the toolkit and its programs](minor/M18-tk.md) | Tk on the Wimp, wish, tkinter, Tk for Lua and Mojo, and !Wish, !Weather, !IDLE and !Turtle |
| M19 | [runarm26](minor/M19-runarm26.md) | Running classic 26-bit ARM RISC OS programs |
| M20 | [Livebook and Elixir](minor/M20-livebook.md) | !Elixir, the Livebook service and !Livebook |
| M21 | [Board games](minor/M21-board-games.md) | !Chess and !Go: a window over Stockfish, and one over GNU Go |
| M22 | [Arcade games](minor/M22-arcade-games.md) | !Reefhawk, !Hivebane, !Galaxigans, !Lamplighter, !Puttlewick and !Daredown |
| M23 | [Editors as engines](minor/M23-editors.md) | !Nvim, !NZap and !Lem: a desktop window over an editor in a process of its own |
| M24 | [Office applications from RISC OS](minor/M24-office-ports.md) | Fireworkz and Maestro, and how your own copies of Ovation Pro and Impression Style run. Those two are not distributed with ROSLIN |
| M25 | [System utilities](minor/M25-system-utilities.md) | !Install, !GPU, !DiskUsage and !Ferry |
| M26 | [Chat, Maps, ViewHelp and the manuals shelf](minor/M26-chat-maps-viewhelp.md) | Three network programs, and the shelf of manuals |
| M27 | [The machine's commands](minor/M27-machine-commands.md) | The `*` commands for the network, Wi-Fi, shares, the desktop and sound |
| M28 | [Starting programs and the debug channel](minor/M28-spawn-debug.md) | How one program starts another, and how a program reports its faults |
| M29 | [ROSLIN in QEMU and on the Raspberry Pi](minor/M29-qemu-and-pi.md) | The virtual machines on a Mac, and the Raspberry Pi card |
| M30 | [!Capture](minor/M30-capture.md) | Pictures and recordings of the screen |
| M31 | [!Reel](minor/M31-reel.md) | The film player |
| M32 | [FasterBASIC](minor/M32-fasterbasic.md) | The compiler, its runtime and its workers |
| M33 | [BCPL](minor/M33-bcpl.md) | The compiler, its type inference, its classes and its memory |
| M34 | [Game controllers](minor/M34-game-controllers.md) | Controllers by USB and Bluetooth, and how programs read them |
| M35 | [An application's data](minor/M35-big-data.md) | Large data that is fetched when an application first needs it |
| M36 | [The 3D view](minor/M36-3d-view.md) | OpenGL ES and ready-made scenes in a Declaritive window |
| M37 | [!PageTurner](minor/M37-pageturner.md) | The reader of electronic books |
| M38 | [!Purlin](minor/M38-purlin.md) | Engineering calculations, with a drawing and an explanation |
| M39 | [!CloseUp](minor/M39-closeup.md) | The magnifier |
| M40 | [!Cards](minor/M40-cards.md) | Card games, and the framework that they are written with |
| M41 | [!Diorama](minor/M41-diorama.md) | The maker of 3D scenes |
| M42 | [!Snazzy](minor/M42-snazzy.md) | Textures and text effects |
| M43 | [!FlickBook](minor/M43-flickbook.md) | A pad of pages that move |
| M44 | [!Trammel](minor/M44-trammel.md) | The diagram editor |
| M44a | [!Trammel's stencils](minor/M44a-trammel-stencils.md) | The form of a stencil, and every symbol, with pictures |
| M45 | [!ModulaIDE](minor/M45-modulaide.md) | Modula-2's IDE, language server and debug information |
| M46 | [Lisp's classes for the desktop](minor/M46-lisp-classes.md) | Windows and events as objects of the Common Lisp Object System |

## Licence

MIT OR Apache-2.0 (SPDX `MIT OR Apache-2.0`).
