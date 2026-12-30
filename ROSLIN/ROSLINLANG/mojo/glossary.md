# Glossary

## A

**Abort.** An immediate end to the program, with no error that can be caught. It follows a mistake such as reading an empty `Optional` or a failed `assert`. See [errors that end the program](language/09-errors.md#errors-that-end-the-program).

**Alphabet.** The character set RISC OS uses for bytes above 127, read with OS_Byte 71: 111 is UTF-8 and 101 is Latin1. See [the character set](appendix/05-character-set.md#the-alphabet).

**Application directory.** A directory whose name starts with `!`, which the Filer shows with its own icon and runs by its `!Run` file. !Code's Build for makes a Mojo program into one. See [making an application](guide/04-kinds-of-program.md#making-an-application).

**Argument convention.** A word before an argument's name that specifies how the function receives it: `mut`, `var`, `out`, `ref`, `deinit`, or nothing for an immutable reference. See [argument conventions](language/06-functions.md#argument-conventions).

**ASAP destruction.** Mojo's rule that a value is destroyed immediately after its last use, not at the end of its block. See [ASAP destruction](language/08-ownership-and-lifetimes.md#asap-destruction).

## B

**Block.** In RISC OS, an area of memory whose layout a SWI defines, such as a window definition or a poll block, made of 32-bit words. See [registers, words and addresses](riscos/01-the-riscos-package.md#registers-words-and-addresses).

**BOX.** The RISC OS-like system for which the riscos package and the compiler's RISC OS support are written. Its Mojo programs are 32-bit ARM programs. See [differences from BOX](appendix/03-differences.md#from-box).

**Buffer.** The riscos package's block of memory for a SWI to fill, freed late so that it outlives its last use. See [Buffer](riscos/02-swi.md#buffer).

**Build for.** !Code's packaging of a built program as a command, or as an application for the desktop, GraphTask or the game pane. See [Build for](guide/03-code-ide.md#build-for).

## C

**Capture.** A nested function's use of a variable of the enclosing function. It is declared with `capturing` or a capture list. See [closures](language/06-functions.md#nested-functions-and-closures).

**Caret.** The text cursor of the desktop, which marks the window and icon that receive keys. See [Window.place_caret](riscos/07-desktop-applications.md#windowplace_caret).

**Closure.** A nested function that uses variables of the enclosing function. See [nested functions and closures](language/06-functions.md#nested-functions-and-closures).

**!Code.** ROSLIN's integrated development environment, which edits, builds, runs and debugs Mojo programs. See [!Code](guide/03-code-ide.md).

**Codepoint.** One Unicode character, and the type that holds one. See [Codepoint](library/03-strings.md#codepoint).

**comptime.** The word that marks what the compiler works out while compiling: constants, `comptime if`, `comptime for` and `comptime assert`. See [compile-time programming](language/11-compile-time-programming.md).

**Console mode.** The state of a ROSLIN Mojo program that has not called Wimp_Initialise, in which its VDU output is sent to standard output as bytes. See [console mode](riscos/12-swis-on-roslin.md#console-mode).

**Copyable.** The trait of a type that can be copied with `.copy()`. See [Copyable](library/07-traits.md#copyable).

## D

**Declaritive.** ROSLIN's library of windows described in JSON, which lays out, draws and handles them for a program. See [riscos.declaritive](riscos/08-declaritive.md).

**Decorator.** A line starting `@` before a function or struct that changes how the compiler treats it, such as `@fieldwise_init`. See [decorators](language/06-functions.md#decorators).

**Docstring.** A string literal that is the first statement of a module, function, struct or field, and documents it. See [docstrings](language/01-lexical-structure.md#docstrings).

**DType.** A name for a numeric element type, such as `DType.float32`, used by `SIMD`. See [DType](library/02-numbers-and-mathematics.md#dtype).

## E

**Engine.** The program behind a ROSLIN application's window that does its work. !Code's engine builds Mojo programs, and `*Mojo` runs it as a command. See [how a program is built](guide/02-the-mojo-command.md#how-a-program-is-built).

**Error.** Mojo's standard error type, which holds a message. The riscos package raises one for every RISC OS error. See [Error](language/09-errors.md#error).

**Error block.** RISC OS's form of an error, which is a 32-bit number followed by a text. It is held in memory, and a failed SWI returns its address. See [RISC OS errors on ROSLIN](language/09-errors.md#risc-os-errors-on-roslin).

## F

**File type.** A 12-bit number that RISC OS gives each file, such as &FFF for Text and &A6E for Mojo. On ROSLIN it is kept in the Linux name as a `,xxx` suffix. See [riscos.files](riscos/03-files.md#file-types).

**Filer.** RISC OS's file manager, whose windows show directories. Double-clicking a file there runs or opens it.

## G

**Game pane.** ROSLIN's 640 by 360 picture for games, in `!GamePane`'s window. A Mojo program draws in it with `riscos.gamepane`. See [where a program runs](guide/04-kinds-of-program.md#where-a-program-runs).

**GCOL.** BBC BASIC's graphics colour statement, and the colour number and plotting action it sets. See [gcol](riscos/05-vdu-graphics.md#gcol).

**Generated module.** One of the 45 modules of the riscos package made from the PRM database, with one function for each SWI. See [the generated modules](riscos/11-generated-modules.md).

**GraphTask.** `!GraphTask`, the ROSLIN application whose window is a screen for a program that draws by VDU codes. See [VDU programs](guide/04-kinds-of-program.md#vdu-programs).

## H

**HostFS.** The filing system through which a RISC OS name reaches the Linux file system on ROSLIN, as in `HostFS::Host.$.tmp`. See [RISC OS names and Linux paths](riscos/03-files.md#risc-os-names-and-linux-paths).

## I

**Icon.** A rectangle in a window that shows text or a sprite and may respond to the mouse, such as a button or a writable field. See [icons](riscos/07-desktop-applications.md#icons).

**Icon bar.** The bar along the foot of the desktop, where applications place their icons. See [iconbar_icon](riscos/07-desktop-applications.md#iconbar_icon).

**ImplicitlyCopyable.** The trait of a type that is copied whenever it is assigned, such as `Int` and `String`. See [ImplicitlyCopyable](library/07-traits.md#implicitlycopyable).

**Indirected icon.** A Wimp icon whose text is kept in the program's memory rather than in the icon, so that it can be longer and can change. See [icons](riscos/07-desktop-applications.md#icons).

## K

**Kernel.** In the Worker SWIs, the code a job runs. ROSLIN has one built-in kernel, mandel_row. See [workers](riscos/10-workers-text-and-maths.md#workers).

## L

**Language server.** A program that an editor asks about a language as the user types, for errors, completion and definitions. Mojo's is `mojo-lsp-server`. See [colouring and the language server](guide/03-code-ide.md#colouring-and-the-language-server).

**let.** This compiler's binding of a name to a value without a copy. See [let](language/03-variables-and-constants.md#let).

**libriscos.** ROSLIN's library that answers RISC OS's calls for programs that are Linux processes, by talking to ROSLIN's window server and services. See [how a call reaches ROSLIN](riscos/01-the-riscos-package.md#how-a-call-reaches-roslin).

**Lifecycle method.** One of the methods that create, copy, move and destroy a value: `__init__`, `copy`, the move constructor and `__deinit__`. See [lifecycle methods](language/07-structs-and-traits.md#lifecycle-methods).

**LLVM.** The compiler framework that Mojo uses to generate native machine code. See the [home page](README.md).

## M

**Menu.** A list of choices that the desktop opens when the user clicks Menu, the middle mouse button. See [Menu](riscos/07-desktop-applications.md#menu).

**Message.** A block of data that one Wimp task sends to another, such as Message_DataLoad to load a file. See [the poll loop](riscos/07-desktop-applications.md#the-poll-loop).

**Mode variable.** A number that describes the screen mode, such as its width in pixels, read with OS_ReadModeVariable. See [mode variables](riscos/05-vdu-graphics.md#mode-variables).

**Module.** One Mojo source file, imported by its name. A RISC OS module is something else: a part of the operating system that provides SWIs. See [modules](language/10-modules-and-packages.md#modules).

**Mojo.** A compiled language with Python's syntax, static types and value ownership. See [the manual's home page](README.md).

**Movable.** The trait of a type that can be moved with `^`. See [Movable](library/07-traits.md#movable).

**musl.** The C library that every ROSLIN Mojo program is linked with. The link is static, except for a program that calls Python. See [riscos.clib](riscos/11-generated-modules.md#riscosclib).

## N

**Null event.** The event that Wimp_Poll returns when nothing else has happened. It is delivered only to a program that asks for it. See [WimpApp.null_event](riscos/07-desktop-applications.md#wimpappnull_event).

## O

**Obey file.** A RISC OS file of `*` commands, of type &FEB, such as an application's `!Run`. See [making an application](guide/04-kinds-of-program.md#making-an-application).

**Origin.** The compiler's record of what a reference points into, which it uses to check that the reference stays valid. See [origins](language/08-ownership-and-lifetimes.md#origins).

**OS unit.** RISC OS's unit of screen distance. On ROSLIN's desktop a pixel is two OS units each way. See [riscos.vdu](riscos/05-vdu-graphics.md).

## P

**Package.** A directory of Mojo modules with an `__init__.mojo` file, such as `riscos`. See [packages](language/10-modules-and-packages.md#packages).

**Pane.** A window that is attached to another window and moves with it, such as a toolbar. See [Desktop.attach_pane](riscos/07-desktop-applications.md#desktopattach_pane).

**Parameter.** A value known at compile time, given in square brackets, that makes a function or struct generic. See [parameters](language/11-compile-time-programming.md#parameters).

**PLOT.** BBC BASIC's general drawing statement, which draws lines, shapes and fills by a code number. See [plot](riscos/05-vdu-graphics.md#plot).

**Poll loop.** The loop at the heart of a Wimp task, which calls Wimp_Poll and handles each event. See [the poll loop](riscos/07-desktop-applications.md#the-poll-loop).

**Pollword.** A word in memory that Wimp_Poll watches. When it is not zero, the program is told. Workers use one. See [use_pollword](riscos/07-desktop-applications.md#desktopuse_pollword).

**Prelude.** The part of the standard library imported into every module automatically. See [the prelude](language/10-modules-and-packages.md#the-prelude).

**PRM.** The RISC OS Programmer's Reference Manuals, which describe every SWI. The generated modules give each binding's PRM page. See [the generated modules](riscos/11-generated-modules.md).

## R

**raises.** The mark of a function that can raise an error. See [raises](language/09-errors.md#raises).

**Reason code.** The number that Wimp_Poll returns to say which event happened. See [the poll loop](riscos/07-desktop-applications.md#the-poll-loop).

**Regs.** The riscos package's ten registers for a SWI, 64 bits each on ROSLIN. See [Regs](riscos/02-swi.md#regs).

**RISC OS name.** A file name in RISC OS's form, with `.` between directories, such as `<Obey$Dir>.Data`. See [RISC OS names and Linux paths](riscos/03-files.md#risc-os-names-and-linux-paths).

**riscos package.** The Mojo package of RISC OS bindings and the library over them. See [the riscos package](riscos/01-the-riscos-package.md).

**ROSLIN.** A desktop inspired by RISC OS, made of ordinary Linux programs. See [the manual's home page](README.md).

## S

**Scrap directory.** The directory that `<Wimp$ScrapDir>` names, where programs keep temporary files. See [riscos.files](riscos/03-files.md).

**SDK.** ROSLIN's toolchain, at `/roslin/sdk`, which contains the Mojo compiler, its standard library, the riscos package and the libraries a program links with. See [what you need](guide/01-getting-started.md#what-you-need).

**SIMD.** Single instruction, multiple data: a vector of numbers worked on together, and the Mojo type for one. See [SIMD](library/02-numbers-and-mathematics.md#simd).

**Span.** A view of values stored consecutively in memory, such as part of a list. See [Span](library/05-memory-and-pointers.md#span).

**Special method.** A method with a name of the form `__name__` that an operator or built-in function calls, such as `__add__` for `+`. See [special methods](language/07-structs-and-traits.md#special-methods).

**Sprite.** RISC OS's named bitmap image. See [riscos.sprites](riscos/06-sprites-and-fonts.md#riscossprites).

**StrongED.** A RISC OS text editor. On ROSLIN its Mojo mode builds and runs the program being edited. See [running it from StrongED](guide/01-getting-started.md#running-it-from-stronged).

**Struct.** A type a program defines, with fields and methods. See [structs](language/07-structs-and-traits.md).

**SWI.** A call to RISC OS, made by number. SWIs are the operating system's interface. Short for software interrupt. See [riscos.swi](riscos/02-swi.md) and [SWIs on ROSLIN](riscos/12-swis-on-roslin.md).

**System variable.** A named value that RISC OS keeps for every program, such as `Wimp$ScrapDir`. See [system variables](riscos/04-system.md#system-variables).

## T

**32-bit clean.** Describes a ROSLIN program linked so that all its addresses are below 2 GB and therefore fit in RISC OS's 32-bit words. See [registers, words and addresses](riscos/01-the-riscos-package.md#registers-words-and-addresses).

**Task.** A program running on the desktop, registered with the Wimp. See [Wimp tasks](guide/04-kinds-of-program.md#wimp-tasks).

**Task window.** A window in which commands run and their output appears, as in a terminal. See [where a program runs](guide/04-kinds-of-program.md#where-a-program-runs).

**Template.** A window's definition in a Templates file, loaded with Wimp_LoadTemplate. See [Window.from_template](riscos/07-desktop-applications.md#windowfrom_template).

**Territory.** RISC OS's settings for a country: date formats, time zone and the like. See [date_text](riscos/04-system.md#date_text).

**Throwback.** RISC OS's way for a compiler to send its errors to an editor, which lists them and goes to each. See [messages and throwback](guide/02-the-mojo-command.md#messages-and-throwback).

**Tk.** The window toolkit of Tcl, whose widgets the `tk` package provides to Mojo. On ROSLIN its windows are desktop windows and its menus are Wimp menus. See [Tk windows](riscos/13-tk.md).

**Trait.** A set of requirements that a struct can meet. See [traits](language/07-structs-and-traits.md#traits).

**Transfer.** Moving a value out of a variable with `^`. See [transfer](language/08-ownership-and-lifetimes.md#transfer).

## V

**VDU.** RISC OS's output drivers, which take a stream of codes for text and graphics, as BBC BASIC's statements send them. See [riscos.vdu](riscos/05-vdu-graphics.md).

## W

**Wimp.** The Window Manager, which provides RISC OS's desktop and its windows, icons and menus. See [desktop applications](riscos/07-desktop-applications.md).

**WimpApp.** The riscos package's trait for a desktop application's struct. See [WimpApp](riscos/07-desktop-applications.md#wimpapp).

**Window.** A rectangle on the desktop that belongs to a task, with a title bar and a work area. See [Window](riscos/07-desktop-applications.md#window).

**Work area.** The scrollable content of a window, whose coordinates start at its top left. See [coordinates](riscos/07-desktop-applications.md#coordinates).

**Worker.** A thread that runs jobs for a program, through the Worker SWIs. See [workers](riscos/10-workers-text-and-maths.md#workers).

## X

**X bit.** Bit 17 (&20000) of a SWI number. With it set, a SWI returns an error instead of stopping the program. ROSLIN clears it and lets `riscos.swi` decide. See [swi_x](riscos/02-swi.md#swi_x).
