# Glossary

This glossary explains the terms used in this manual. Each entry links to the chapter that covers it.

## A

**Application directory.** A directory whose name starts with `!`, which the desktop treats as one program. `!FasterBASIC` is one. See [the !FasterBASIC application](guide/01-the-application.md).

**Array.** A numbered set of values of one type under one name, created with `DIM`. See [arrays and matrices](language/06-arrays.md).

**AWAIT.** The operator that waits for a worker to finish and returns its result. See [workers](language/12-workers.md#await).

## B

**BLOCK.** A piece of memory that a program allocates with the `BLOCK` function, for SWIs to read and fill. See [BLOCK](riscos/01-sys.md#block).

**Bundle.** One executable file that contains the FasterBASIC compiler and a program's source, written by the IDE's Build for. See [bundles](guide/03-running-programs.md#bundles).

## C

**Class.** A kind of object, declared with `CLASS`, with fields, a constructor, a destructor and methods. See [classes and objects](language/09-classes.md).

**Compile-time error.** An error that the compiler finds before the program runs, which stops it from running. See [errors](language/11-errors.md#compile-time-errors).

**Constant.** A name for a fixed value, defined with `CONSTANT`. See [CONSTANT](language/02-types-and-variables.md#constant).

**Constructor.** The code of a class that runs when `NEW` creates an object. See [CONSTRUCTOR](language/09-classes.md#constructor).

## D

**Declaritive.** ROSLIN's module for windows declared as JSON text, which a program uses through SWIs. See [desktop windows with Declaritive](riscos/04-desktop.md).

**Double.** A 64-bit floating-point number, the default type of a variable without a suffix. See [types](language/02-types-and-variables.md#the-types).

## E

**Error number.** The number of a run-time error, returned by `ERR()`. See [run-time errors](language/11-errors.md#run-time-errors).

**Exit status.** The number a program returns when it ends, which is 0 for success. See [exit status](riscos/05-environment.md#exit-status).

## F

**Fault.** A memory access the program is not allowed to make, or an illegal instruction. It stops the program immediately and cannot be handled. See [faults](riscos/05-environment.md#faults).

**Field.** A named value inside a user-defined type or an object. See [user-defined types](language/08-user-defined-types.md#fields).

**File type.** A 12-bit number that RISC OS keeps for each file to show what it contains. FasterBASIC source files have type &A75. On ROSLIN it is a `,xxx` suffix of the Linux file name. See [the file type](guide/01-the-application.md#the-file-type).

**Function.** A named block of statements that returns a value, defined with `FUNCTION` and called in an expression. See [FUNCTION](language/05-procedures.md#function).

**Future.** The handle that `SPAWN` returns for a worker's result. See [SPAWN](language/12-workers.md#spawn).

## G

**Game pane.** The picture of `!GamePane`, in which each pixel is a palette entry, and on which FasterBASIC's graphics statements draw. See [run targets](guide/03-running-programs.md#run-targets).

**GraphTask.** The application `!GraphTask`, which gives a program a RISC OS screen in a desktop window and draws its VDU codes. See [running in GraphTask](guide/03-running-programs.md#running-in-graphtask).

## H

**Hashmap.** A table of values looked up by string keys. See [hashmaps](language/10-lists-and-hashmaps.md#hashmaps).

## I

**IDE.** The editor that `!FasterBASIC` starts, which edits, runs and builds programs. See [the IDE](guide/02-the-ide.md).

**Inheritance.** The way a class declared with `EXTENDS` takes on the fields and methods of its parent class. See [inheritance](language/09-classes.md#inheritance).

**Integer.** A whole number. In FasterBASIC every integer type is held in 64 bits. See [types](language/02-types-and-variables.md#the-types).

## L

**Label.** A name followed by a colon that marks a place for `GOTO` and `GOSUB`. See [labels](language/01-lexical-structure.md#labels).

**libriscos.** ROSLIN's RISC OS library. It runs inside the program's process and answers the SWIs that the program calls. See [SWIs and memory](riscos/01-sys.md).

**List.** An ordered collection that grows and shrinks, created with `LIST(...)`. See [lists](language/10-lists-and-hashmaps.md#lists).

**Little-endian.** The byte order in which the least significant byte of a word is stored first, at the lowest address. `PEEKW` and `POKEW` use it. See [PEEKW](riscos/01-sys.md#peekw).

**LLVM.** The compiler library that turns FasterBASIC programs into machine code. See [how a run proceeds](guide/03-running-programs.md#how-a-run-proceeds).

## M

**Marshalled value.** A packed, self-contained copy of an array or of a user-defined type value, created with `MARSHALL` so that it can be passed to a worker. See [MARSHALL](language/12-workers.md#marshall).

**Matrix.** A one- or two-dimensional array that the `MAT` statement treats as a whole. See [MAT](language/06-arrays.md#mat).

**Message.** A copy of a value that a worker and the program send each other with `SEND` and receive with `RECEIVE`. See [messages](language/12-workers.md#messages).

**Method.** A procedure or function that belongs to a class. See [METHOD](language/09-classes.md#method).

## O

**Obey file.** A RISC OS file of * commands, run one after another. `!Boot` and `!Run` are Obey files. See [what !Boot sets](guide/01-the-application.md#what-boot-sets).

**Object.** A value of a class, created with `NEW` and held by reference. See [classes and objects](language/09-classes.md).

**Optimisation level.** How much work LLVM does to make the program's machine code faster, from `-O0` to `-O3`. The level also decides how array subscripts are checked. See [the optimisation levels](guide/01-the-application.md#the-optimisation-levels).

**OS unit.** RISC OS's unit of screen distance for graphics. A 640 by 480 pixel screen is 1280 by 960 OS units. See [how each target draws](riscos/03-graphics.md#how-each-target-draws).

## P

**Palette entry.** One of the 256 colour numbers of the graphics screen, each with a colour that `PALETTE` can set. See [colours](riscos/03-graphics.md#colours).

**Procedure.** A named block of statements that is called and returns no value, defined with `SUB`. See [SUB](language/05-procedures.md#sub).

**Pseudo-terminal.** A Linux device that acts as a terminal for a program. The IDE runs programs on one, so that it can show their output and pass them keys. See [running a program](guide/02-the-ide.md#running-a-program).

## R

**Reference.** A value that refers to an object, list or hashmap held elsewhere. Copying a reference does not copy the thing it refers to. See [references](language/09-classes.md#references).

**Register.** One of the processor's numbered value holders, R0 to R7 for a SWI. `SYS` puts its arguments in registers and reads its results from them. See [how SYS works](riscos/01-sys.md#how-sys-works).

**ROSLIN.** A desktop inspired by RISC OS, made of ordinary Linux programs, on which this FasterBASIC runs. See [the ROSLIN environment](riscos/05-environment.md).

**Run target.** Where a program's graphics are drawn: the command target, GraphTask, the game pane or a Wimp task. See [run targets](guide/03-running-programs.md#run-targets).

**Run-time error.** An error that happens while the program runs, with an error number. See [run-time errors](language/11-errors.md#run-time-errors).

## S

**Scope.** The part of a program that can use a variable. See [scope](language/02-types-and-variables.md#scope).

**SHARED.** The statement that lets a procedure use global variables. See [SHARED](language/02-types-and-variables.md#shared).

**Slice.** A part of a string written with `TO` in brackets after the string's name, such as `s$(2 TO 3)`. See [slices](language/07-strings.md#slices).

**Spec.** The JSON text that describes a Declaritive window and its controls. See [writing a spec](riscos/04-desktop.md#writing-a-spec).

**Star command.** A RISC OS command, such as `*FasterBASIC` or `*Set`, run by the command line interpreter. A program runs one with `SHELL`. See [running commands](riscos/02-files-and-commands.md#running-commands).

**SWI.** A software interrupt: a numbered call to RISC OS that receives and returns values in registers. FasterBASIC calls SWIs with `SYS`. See [SWIs and memory](riscos/01-sys.md).

**System variable.** A named value kept by RISC OS, such as `Sys$Time`. See [system variables](riscos/02-files-and-commands.md#system-variables).

## T

**Task window.** A desktop window that acts as a text terminal for a command. A FasterBASIC source opened from the Filer runs in one, and what it draws appears there too. See [task windows](guide/03-running-programs.md#task-windows).

**Type suffix.** A character at the end of a variable's name that determines its type, such as `$` for a string. See [type suffixes](language/02-types-and-variables.md#type-suffixes).

## U

**User-defined type.** A value made of named fields, declared with `TYPE`. See [user-defined types](language/08-user-defined-types.md).

## V

**VDU codes.** The stream of bytes that makes up RISC OS's text and graphics output: printable characters, and control codes from 0 to 31 that move the cursor, change colours and draw. See [how each target draws](riscos/03-graphics.md#how-each-target-draws).

## W

**Whole-array expression.** An assignment that names arrays with empty brackets, such as `c() = a() + b()`, and acts on every element. See [whole-array expressions](language/06-arrays.md#whole-array-expressions).

**Wimp.** The RISC OS window manager, which desktop programs call to create windows and to receive events. See [desktop windows with Declaritive](riscos/04-desktop.md).

**Worker.** A function that runs on its own thread, started with `SPAWN`. See [workers](language/12-workers.md).

## X

**X form.** The form of a SWI's name that starts with `X`, such as `XOS_File`. An error from it sets the V flag and returns instead of stopping the program. See [SWI errors](riscos/01-sys.md#swi-errors).
