# Glossary

This glossary defines the terms used in this book, from RISC OS and from ROSLIN. The entries are in alphabetical order, ignoring a leading `!`, `*` or `&`. Each entry links to the chapter that covers its term.

## A

**Application directory.** A directory whose name starts with `!`, such as `!Hello`. The Filer shows it as one icon, runs its `!Boot` when it first sees it and its `!Run` when it is double-clicked. See [Application directories and file types](guide/03-applications-and-file-types.md).

**Atlas.** The game pane's sheet of 512 by 512 pixels that holds the frames of a program's sprites. See [Sprites, tiles and scenes](gamepane/03-sprites-tiles-and-scenes.md#sprites).

## B

**BEAM.** The virtual machine of Erlang/OTP, on which Erlang, Elixir and Gleam run. It ships in `!Erlang`. See [The BEAM](beam/01-what-the-beam-is.md).

**!Boot.** An Obey file inside an application directory that the Filer runs when it first sees the application. See [Application directories and file types](guide/03-applications-and-file-types.md).

**BOX.** A sister project of ROSLIN, from which ROSLIN takes the game pane, the ROSAPPS applications and the design of several libraries.

## C

**Cell.** The view of the system that a service runs in: the system read-only, its own directory, its state folder, and only the folders of Home that its description names. See [What a service is given](services/03-what-a-service-is-given.md#its-cell).

**!Code.** ROSLIN's editor for programs, which creates, builds, runs and debugs them. See [Projects in !Code](guide/04-projects-in-code.md).

**Colour scheme.** One of the game pane's 32 palettes of 16 colours for sprites. See [Sprites, tiles and scenes](gamepane/03-sprites-tiles-and-scenes.md#sprites).

## D

**Declaritive.** ROSLIN's library of windows described as data, in JSON. See [Declaritive windows](desktop/02-declaritive-windows.md).

**Description.** The file `!Service` in a service's directory, which specifies what to run and what the service is given. See [The description](services/02-the-description.md).

## E

**Engine.** The program of a ROSAPPS application that owns the document and draws its page, while the shell owns the windows. See [ROSAPPS engines](desktop/04-rosapps-engines.md).

**Escape stream.** The game pane's calls written as text on standard output, for languages that call no SWIs. See [The calls and their errors](gamepane/05-the-calls-and-their-errors.md#the-escape-stream).

## F

**File type.** A number from &000 to &FFF that identifies what a file contains. On ROSLIN it is kept in the file's Linux name, as a suffix such as `,ffb`. See [Application directories and file types](guide/03-applications-and-file-types.md#file-types).

**Firewall.** ROSLIN's guard on inbound connections, which refuses every connection from another machine that no rule allows. See [Ports and the firewall](services/04-ports-and-the-firewall.md#the-firewall).

## G

**Game pane.** A fixed picture of 640 by 360 pixels in colour numbers, with sprites, tiles, scenes, text and sound, shown by `!GamePane`. See [What the game pane is](gamepane/01-what-the-game-pane-is.md).

**GraphTask.** The application `!GraphTask`, which gives a program its own RISC OS screen and draws its VDU codes. See [What GraphTask is](graphtask/01-what-graphtask-is.md).

## I

**Icon bar.** The bar along the bottom of the desktop, which holds an icon for each disc and for each application that has one. See [The life of a task](desktop/01-the-life-of-a-task.md#the-icon-bar).

**INKEY number.** A negative number that BBC BASIC's `INKEY` uses to ask whether one key is held. The game pane's input calls take one. See [Input and sound](gamepane/04-input-and-sound.md#keys).

## L

**libriscos.** ROSLIN's library of RISC OS's calls for Linux programs: the SWIs, the Wimp client, the game pane calls and much else.

## M

**Message.** A block that one task sends another through the window manager, such as `Message_DataLoad` when a file is dropped on a window. See [The life of a task](desktop/01-the-life-of-a-task.md#messages-and-files).

**Mode.** A screen mode: a size in pixels and a number of colours, chosen with VDU 22 or `MODE`. See [Drawing with VDU codes](graphtask/02-drawing-with-vdu-codes.md#screen-modes).

## N

**Notify descriptor.** The descriptor on which a service writes `READY` and `STATUS=` lines to the service manager. See [What a service is given](services/03-what-a-service-is-given.md#the-notify-descriptor).

## O

**Obey file.** A text file of `*` commands, of type &FEB, which are obeyed in turn. `!Boot` and `!Run` are Obey files.

**OS units.** RISC OS's measure of the screen, with y counting upwards. A desktop pixel is 2 OS units, and so is a pixel of MODE 27 and MODE 28. See [Drawing with VDU codes](graphtask/02-drawing-with-vdu-codes.md#coordinates).

## P

**Poll loop.** The loop at the centre of every desktop application, which calls `Wimp_Poll` and handles each event it returns. See [The life of a task](desktop/01-the-life-of-a-task.md#the-poll-loop).

## R

**Run action.** The action taken when a file of a given type is double-clicked, set by the system variable `Alias$@RunType_XXX`. See [Application directories and file types](guide/03-applications-and-file-types.md#run-actions).

**Runner.** The language program under which `!GraphTask` and `!GamePane` run a source file. See [What GraphTask is](graphtask/01-what-graphtask-is.md#which-programs-graphtask-runs).

**ROSAPPS.** The family of document applications that ROSLIN shares with BOX, each a shell and an engine. See [ROSAPPS engines](desktop/04-rosapps-engines.md).

## S

**Scene.** One of the game pane's twelve backdrops. See [Sprites, tiles and scenes](gamepane/03-sprites-tiles-and-scenes.md#scenes).

**Screen bank.** One of two copies of a GraphTask screen, one drawn in while the other is shown. See [Input, frames and limits](graphtask/03-input-frames-and-limits.md#frames-and-screen-banks).

**Service.** A program that the service manager runs in the background, with no window. See [What a service is](services/01-what-a-service-is.md).

**Service manager.** `roslin-services`, the program that runs every service. See [What a service is](services/01-what-a-service-is.md).

**SWI.** A software interrupt: a call to RISC OS by number or name, such as `Wimp_Poll` or `GamePane_Rect`. On ROSLIN, libriscos handles them.

## T

**Task.** A program that has called `Wimp_Initialise` and so takes part in the desktop. See [The life of a task](desktop/01-the-life-of-a-task.md).

**Task window.** A desktop window that holds a `*` command line, as a terminal does. Command-line programs run in one. See [Command-line programs](guide/02-command-line-programs.md#the-task-window).

**Tile layer.** One of the game pane's four scrolling maps of 8 by 8 tiles. See [Sprites, tiles and scenes](gamepane/03-sprites-tiles-and-scenes.md#tile-layers).

**Tk.** The window toolkit of Tcl, which ROSLIN provides on the RISC OS desktop. See [Tk](desktop/03-tk.md).

## V

**VDU codes.** RISC OS's stream of text and graphics output, in which printable characters are text and control codes select modes, set colours and plot. See [Drawing with VDU codes](graphtask/02-drawing-with-vdu-codes.md).

## W

**Wimp.** RISC OS's window manager: windows, icons, menus and the pointer. On ROSLIN, `wimpd` performs this role. See [The life of a task](desktop/01-the-life-of-a-task.md).
