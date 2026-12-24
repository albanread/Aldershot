# Glossary

This glossary explains the terms used in this manual, from Tcl and from RISC OS. Each entry links to the chapter that covers the subject. The entries are in alphabetical order, ignoring a leading `!`, `*`, `&` or `::`.

## A

**Alias.** A `*` command defined as text in the system variable `Alias$Name`. `!Tcl` defines `*Tclsh` this way. The shell treats an alias as a command. See [The shell](riscos/01-the-shell.md#unknown-words).

**Application directory.** A directory whose name starts with `!`, such as `!Tcl`, which the Filer shows as one program. It contains the program, its `!Boot` and `!Run` files and its icons. See [The !Tcl application](guide/01-the-application.md).

**Argument expansion.** The `{*}` prefix on a word, which makes each element of a list a separate argument. See [Syntax](language/01-syntax.md#argument-expansion).

**Array.** A Tcl variable that holds elements named by strings, written `name(index)`. See [Variables](language/03-variables.md#arrays).

## B

**Background error.** An error in a script run from the event loop, such as a timer or a window's binding, which has no caller to catch it. It is passed to the interpreter's handler. See [Errors](language/09-errors.md#background-errors).

**Binding.** A script attached to an event and run when the event happens. In Tk it is attached with `bind` to a widget, a class of widgets or every widget. In a window of the declaritive package it is attached with `declaritive::bind`. See [Events and bindings](tk/03-events.md) and [Windows](riscos/05-windows.md#events-and-bindings).

**Block.** A piece of memory held by the riscos package for a SWI to read or write, named by a string such as `block1`. See [riscos::block](riscos/02-the-riscos-package.md#riscosblock).

**!Boot.** An Obey file inside an application directory that the Filer runs when it first sees the application. In `!Tcl`, it sets `Tcl$Dir`. See [The !Tcl application](guide/01-the-application.md#what-boot-and-run-do).

**BOX.** ROSLIN's sister project, which runs RISC OS as one Linux process. ROSLIN's Tcl runs BOX's Tcl scripts. See [Differences](appendix/03-differences.md#from-boxs-tcl).

**Braces.** `{` and `}` around a word, which prevent all substitution inside it. See [Syntax](language/01-syntax.md#words).

## C

**Call chain.** The ordered list of method implementations that TclOO runs for one method call: filters, mixins, the object's own methods, its class and its superclasses. `next` moves along it. See [Objects](language/10-objects.md#classes-and-objects).

**Cell.** The part of the system that the service manager arranges for one service: its own user, its own state folder, its own `/tmp`, and only the folders of Home that its description names. See [Writing a service](riscos/11-writing-a-service.md#where-it-runs).

**Channel.** An open stream of data, such as a file, a socket or the standard output, named by a string such as `file5`. See [Channels](library/07-channels.md).

**Class.** In TclOO, an object that describes other objects, its instances: their methods, variables and constructor. See [oo::class](language/10-objects.md#ooclass).

**Command.** In Tcl, a line of words whose first word names what to do. In RISC OS, a `*` command of the command line. See [Syntax](language/01-syntax.md#scripts-and-commands).

**Command substitution.** Text in square brackets, which Tcl runs as a script and replaces with its result. See [Syntax](language/01-syntax.md#command-substitution).

**Control connection.** The window server's interface for driving the desktop from a program, which it obeys only when it is started with `--control`. The wimp package uses it. See [The wimp package](riscos/06-the-wimp-package.md#a-desktop-that-may-be-driven).

**Coroutine.** A procedure call that can suspend itself with `yield` and be resumed later. See [Coroutines](language/11-coroutines.md).

## D

**Declaritive.** ROSLIN's library of declared windows. A program describes a window as data, and Declaritive creates and manages it. See [Windows](riscos/05-windows.md).

**Dictionary.** A Tcl value that holds keys and values as a list of pairs. See [Dictionaries and arrays](library/04-dicts-and-arrays.md).

**Drop box.** The small window that Tk's `tk_getOpenFile` and `tk_chooseDirectory` open on ROSLIN, onto which a file or directory is dragged from the Filer. See [Dialogues](tk/05-dialogues.md#tk_getopenfile-and-tk_choosedirectory-the-drop-box).

## E

**Encoding.** A rule for turning characters into bytes, such as UTF-8 or Latin-1. See [Binary data and encodings](library/08-binary-and-encodings.md#encodings).

**Engine.** The program behind a ROSAPPS application, which holds the document and is sent commands as lines of text. See [ROSAPPS applications](riscos/07-rosapps.md).

**Ensemble.** A command whose first argument names a subcommand, such as `string length`. See [Namespaces](language/07-namespaces.md#namespace-ensemble).

**Error code.** A list kept with an error, for a program to test, whose first element names the class of error, such as `RISCOS` or `POSIX`. See [Errors](language/09-errors.md#error-codes).

**Escape.** The key that interrupts a program in a task window. At Tcl's prompt it ends the running command. See [The prompt](guide/02-the-prompt.md#escape).

**Event loop.** The part of Tcl that waits for timers, channels and windows and runs their handlers. See [The event loop](language/12-events.md).

## F

**File descriptor.** The number by which a Linux process refers to an open file, pipe or socket. Tcl's channels are built on descriptors, but Tcl cannot make a channel from one that it inherited. See [Writing a service](riscos/11-writing-a-service.md#saying-it-is-ready).

**File type.** RISC OS's 12-bit number for the kind of file, such as &A6D for Tcl. On ROSLIN it is kept in a `,xxx` suffix on the Linux name. See [Names, files and variables](riscos/03-names-files-variables.md#file-types).

**Filer.** RISC OS's file manager, which shows directories in windows and runs files when they are double-clicked.

**Filter.** In TclOO, a method that runs around every call of the object's other methods, before them in the call chain. See [oo::define](language/10-objects.md#oodefine).

## G

**!GamePane.** A ROSLIN application with a drawing canvas, in which a program can draw and read keys. See [The game pane](riscos/09-gamepane.md).

**Geometry manager.** The part of Tk that places a widget inside its parent and sizes them: `pack`, `grid` or `place`. See [Widgets and geometry managers](tk/02-widgets.md#geometry-managers).

**Glob pattern.** A pattern with `*`, `?` and `[chars]`, as used by `string match` and `glob`. See [string match](library/01-strings.md#string-match).

**!GraphTask.** A ROSLIN application that emulates a RISC OS screen, which a program draws on with VDU codes. See [The game pane](riscos/09-gamepane.md).

## I

**Interpreter.** A Tcl execution context with its own commands and variables. A program can create child interpreters. See [Interpreters and loading](library/12-interpreters.md).

## L

**Lambda.** An anonymous procedure, written as a list of an argument list and a body, and run with `apply`. See [apply](language/06-procedures.md#apply).

**libriscos.** ROSLIN's library that gives a Linux program RISC OS's interfaces: SWIs, `*` commands, system variables, file names and the Wimp. Tcl's riscos package is built on it. See [The riscos package](riscos/02-the-riscos-package.md).

**Line editor.** The editor with which a line is typed at a task window's prompts, including Tcl's. The arrow keys move within the line and recall earlier lines. See [The prompt](guide/02-the-prompt.md#the-keys).

**List.** A Tcl value made of elements separated by white space, quoted where needed. See [Lists](library/03-lists.md).

## M

**Mixin.** In TclOO, a class whose methods are added to an object or a class without becoming its superclass. A mixin's methods come before the class's own in the call chain. See [oo::define](language/10-objects.md#oodefine).

**Module.** A Tcl package held in one file named `name-version.tm`. See [Script library](library/13-script-library.md#tcl-modules).

## N

**Namespace.** A named collection of commands and variables, such as `::riscos`. See [Namespaces](language/07-namespaces.md).

**Notifier.** The part of Tcl that waits for events. ROSLIN's notifier waits inside the Wimp's poll when the program has windows. See [The one loop](riscos/10-the-event-loop.md).

## O

**Obey file.** A RISC OS file of type &FEB that holds `*` commands, run one after another. `!Boot` and `!Run` are Obey files.

**Object.** In TclOO, a command with its own namespace and methods, made from a class. See [Objects](language/10-objects.md).

**OS units.** RISC OS's screen coordinates, with `y` increasing upwards. The wimp package's positions are in OS units. See [The wimp package](riscos/06-the-wimp-package.md#places-and-windows).

## P

**Package.** A named, versioned unit of Tcl code, loaded with `package require`. See [Packages](language/08-packages.md).

**Procedure.** A command written in Tcl with `proc`. See [Procedures](language/06-procedures.md).

**Prompt.** The place where Tcl waits for a command to be typed. On ROSLIN it is the shell. See [The prompt](guide/02-the-prompt.md).

## R

**Reflected channel.** A channel whose data is supplied and consumed by Tcl code instead of a file or a socket. See [chan create](library/07-channels.md#chan-create).

**RISC OS name.** A file's name in RISC OS's form, with `.` between its parts, such as `HostFS::Home.$.Notes.todo`. See [Names, files and variables](riscos/03-names-files-variables.md#two-names-for-every-file).

**ROSAPPS.** The family of document applications that ROSLIN shares with BOX, each a shell over an engine. See [ROSAPPS applications](riscos/07-rosapps.md).

**ROSLIN.** The RISC OS desktop rebuilt as ordinary Linux programs: a window server, a library of RISC OS interfaces, and the desktop's applications. See [the home page](README.md).

**!Run.** An Obey file inside an application directory that is run when the application is double-clicked. See [The !Tcl application](guide/01-the-application.md#what-boot-and-run-do).

**Run target.** A place where a program runs and shows its output: a task window, `!GraphTask`, `!GamePane` or its own windows. See [Running programs](guide/03-running-programs.md#run-targets).

## S

**Safe interpreter.** A child interpreter without the commands that reach files, programs and the network. See [Interpreters and loading](library/12-interpreters.md#safe-interpreters).

**Save box.** A small window with a file icon that is dragged to a directory or a program, which is how RISC OS programs save files. Tk's `tk_getSaveFile` opens one on ROSLIN. See [Windows](riscos/05-windows.md#save-boxes-and-dropped-files) and [Dialogues](tk/05-dialogues.md#tk_getsavefile-the-save-box).

**Script.** A string of Tcl commands, held in a file or a value. See [Syntax](language/01-syntax.md).

**Service.** A program that the service manager runs in the background, described by a `!Service` file in `Home.Services` or `System.Services`. See [Writing a service](riscos/11-writing-a-service.md).

**Service manager.** `roslin-services`, the program that runs ROSLIN's services and keeps their logs. See [Writing a service](riscos/11-writing-a-service.md).

**!Services.** The desktop's window onto the service manager, which shows the services, their states and logs, and the firewall. See [Writing a service](riscos/11-writing-a-service.md#starting-and-watching-it).

**Shell.** The program that reads commands typed by a person. On ROSLIN, Tcl's prompt is the shell. See [The shell](riscos/01-the-shell.md).

**Star command.** A command of RISC OS's command line, written with a leading `*`, such as `*Cat`. See [The shell](riscos/01-the-shell.md).

**Substitution.** Tcl's replacement of `$name`, `[script]` and backslash sequences in a word before a command runs. See [Syntax](language/01-syntax.md#substitution).

**SWI.** A RISC OS system call, named by a number and a name, such as `OS_ReadMonotonicTime`. See [SWIs and memory](riscos/04-swis-and-memory.md).

**System variable.** A named value held by the desktop and shared by its programs, such as `Tcl$Dir`. See [Names, files and variables](riscos/03-names-files-variables.md#system-variables).

## T

**Task.** A desktop program known to the Wimp, which receives events through `Wimp_Poll`. A Tcl program becomes one with `declaritive::task`. See [Windows](riscos/05-windows.md#declaritivetask).

**Task window.** A window in which a text program runs, as in a terminal. Tcl's prompt and scripts run in one. See [The prompt](guide/02-the-prompt.md).

**TclOO.** Tcl's built-in object system, with classes, objects, methods, mixins and filters, in the namespace `oo`. See [Objects](language/10-objects.md).

**tclsh.** The Tcl program. ROSLIN's copy is `!Tcl`'s `bin/tclsh`. See [The !Tcl application](guide/01-the-application.md).

**Tk.** Tcl's window toolkit, which makes widgets and binds scripts to their events. ROSLIN includes Tk 9.1.0, over its own port to the RISC OS desktop, in `wish`. See [Tk on ROSLIN](tk/01-tk-on-roslin.md).

**TkScript.** The file type &A6B, for a Tk script. A TkScript file, or a file whose name ends in `.tk`, runs in `wish` with no task window when it is double-clicked. See [wish, the windowing shell](guide/05-wish.md#a-tkscript-file).

**Toplevel.** A separate Tk window on the desktop, such as `.`, the main window, or one created with `toplevel`. See [Windows and menus](tk/04-windows-and-menus.md).

**Trace.** A script run when a variable is read or written, or a command is called or renamed. See [trace](library/11-introspection.md#trace).

**Transformation.** Tcl code pushed onto a channel that changes the data read from it or written to it, such as compression. See [chan push](library/07-channels.md#chan-push).

**ttk.** Tk's themed widgets, such as `ttk::button` and `ttk::entry`, drawn by a theme. On ROSLIN the theme is `roslin`, which draws them as the desktop's own controls. See [Fonts and the look](tk/06-fonts-and-look.md#the-theme-roslin).

## U

**unknown.** The command Tcl calls for a command word it does not know. On ROSLIN it tries the word as a `*` command. See [The shell](riscos/01-the-shell.md#unknown-words).

## W

**Widget.** A part of a Tk window, such as a button, a field or a canvas, named by a path such as `.f.ok`. See [Widgets and geometry managers](tk/02-widgets.md).

**Wimp.** RISC OS's window manager. On ROSLIN its part is played by the window server, `wimpd`, and libriscos.

**Wimp_Poll.** The call by which a Wimp task waits for its next event. On ROSLIN, Tcl's event loop waits in it while the program has windows. See [The one loop](riscos/10-the-event-loop.md).

**wish.** Tcl with Tk, the windowing shell, which is `!Tcl`'s `bin/wish`. It runs TkScript files and `*Wish`, and `!Wish` provides a console for it. See [wish, the windowing shell](guide/05-wish.md).

**!Wish.** The application in `Apps` whose icon bar icon opens a console for typing Tcl and Tk commands. See [!Wish](guide/05-wish.md#wish).

**Word.** One argument of a Tcl command, separated from the next by white space. See [Syntax](language/01-syntax.md#words).

**Workflow.** A Tcl script of type &A6C that takes documents through stages performed by ROSAPPS engines. See [Workflows](riscos/08-workflows.md).
