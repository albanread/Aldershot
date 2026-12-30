# Glossary

This glossary defines the terms used in the ROSLINSPEC documents. Each entry links to the document that specifies the term. The entries are in alphabetical order, ignoring a leading `!`, `*` or `&`. A term that starts with a number is filed under the spelling of the number.

## A

**Absolute.** A RISC OS program of file type &FF8: raw ARM code that is loaded and entered at &8000. ROSLIN runs one with [runarm32](minor/M14-runarm32.md).

**Accent ramp.** A theme's seven colours, from light to dark, used for highlights and controls. See [the look](key/K10-gfx-look.md).

**Access attributes.** RISC OS's permissions on a file: owner read, owner write, locked, public read and public write. ROSLIN keeps them in the Linux mode bits and the extended attribute `user.riscos.attr`. See [the OS layer](key/K04-libriscos-os.md).

**AemuExecute.** A `*` command that the `!Run` files of 26-bit programs use on RISC OS 5, where Aemulor provides it. On ROSLIN it hands the command, and the rest of the open Obey files, to runarm26. See [runarm26](minor/M19-runarm26.md#31-how-a-26-bit-program-is-recognised).

**AIF.** ARM Image Format: a RISC OS executable with a header, also of file type &FF8. See [runarm32](minor/M14-runarm32.md).

**Alias.** A `*` command defined as text in the system variable `Alias$Name`. `Alias$@RunType_XXX` names the command that runs a file of type XXX. See [the OS layer](key/K04-libriscos-os.md).

**AppConfig.** The text file beside a ROSAPPS application's `!RunImage` that selects the shell's features for that application. It is generated from BOX's Mojo source. See [ROSAPPS](key/K14-rosapps.md).

**Application directory.** A directory whose name starts with `!`. It holds a program, its `!Boot` and `!Run` files and its `!Sprites`. The desktop shows it as one object. See [the high-level design](01-high-level-design.md#113-application-directories).

**Archive.** A Zip, Tar or other packed file that the filer and FileSwitch show as a directory, through SparkFS, which runs in a cell of its own, `roslin-archive`. See [shared libraries](minor/M16-shared-libraries.md).

**ArtworksRenderer.** The module that draws ArtWorks pictures for other programs. runarm32 and runarm26 answer its SWIs natively and never load its ARM code. See [runarm32](minor/M14-runarm32.md#312-native-artworksrenderer-and-gdraw).

**ASND ring.** A shared-memory audio ring: a 64-byte header of sixteen 32-bit words, whose magic is `0x444E5341`, followed by 16-bit stereo frames. One program writes it and soundd reads it. See [sound](key/K16-sound.md).

## B

**Backdrop window.** A window with flag bit 11 (`WF_BACK`) set. wimpd keeps it behind every other window. The Pinboard owns one. See [wimpd](key/K01-wimpd.md).

**Bank.** One of !Ferry's two directory panes. The active bank takes the keys, and the far bank is where Copy and Move send things. See [system utilities](minor/M25-system-utilities.md#37-ferry).

**BBC BASIC.** RISC OS's built-in BASIC language. ROSLIN runs RISC OS 5's own interpreter, translated to C. See [BBC BASIC](key/K15-bbc-basic.md).

**BEAM.** Erlang's virtual machine, which runs Erlang, Elixir and Gleam programs. ROSLIN's own services run on it. See [services and the firewall](key/K21-services.md).

**Block.** A RISC OS memory structure passed by its address in a register, with fields at fixed byte offsets, such as a window block or a poll block. See [the Wimp and VDU on RISC OS blocks](key/K06-swi-wimp-vdu.md).

**!Boot.** An Obey file inside an application directory that the filer runs when it first shows the application. It sets the application's variables and file types. See [the Filer](key/K18-filer.md).

**Boot entry.** A boot loader entry file on the EFI partition that starts ROSLIN with its own kernel command line. !GPU chooses which one the next start uses. See [system utilities](minor/M25-system-utilities.md).

**BOX.** A sister project that runs RISC OS, translated to C, as one Linux process. ROSLIN reads BOX's themes, sprites and fonts and compiles some of its sources unchanged. See [the high-level design](01-high-level-design.md#4-system-context).

**Box.** A QEMU virtual machine in which ROSLIN's Linux programs are tested, on Arm or Intel. See [build and test](key/K20-build-test.md).

**Build ID.** The GNU ELF note added to every Linux program at link time. It names the build whose debugging data can explain a fault. See [shared libraries](minor/M16-shared-libraries.md).

**Build layer.** One of the seven stages of the repository's layered build, `build/layer0.sh` to `build/layer6.sh`, each made from the tree and the layers below it. See [the layered build](key/K22-layered-build.md).

**Builder.** The Linux virtual machine, with no network, in which the layered build runs. See [the layered build](key/K22-layered-build.md#85-the-builder).

**BXVI.** BOX's vector icon file, of type &A6F, holding named HVIF icons. See [the look](key/K10-gfx-look.md).

## C

**Capability.** One of the pieces into which Linux divides root's power, such as `CAP_NET_ADMIN` or `CAP_SYS_TIME`. roslin-init starts each network-facing program as a user other than root with only the capabilities it needs. See [who runs as whom](01-high-level-design.md#102-who-runs-as-whom).

**Caret.** The text cursor of the Wimp. The window that holds it has the input focus. See [wimpd](key/K01-wimpd.md).

**Catalogue.** The file `install/catalogue` on an installer disc, which lists every item !Install offers, with its group, default, needs, size and paths. See [system utilities](minor/M25-system-utilities.md#33-the-catalogue).

**Cell.** A sandboxed process with its own Linux namespaces, a read-only root of its own, no capabilities, a seccomp filter and only the descriptors its starter hands it. Programs that read untrusted data run in cells. See [shared libraries](minor/M16-shared-libraries.md).

**Cell user.** User 200, as which a cell made by root runs its program, with no capabilities. See [shared libraries](minor/M16-shared-libraries.md#31-cells).

**ChangeFSI.** RISC OS's image converter, which turns pictures of other formats into sprites. ROSLIN carries it as one of [RISC OS's applications](minor/M10-riscos-apps.md).

**ColourTrans.** The RISC OS module that maps 24-bit colours to the nearest colour of the current palette and builds colour translation tables. Its 36 SWIs are &40740 to &40763. See [graphics SWIs](key/K07-swi-graphics.md#55-colourtrans-and-the-colour-swis).

**Compose thread.** The second thread of wimpd. It draws each frame of the screen from a scene, and never blocks the Wimp thread. See [the presenter and the displays](key/K11-presenter-display.md).

**Composed layer.** Layer 0 of the layer list: everything wimpd draws itself, such as the backdrop, the icon bar, the furniture and menus. See [the presenter and the displays](key/K11-presenter-display.md).

**Control connection.** A connection to wimpd that sends control requests (`WD_CTL_*`) to move the pointer, press keys or take a picture, without being a task. wimpd obeys it only when started with `--control`. See [the Wimp client](key/K03-libriscos-wimp.md).

**Control shell.** sshd on port 2222 of a ROSLIN machine, which gives a root shell for managing the machine. See [roslin-init](key/K12-init.md).

**Cookie.** The shared secret that lets one Erlang node connect to another. ROSLIN keeps each cookie in a file of mode 0400, never on a command line. See [services and the firewall](key/K21-services.md).

## D

**Damage.** The area of a surface buffer or an engine's page that changed since a given frame. See [the Wimp protocol](key/K02-wimp-protocol.md).

**Data transfer.** The Wimp messages by which one task saves data into another: DataSave (1), DataSaveAck (2), DataLoad (3) and DataLoadAck (4), with RAMFetch (6) and RAMTransmit (7) when the data passes through memory instead of a file. See [the Wimp client](key/K03-libriscos-wimp.md#810-memory-data-transfer).

**Debug channel.** A Unix socket on which every ROSLIN program that a starter launches reports its start, its Wimp task, its errors, its faults and its end. See [starting programs and the debug channel](minor/M28-spawn-debug.md).

**Declaritive.** ROSLIN's widget library. A program describes a window as JSON, and Declaritive lays it out, makes its icons and turns Wimp events into named events. See [Declaritive](key/K13-declaritive.md).

**Desk group.** Group 113, which the desktop's user holds. It is given the unprivileged echo socket that `*Ping` uses, and the files that roslin-init shares with the desktop. See [the machine's commands](minor/M27-machine-commands.md).

**Developer mode.** A state of a machine in which wimpd obeys control requests: moving the pointer, typing keys and taking pictures of the screen. `ros developer on` in the control shell turns it on, with a root-owned file on the system partition. See [ROSLIN security](02-security.md#53-the-control-shell-and-developer-mode).

**Direct display.** A display back end that shows the windows' own pixels itself, so wimpd composes only the rest. The `layers` back end is one. See [the presenter and the displays](key/K11-presenter-display.md).

**Disc boot.** A boot in which ROSLIN is the machine's operating system on its own disc, marked by `roslin.sysuuid` on the kernel command line. See [roslin-init](key/K12-init.md).

**Display Manager.** The task name of `!Display`. wimpd lets only this task change the screen mode, and keeps its icon next to the Task Manager's. See [Appearance and Display](minor/M02-appearance-display.md).

**Downloads rule.** The rule that nothing that runs code is run or booted from inside the user's Downloads folder. See [the OS layer](key/K04-libriscos-os.md).

**Drag.** A pointer movement with a button held that wimpd tracks for a task: a box, a sprite or a window part. See [wimpd](key/K01-wimpd.md).

**DrawFile.** RISC OS's file format for vector drawings, file type &AFF, and the module that renders such a file. Its SWIs start at &45540. See [graphics SWIs](key/K07-swi-graphics.md#52-drawfile).

## E

**Elixir.** A language that runs on the BEAM. `!Elixir` carries it, and its files have the type &A68. See [Livebook and Elixir](minor/M20-livebook.md).

**Engine.** A separate process that owns an application's document and draws its page into shared memory. It talks to its shell in text lines on descriptor 3 and draws into a buffer on descriptor 4. See [ROSAPPS](key/K14-rosapps.md).

**Erlang.** A language and its runtime, OTP, carried as `!Erlang`. See [services and the firewall](key/K21-services.md).

**Erlang-shipment.** The folder that `gleam export erlang-shipment` makes. It is the form of a Gleam service, and `erl-shipment` runs it. See [services and the firewall](key/K21-services.md).

**Error block.** RISC OS's form of an error: a 32-bit error number followed by a zero-terminated message. A SWI that fails returns the address of one. See [the SWI layer](key/K05-swi-layer.md).

**Event ring.** A task's 256 KiB ring of event records in shared memory. wimpd writes it and the task reads it without a system call. See [the Wimp protocol](key/K02-wimp-protocol.md).

**Evil maid.** An attack by someone who has the machine for a while, changes its boot files so that they keep the PIN or the key's answer, and gives it back. ROSLIN does not answer it. See [ROSLIN security](02-security.md#73-what-stays-plain-and-the-boot-chain).

**Extent.** The size of a window's whole work area, in OS units. The visible area is the part of the extent that the window shows. See [wimpd](key/K01-wimpd.md).

## F

**Fail open.** What the firewall does when it cannot be loaded: the network comes up without it, and the console, `ros firewall`, `*Firewall` and `!Services` say so. See [ROSLIN security](02-security.md#52-the-inbound-firewall).

**Farm.** RISC OS 5.30 running on emulated Raspberry Pi 4 machines. Its output is the reference that VDU, graphics and BASIC tests are compared against. See [build and test](key/K20-build-test.md).

**File type.** RISC OS's 12-bit number for the kind of a file, written in hexadecimal, such as &FFF for text. ROSLIN carries it in a `,xxx` suffix on the Linux name. See [the OS layer](key/K04-libriscos-os.md).

**Filer.** The RISC OS desktop program that shows discs on the icon bar and directories in windows. ROSLIN's is `apps/filer`. See [the Filer](key/K18-filer.md).

**Filer_Action.** The helper task that the filer starts for each copy, move, delete or other long file operation. See [the Filer](key/K18-filer.md).

**Firewall.** `roslin-fw`, the inbound filter that refuses every connection from another machine that no rule lets in. roslin-init loads it before the network comes up. See [services and the firewall](key/K21-services.md).

**Fireworkz.** An integrated spreadsheet and word processor for RISC OS, built from its C source as a 32-bit-clean program. See [office applications](minor/M24-office-ports.md).

**Font Manager.** The RISC OS module that draws outline fonts. A RISC OS outline font is a pair of files: `Outlines`, which holds the glyph shapes, and `IntMetrics`, which holds the advances and kerns. See [graphics SWIs](key/K07-swi-graphics.md#56-the-font-manager).

**Front end.** The Wimp task of an application built in two processes, such as !Nvim, !NZap or !Lem. It owns the windows, menus and dialogues, while its engine owns the text. See [editors](minor/M23-editors.md).

**Furniture.** The parts of a window's frame: the title bar, scroll bars, back, close, toggle-size and adjust-size icons. wimpd draws them. See [the look](key/K10-gfx-look.md).

## G

**Game pane.** A fixed 640 x 360 indexed-colour display with tile layers, sprites and two sound chips, for games. See [the game pane](minor/M07-gamepane.md).

**Gate.** A run of the test suites on one or more targets that ends in a line `GATE <target>: N passed, M failed`. See [build and test](key/K20-build-test.md).

**GCOL.** A graphics colour number of RISC OS's 256-colour palette, as BBC BASIC's `GCOL` statement and the VDU drivers use it. See [graphics SWIs](key/K07-swi-graphics.md).

**GDraw.** Computer Concepts' anti-aliased drawing module. runarm32 and runarm26 answer its SWIs natively. See [runarm32](minor/M14-runarm32.md#312-native-artworksrenderer-and-gdraw).

**Gleam.** A typed language that compiles to Erlang, carried as `!Gleam`. ROSLIN's own services are written in it, and its files have the type &A69. See [services and the firewall](key/K21-services.md).

**Glibc root.** Another name for the Mesa root. See [the presenter and the displays](key/K11-presenter-display.md).

**GPU layer.** A program's own DMA-BUF buffers that the presenter shows over part of its window, with no copy. See [the presenter and the displays](key/K11-presenter-display.md).

**Grant.** Permission, made when a RAMFetch message is sent, for one task to write into another task's buffer through wimpd. See [the Wimp protocol](key/K02-wimp-protocol.md). A cell grant is different: a folder attached read-only to a running cell. See [shared libraries](minor/M16-shared-libraries.md).

**GraphTask.** The application that runs a program and draws its VDU output in a window. See [GraphTask](minor/M06-graphtask.md).

**GSTrans.** RISC OS's string translation, which expands `<Var>`, `|M` control characters and other escapes. See [the OS layer](key/K04-libriscos-os.md).

**GTP.** The Go Text Protocol, version 2: the line protocol on a pipe that !Go uses to speak to GNU Go. See [board games](minor/M21-board-games.md).

## H

**!HardKey.** The desktop application that enrols a hardware key, changes its PIN, makes a new recovery code and removes a key. See [the hardware key](minor/M17-hardkey.md#36-hardkey).

**Hardware key.** A FIDO2 security key with a PIN and a touch, which opens a protected Home, unlocks the screen and opens the keyring. See [the hardware key](minor/M17-hardkey.md).

**Heat guard.** BOX's thread that keeps the processor package at or below its temperature limit and runs the fans. roslin-init starts it first. See [roslin-init](key/K12-init.md).

**Hole.** A part of the screen that shows only one window's own pixels and that wimpd does not compose. See [the presenter and the displays](key/K11-presenter-display.md).

**Host channel.** Two rings of text lines in a region of guest memory, by which ROSLIN in our QEMU on a Mac asks the Mac's WebKit to show web pages over its window. See [QEMU and the Raspberry Pi](minor/M29-qemu-and-pi.md#32-the-host-channel).

**HostFS.** BOX's filing system for host files. ROSLIN follows its conventions for file types and names. See [the OS layer](key/K04-libriscos-os.md).

**Hot key.** A key that no task with the caret used, offered to windows with flag bit 12 set. See [wimpd](key/K01-wimpd.md).

**Hourglass.** The busy pointer. wimpd keeps each task's Hourglass state and draws it in place of the pointer. See [Task Manager, Free, Pinboard and the Hourglass](minor/M01-desktop-tasks.md).

**HVIF.** Haiku Vector Icon Format, the format of ROSLIN's vector icons. See [the look](key/K10-gfx-look.md).

## I

**Icon.** In the Wimp, a rectangle in a window that shows text or a sprite and may respond to clicks. Icons live in the task that owns the window. See [the Wimp client](key/K03-libriscos-wimp.md).

**Icon bar.** The strip along the bottom of the screen that holds the discs on the left and the running applications on the right. wimpd keeps it. See [wimpd](key/K01-wimpd.md).

**Indirected.** An icon or title whose text or validation string is held in the program's memory, named by an address in the icon's data words. See [the Wimp and VDU on RISC OS blocks](key/K06-swi-wimp-vdu.md).

**InetRes.** RISC OS's Internet tools, such as `*Ping`, `*IfConfig`, `*Route` and `*InetStat`, which ROSLIN answers from Linux and never lets change the network. See [the machine's commands](minor/M27-machine-commands.md).

**Installer disc.** A ROSLIN disc on an external drive, from which a Mac is started to install ROSLIN on its internal disc with !Install. See [system utilities](minor/M25-system-utilities.md).

**Interactive help.** RISC OS's protocol by which `!Help` sends Message_HelpRequest (&502) to the owner of what is under the pointer, and the owner answers with Message_HelpReply (&503), which carries a text. See [help](minor/M04-help.md).

## K

**Keeper.** `roslin-keyring serve`, the process that holds the unlocked store of secrets and answers requests for them. See [Network settings and the Keyring](minor/M03-network-keyring.md).

**Key machine.** A machine whose Home is protected by a hardware key. Its keyring has no passphrase and opens with the key. See [network settings and the Keyring](minor/M03-network-keyring.md#314-the-keyring-on-a-machine-with-a-hardware-key).

**Kick.** `WD_KICK`, the only packet wimpd sends without a request. It wakes a task that is asleep waiting for events. See [the Wimp protocol](key/K02-wimp-protocol.md).

## L

**Late error.** An error in a request sent without waiting for a reply. wimpd writes it in the ring, and libriscos reports it at the next poll. See [the Wimp protocol](key/K02-wimp-protocol.md).

**Layer list.** The shared-memory list of layers that wimpd publishes for a GPU presenter: the composed layer, window layers, GPU layers and the pointer. See [the presenter and the displays](key/K11-presenter-display.md).

**libriscos.** The library every ROSLIN program links: the Wimp client, the OS layer, the register layer and the service clients. See [the Wimp client](key/K03-libriscos-wimp.md).

**Livebook.** A notebook of Elixir code shown in a web browser, run as a service and opened by `!Livebook`. See [Livebook and Elixir](minor/M20-livebook.md).

**LiveMD.** ROSLIN's file type &A6A for a Livebook notebook, `.livemd`. See [Livebook and Elixir](minor/M20-livebook.md).

**Local network.** The firewall's sets `local4` and `local6`: the subnets of the machine's interfaces, which roslin-netd keeps current. A port with the scope `network` is open to them. See [services and the firewall](key/K21-services.md).

**Lock screen.** wimpd's own state in which only the backdrop and the lock box are shown and no input reaches a task. Only the hardware key's helper unlocks it. See [the hardware key](minor/M17-hardkey.md#35-the-lock-screen).

**Look.** One loaded theme with its sprite pool and fonts, able to measure and draw windows. See [the look](key/K10-gfx-look.md).

**LP64 program.** An ordinary 64-bit program in which a pointer is 64 bits wide. All of ROSLIN's own programs are LP64. See [the SWI layer](key/K05-swi-layer.md).

**LUKS2.** Linux's format for an encrypted volume, with keyslots that each unlock the volume key. A protected Home is one. See [the hardware key](minor/M17-hardkey.md).

## M

**Maestro.** RISC OS's music editor, a BBC BASIC program that !BASIC's engine runs. It is taken from a private input. See [office applications](minor/M24-office-ports.md).

**Manifest.** The file `manifest.txt` at the repository's root, which names every entry of the tree, its kind and where it came from. See [the layered build](key/K22-layered-build.md#71-the-manifest-and-its-kinds).

**Map tile.** A 256 by 256 pixel square of a map at one zoom, named `z/x/y` in the Web Mercator scheme, which !Maps fetches, caches and draws. See [Chat, Maps, ViewHelp](minor/M26-chat-maps-viewhelp.md).

**Menu.** A Wimp pop-up list opened by the middle mouse button (MENU). wimpd keeps the open menu tree, up to 8 levels. See [wimpd](key/K01-wimpd.md).

**Mesa root.** `/roslin/gl`, a Debian root with glibc, Mesa and WebKit, in which the presenter and the GPU programs run under chroot. See [the presenter and the displays](key/K11-presenter-display.md).

**Message.** A Wimp event that one task sends to another through wimpd, identified by a message number. See [the Wimp protocol](key/K02-wimp-protocol.md).

**Message_PreQuit and Message_Quit.** The messages of the desktop's shutdown. Message_PreQuit (8) asks each task whether it may stop, and a task with unsaved work objects by acknowledging it. Message_Quit (0) tells each task to stop. See [the Task Manager](minor/M01-desktop-tasks.md).

**MessageTrans.** RISC OS's message translator. It looks up text by token in a messages file, so that a program can be translated without changing its code. See [system SWIs](key/K08-swi-system.md#53-messagetrans).

**Mirror.** Shared memory that wimpd writes and every task maps read-only. It holds the window states, the stack, the pointer, the focus, the menus, the icon bar and the theme, guarded by a sequence count. See [the Wimp protocol](key/K02-wimp-protocol.md).

**Mode.** A screen resolution at a whole-number scale. The desktop is the resolution divided by the scale. See [the presenter and the displays](key/K11-presenter-display.md).

**Module.** On RISC OS, a piece of the operating system loaded into a shared memory area. ROSLIN has no shared modules. Their work is done inside each program, by libriscos or by a service process. See [the SWI layer](key/K05-swi-layer.md).

**Mojo.** A compiled language with a Python-like syntax, in which BOX's ROSAPPS applications are written. ROSLIN generates each application's `AppConfig` from its Mojo source. See [ROSAPPS](key/K14-rosapps.md) and [development tools](minor/M09-dev-tools.md).

**Mount service.** `roslin-shares serve`, the root service that mounts removable discs under `/run/roslin-discs` and lets them go. See [netd and networking](key/K17-netd.md#816-removable-discs).

**Music service.** `roslin-synth`, the process that holds ABC and MIDI tunes and plays them into its own sound ring. See [sound](key/K16-sound.md).

**musl.** A small C library for Linux that allows fully static programs. Every ROSLIN program is linked with it: many statically, and most of the desktop's own programs through the shared library `/roslin/lib/libroslin.so.0`, which holds libriscos, Declaritive, the look and Skia. See [build and test](key/K20-build-test.md).

**my_ref and your_ref.** The two reference words of a Wimp message. `my_ref` is the sender's number for this message, and libriscos puts the sending task's handle in its top 12 bits. `your_ref` is the `my_ref` of the message being answered, or 0. See [the Wimp protocol](key/K02-wimp-protocol.md#73-messages).

## N

**netd.** `roslin-netd`, the single process that owns the Wi-Fi radio and the known networks. See [netd and networking](key/K17-netd.md).

**NetSurf.** A small web browser written for RISC OS and other systems. ROSLIN runs it as a ROSAPPS engine. See [web and documents](minor/M11-web-documents.md).

**NIF.** A native implemented function: C code linked into the BEAM, such as `crypto` or `riscos_file`. See [services and the firewall](key/K21-services.md).

**Null event.** The Wimp_Poll event that says nothing has happened. libriscos makes it inside the task. See [the Wimp client](key/K03-libriscos-wimp.md).

## O

**Obey file.** A file of `*` commands, of type &FEB, obeyed line by line. See [the OS layer](key/K04-libriscos-os.md).

**OS unit.** RISC OS's screen coordinate unit, with y counting upwards. On ROSLIN a desktop pixel is 2 OS units. See [wimpd](key/K01-wimpd.md).

**Outbox.** libriscos's buffer of requests that need no reply, sent together before the task next waits. See [the Wimp client](key/K03-libriscos-wimp.md).

**Overflow.** The events that wimpd holds for a task whose ring is full, up to 4096. Past that the task is closed. See [wimpd](key/K01-wimpd.md).

## P

**Page.** The picture an engine draws: a 32 bpp sprite in the shared buffer that its shell shows in a window. See [ROSAPPS](key/K14-rosapps.md).

**Page buffer.** The shared memory, on descriptor 4, into which an engine draws its page. It is laid out as a RISC OS sprite area, and it is the only memory that a shell and its engine share. See [ROSAPPS](key/K14-rosapps.md#71-the-page-buffer).

**Path variable.** A system variable `X$Path` holding a comma-separated list of prefixes, used by names of the form `X:rest`. See [the OS layer](key/K04-libriscos-os.md).

**PDriver.** RISC OS's printer driver interface. A program prints a page by drawing each rectangle that PDriver asks for. See [printing](key/K19-printing.md).

**PGN.** Portable Game Notation: the text format in which !Chess saves and loads a game. See [board games](minor/M21-board-games.md).

**Pinboard.** The task that owns the backdrop window and holds files pinned to it. See [Task Manager, Free, Pinboard and the Hourglass](minor/M01-desktop-tasks.md).

**PipeDream.** A RISC OS spreadsheet and word processor. ROSLIN carries it as one of [RISC OS's applications](minor/M10-riscos-apps.md).

**PMTiles.** A single-file archive of map tiles that !Maps reads as an offline map. See [Chat, Maps, ViewHelp](minor/M26-chat-maps-viewhelp.md).

**Poll word.** A word in a task's memory that makes Wimp_Poll return as soon as it is non-zero. libriscos can also watch a descriptor with it. See [the Wimp client](key/K03-libriscos-wimp.md).

**Pool.** The Wimp's sprite namespace: theme sprites, `*IconSprites` files and tasks' own sprite areas. See [the look](key/K10-gfx-look.md).

**Presenter.** `roslin-present`, a separate process that shows wimpd's layer list on the panel with the GPU and is the DRM master. See [the presenter and the displays](key/K11-presenter-display.md).

**Private input.** A file that is ours to use but never in git or published, such as a Mac's firmware or the control shell's keys. The user supplies it, and the build runs without it. See [the layered build](key/K22-layered-build.md).

**Process 1.** The first user process of the kernel, which reaps every orphan. On a ROSLIN machine it is roslin-init. See [roslin-init](key/K12-init.md).

**Project.** A folder made from a template in `Home.projects.<language>.<name>` by `project` or `*Project`, which `!Code` opens. See [development tools](minor/M09-dev-tools.md#323-new-projects).

**Protected Home.** A home partition that is a LUKS2 volume opened by a hardware key or its recovery code. roslin-init never puts a tmpfs in its place. See [the hardware key](minor/M17-hardkey.md#31-the-start-of-a-protected-home).

## R

**RAMFetch.** The Wimp messages by which one task asks another for data in memory rather than through a file. See [the Wimp protocol](key/K02-wimp-protocol.md).

**Recorded message.** A message sent with reason 18. If no task answers it before the sender polls again, it returns to the sender as reason 19. See [the Wimp protocol](key/K02-wimp-protocol.md).

**Recovery code.** 32 letters and digits, shown once in eight groups of four, that open a protected Home and its keyring when the key is lost. See [the hardware key](minor/M17-hardkey.md).

**Recovery key.** An X25519 key pair made with each recovery code and kept in Home's LUKS2 header, to which the keyring's store key is sealed. See [network settings and the Keyring](minor/M03-network-keyring.md#314-the-keyring-on-a-machine-with-a-hardware-key).

**Redraw.** The Wimp event that asks a task to draw part of a window's work area. In ROSLIN it carries all its rectangles at once. See [wimpd](key/K01-wimpd.md).

**Register layer.** The part of libriscos that answers SWIs with RISC OS's register and block layouts and turns them into typed calls. It is a veneer and holds no window state of its own. See [the SWI layer](key/K05-swi-layer.md).

**Release.** The name in the file `RELEASE`, such as `rr1`, that layer 5 writes into each image. A release is the commit at which its gates passed. See [the layered build](key/K22-layered-build.md#89-releases).

**Removable disc.** A USB stick or card that the mount service mounts and the filer shows as a disc with Eject. See [netd and networking](key/K17-netd.md#816-removable-discs).

**Restart box.** The window that says the computer is ready to be switched off, with Restart and Power off buttons, shown after a shutdown. See [Task Manager, Free, Pinboard and the Hourglass](minor/M01-desktop-tasks.md).

**RISC OS.** The operating system Acorn wrote for its ARM computers, maintained by RISC OS Open. ROSLIN reproduces the behaviour of RISC OS 5.30. See [the high-level design](01-high-level-design.md#4-system-context).

**RISC_OSLib.** RISC OS 5's C application library, used by Edit, Draw and Paint. See [RISC_OSLib](key/K09-risc-oslib.md).

**RMA.** RISC OS's Relocatable Module Area, a heap shared by modules. ROSLIN has none. runarm32 gives each ARM program a private one. See [runarm32](minor/M14-runarm32.md).

**ROSAPPS.** BOX's applications, each a Rust engine plus a shell. On ROSLIN all of them share one shell program. See [ROSAPPS](key/K14-rosapps.md).

**roslin-hardkey.** The hardware key's helper, the only program that talks to the key. See [the hardware key](minor/M17-hardkey.md#37-the-helpers-commands).

**roslin-init.** The program that runs as process 1 on a ROSLIN machine. See [roslin-init](key/K12-init.md).

**!Run.** An Obey file inside an application directory that starts the application. See [the OS layer](key/K04-libriscos-os.md).

**runarm26.** runarm32's sources built for 26-bit ARM code, which runs programs written before RISC OS 5. See [runarm26](minor/M19-runarm26.md).

**runarm32.** The program that runs a classic 32-bit ARM RISC OS program in a process of its own. See [runarm32](minor/M14-runarm32.md).

## S

**Scene.** An immutable description of the screen's layers, built by wimpd's Wimp thread and drawn by the compose thread without a lock. See [wimpd](key/K01-wimpd.md).

**Scope.** Who may reach a service's port: `machine` (loopback only), `network` (the local network) or `anywhere`. See [services and the firewall](key/K21-services.md).

**Seccomp filter.** A list of system calls that the kernel refuses a process. Every cell has one. See [shared libraries](minor/M16-shared-libraries.md#314-the-seccomp-filter).

**Seqlock.** A guard in which the writer makes a counter odd while it writes and even when it has done. A reader copies the data and retries if the counter was odd or changed. See [the Wimp protocol](key/K02-wimp-protocol.md).

**Service.** A background program in a service directory, `System.Services` or `Home.Services`, with a description that the service manager reads. See [services and the firewall](key/K21-services.md).

**Service manager.** `roslin-services`, which runs each service as a user of its own in a cell, binds its ports and starts it again when it ends. See [services and the firewall](key/K21-services.md).

**Session.** The programs roslin-init starts once wimpd is ready: the command in `roslin.run`, the lines of the file `Session`, or the default desktop tasks. See [roslin-init](key/K12-init.md). In ROSAPPS, a session is one engine process with its socket and buffer. See [ROSAPPS](key/K14-rosapps.md).

**SGF.** Smart Game Format: the text format in which !Go saves and loads a game. See [board games](minor/M21-board-games.md).

**Shelf.** ROSLINLANG's list of language manuals, which the image copies with each manual's site into `Home.Documents.ROSLINLANG`. See [Chat, Maps, ViewHelp](minor/M26-chat-maps-viewhelp.md).

**Shell.** `apps/rosapp`, the single program that is the `!RunImage` of every ROSAPPS application and owns its windows. See [ROSAPPS](key/K14-rosapps.md).

**Skia.** Google's open-source 2D graphics library. ROSLIN draws with Skia m157, using its CPU raster back end. See [the look](key/K10-gfx-look.md).

**Slotted session.** A ROSAPPS engine link whose page has 16 slots, one picture for each of the program's windows. !NZap uses one for its views. See [editors](minor/M23-editors.md).

**softfido.** A software FIDO2 key on the kernel's uhid device, used by the tests in place of a real key. See [the hardware key](minor/M17-hardkey.md#8-verification).

**soundd.** The only process that owns the sound output. It mixes clips and rings. See [sound](key/K16-sound.md).

**Sprite.** RISC OS's bitmap image format, kept in a sprite area or a sprite file of type &FF9. See [the look](key/K10-gfx-look.md).

**Stalled.** A task that has left events unread in its ring for 0.5 s with its tail unmoved. wimpd shows the hourglass over it. See [wimpd](key/K01-wimpd.md).

**Start token.** The value of `$ROSLIN_START_TOKEN` given to a program started by Wimp_StartTask. It links the child's Wimp_Initialise to the waiting parent. See [wimpd](key/K01-wimpd.md).

**Step.** One run of a build script that makes one output folder, keyed by the SHA-256 of what it is built from, and kept in a local or a shared cache. See [the layered build](key/K22-layered-build.md#86-steps-and-the-caches).

**StrongED.** A RISC OS programmer's text editor. Its F1 key asks StrongHelp about the word at the caret. See [RISC OS's applications](minor/M10-riscos-apps.md).

**StrongHelp.** A RISC OS hypertext manual viewer. It finds a page about a word, such as a `*` command, a SWI or a BBC BASIC keyword, in the installed manuals. See [help](minor/M04-help.md).

**Surface.** A window's shared memory: a 4096-byte header and two pixel buffers. The task draws one buffer while wimpd shows the other, and the two are exchanged by compare-and-swap. See [the Wimp protocol](key/K02-wimp-protocol.md).

**SWI.** Software interrupt: RISC OS's system call, identified by a number. ROSLIN has no SWIs in the kernel. libriscos answers them inside the calling process. See [the SWI layer](key/K05-swi-layer.md).

**SWI bridge.** The code in `basengine` that passes a BASIC program's `SYS` calls to libriscos, turning BASIC addresses into host pointers and back. See [BBC BASIC](key/K15-bbc-basic.md#88-sys-through-the-bridge).

**SYS.** The BBC BASIC statement that calls a SWI by name or number. See [BBC BASIC](key/K15-bbc-basic.md#88-sys-through-the-bridge).

**System variable.** A named string value shared by every program, such as `Obey$Dir`. ROSLIN keeps them in wimpd. See [the OS layer](key/K04-libriscos-os.md).

## T

**Task.** A program that has called Wimp_Initialise and holds a connection to wimpd. See [the Wimp client](key/K03-libriscos-wimp.md).

**Task handle.** The number by which wimpd names a task. A task receives it from Wimp_Initialise. See [the Wimp protocol](key/K02-wimp-protocol.md#58-message-numbers-and-handles).

**Task Manager.** The task named "Task Manager" that shows the running tasks and shuts the desktop down. wimpd keeps its icon at the right of the icon bar. See [Task Manager, Free, Pinboard and the Hourglass](minor/M01-desktop-tasks.md).

**Task window.** A command line running inside the desktop, whose output is shown in a window. See [TaskWindow and Throwback](minor/M05-taskwindow-throwback.md).

**Territory.** The RISC OS module that gives a country's language, date formats and character rules. ROSLIN's territory is the UK only. See [system SWIs](key/K08-swi-system.md#54-territory-dates-and-os_heap).

**Test box.** The virtual machine that `tests/run-box.sh` boots to run the suites, made by the layered build from the tree alone. See [the layered build](key/K22-layered-build.md#87-the-test-box).

**Theme.** A directory under `res/Themes` that sets the look of the whole desktop. See [the look](key/K10-gfx-look.md).

**32-bit-clean process.** A 64-bit Linux process whose image, heap, stack and arguments all lie below 2 GB, so that any address fits in a 32-bit `int`. RISC OS's own C programs run in one. See [the SWI layer](key/K05-swi-layer.md).

**Threat model.** What ROSLIN protects, from whom, and what it leaves out. See [ROSLIN security](02-security.md#3-the-threat-model).

**Throwback.** The DDEUtils protocol that sends compiler errors to an editor. See [TaskWindow and Throwback](minor/M05-taskwindow-throwback.md).

**Tk.** Tcl's graphical toolkit. ROSLIN's port makes each Tk toplevel a Wimp window. See [Tk](minor/M18-tk.md).

**tkinter.** Python's binding to Tk, linked into `!Python3`. See [Tk](minor/M18-tk.md#39-tk-for-c-python-lua-and-mojo).

**TkScript.** ROSLIN's file type &A6B, `.tk`: a Tcl script that uses Tk, run by `wish`. See [Tk](minor/M18-tk.md#38-wish-and-tkscripts).

**Toolbox.** RISC OS's library of ready-made window objects, such as dialogue boxes and menus, which a program loads from a resource file. ROSLIN hosts its modules inside the program. See [system SWIs](key/K08-swi-system.md#55-the-toolbox-host).

**Trust boundary.** A line between parts of the system that trust each other differently, at which a guard checks what crosses: the firewall, a Linux user, a cell, a socket's peer check or the encryption of Home. See [ROSLIN security](02-security.md#33-trust-boundaries).

**Trusted root.** A directory under which the filer runs an application's `!Boot`. See [the OS layer](key/K04-libriscos-os.md).

**Twin.** A processor re-implementation of a GPU drawer, used as the fallback and the pixel reference. See [games and scene presenters](minor/M15-games-scenes.md).

**Typed calls.** libriscos's C API with LP64 structures, such as `wimp_poll()`, used by ROSLIN's own programs. See [the Wimp client](key/K03-libriscos-wimp.md).

## U

**UCI.** The Universal Chess Interface: the line protocol on a pipe that !Chess uses to speak to Stockfish. See [board games](minor/M21-board-games.md).

**!Unlock.** The start-up prompt's one task, which asks for a protected Home's PIN on `wimpd --unlock`. See [the hardware key](minor/M17-hardkey.md#32-the-start-up-prompt).

## V

**VDU.** RISC OS's text and graphics output stream: control codes with parameters and printable characters. See [the Wimp and VDU on RISC OS blocks](key/K06-swi-wimp-vdu.md).

**Veneer.** A thin function that turns one calling convention into another and adds no behaviour. See [the SWI layer](key/K05-swi-layer.md).

**Visible area.** The part of a window's extent that the window shows on the screen, in OS units. See [wimpd](key/K01-wimpd.md).

## W

**Wimp.** RISC OS's window manager: the Window, Icon, Menu and Pointer system. On ROSLIN it is wimpd together with libriscos. See [wimpd](key/K01-wimpd.md).

**wimpd.** ROSLIN's window server: one Linux process that keeps the window stack, input, menus, the icon bar and messages, and composes the screen. See [wimpd](key/K01-wimpd.md).

**Window handle.** The number by which wimpd names a window. Each level of an open menu also has one. See [the Wimp protocol](key/K02-wimp-protocol.md#58-message-numbers-and-handles).

**wish.** Tcl with Tk, `!Tcl/bin/wish`. `!Wish` is a console for it on the icon bar. See [Tk](minor/M18-tk.md#38-wish-and-tkscripts).

**Work area.** The inside of a window, which its task draws. See [the Wimp client](key/K03-libriscos-wimp.md).

## X

**X bit.** Bit 17 (`0x20000`) of a SWI number. With it set, an error is returned to the caller rather than raised. See [the SWI layer](key/K05-swi-layer.md).

## Z

**zig.** The zig 0.15 toolchain, which ROSLIN uses as its C and C++ cross compiler and linker for `aarch64` and `x86_64` Linux. See [build and test](key/K20-build-test.md).
