# Glossary

This glossary explains the terms that the manual uses, both those of Modula-2 and those of RISC OS and ROSLIN. Each entry links to the chapter that covers it.

## A

**ACHAR.** An 8-bit character type, as used in RISC OS strings and buffers. `CHAR` is 16 bits in this implementation. See [Character set](appendix/05-character-set.md).

**ADDRESS.** The type of a machine address, 64 bits on ROSLIN, compatible with every pointer type. See [Low-level programming](language/12-low-level.md#addresses).

**Application directory.** A RISC OS directory whose name starts with `!`, which the Filer shows as one icon and runs as one program. `!Modula2` is one. See [The Modula-2 application](guide/01-the-application.md).

## B

**BOX.** A sister system of ROSLIN that runs RISC OS on Linux. The same Modula-2 compiler runs there, with 32-bit SWI registers. See [Differences from the standards](appendix/03-differences.md#differences-from-modula-2-on-box).

**Bundle.** One executable file, of type &FE6, that contains the compiler, a program's source and the standard library, written by the IDE's Build for command. See [Run targets and bundles](guide/06-run-targets-and-bundles.md#bundles).

## C

**CARDINAL.** The type of unsigned whole numbers, 64 bits in this implementation. See [Types](language/03-types.md#cardinal).

**Channel.** The ISO library's connection to a source or destination of data, such as the terminal or a file. See [Channels and files](library/05-channels-and-files.md).

**Class.** A type whose values are references to objects with fields and methods. See [Classes](language/10-classes.md).

**Coroutine.** A procedure that runs with its own stack and passes control to other coroutines with `TRANSFER`. See [Coroutines](language/11-coroutines.md).

## D

**Declaritive.** ROSLIN's system for making desktop windows from a description in JSON, reached from Modula-2 through the module `Declaritive`. See [Declaritive windows](riscos/03-declaritive.md).

**Definition module.** The part of a module that declares what it exports, in a file of type &A7C or with the extension `def`. See [Modules](language/08-modules.md#definition).

**Designator.** The name of a variable or of part of one, such as `a[i].next^`. See [Expressions](language/05-expressions.md#designators).

## E

**Enumeration.** A type whose values are a list of names, such as `(red, green, blue)`. See [Types](language/03-types.md#enumerations).

**Error block.** The block that a RISC OS SWI returns on failure. It consists of a word containing the error number, followed by the error's text. See [SWIs](riscos/01-swis.md).

**Exception source.** A value of type `EXCEPTIONS.ExceptionSource` that identifies the module that raised an exception. See [Raising exceptions](language/09-exceptions.md#raising-exceptions).

**Exception.** An event that interrupts a program and passes control to a handler in an `EXCEPT` part. See [Exceptions and termination](language/09-exceptions.md).

**Exit status.** The number that a program returns to the command that ran it, which is 0 for success, and 1 or the value given to `HALT` otherwise. See [The Modula2 command](guide/02-the-modula2-command.md#exit-status).

## F

**File type.** A 12-bit number that RISC OS keeps with each file, written on ROSLIN as the suffix `,xxx` of the Linux name. Modula-2 programs have type &A7B and definition modules &A7C. See [The Modula-2 application](guide/01-the-application.md#file-types).

**Filer.** The RISC OS desktop's file manager, which shows directories as windows of icons and runs a file when you double-click it. See [The Modula-2 application](guide/01-the-application.md).

**Finalisation.** The `FINALLY` part of a module body, which runs when the program ends. See [Exceptions and termination](language/09-exceptions.md#finally).

## G

**Game pane.** A picture of 640 by 360 pixels in 256 colours for games, shown by `!GamePane` and drawn with the module `GamePane`. See [The game pane](riscos/04-gamepane.md).

**GraphTask.** The application `!GraphTask`, which gives a program its own screen and draws its VDU output in a window. See [VDU graphics](riscos/05-vdu-graphics.md).

## I

**IDE.** The integrated editor that `!Modula2` opens, which edits, runs and builds programs. See [The Modula-2 IDE](guide/04-the-ide.md).

**Implementation module.** The part of a module that contains its code and its initialisation. See [Modules](language/08-modules.md#implementation).

**ISO Modula-2.** The international standard for Modula-2, ISO/IEC 10514-1, which adds exceptions, finalisation, complex numbers and a library built on channels to the language of PIM. See [Differences from the standards](appendix/03-differences.md).

## J

**JIT.** Just-in-time compilation, in which the compiler generates machine code in memory and runs it immediately, without writing an executable file. See [The Modula2 command](guide/02-the-modula2-command.md#what-the-command-does).

## L

**Library.** The directory `!Modula2.lib`, which contains the definition and implementation modules of the standard library. See [The Modula-2 application](guide/01-the-application.md#what-the-application-holds).

**LLVM.** The code generator that the compiler uses to generate machine code. See [README](README.md#where-this-implementation-comes-from).

**Local module.** A module declared inside another module or a procedure, which controls the visibility of names with `IMPORT` and `EXPORT`. See [Modules](language/08-modules.md#local-modules).

## M

**MCJIT.** LLVM's machine-code JIT, which compiles a program's modules in memory. See [README](README.md#where-this-implementation-comes-from).

**Module.** The unit from which a program is built, which is either a program module or a definition module with an implementation module. See [Modules](language/08-modules.md).

## O

**Obey file.** A RISC OS file of commands that the command line runs one after another, like a shell script. The `!Boot` and `!Run` files of an application are Obey files. See [The Modula-2 application](guide/01-the-application.md).

**Opaque type.** A type declared by name only in a definition module, whose details are hidden in the implementation module. See [Types](language/03-types.md#opaque-types).

**Open array.** A parameter of type `ARRAY OF T`, which accepts an array of any length. See [Types](language/03-types.md#open-arrays).

## P

**Pervasive identifier.** A standard identifier, declared around every module, such as `INTEGER` or `NEW`. See [Standard identifiers](library/01-standard-identifiers.md).

**PIM.** Wirth's report on Modula-2 in his book "Programming in Modula-2", whose fourth edition this compiler follows together with the ISO standard. See [Differences from the standards](appendix/03-differences.md).

**Pragma.** A direction to the compiler written between `<*` and `*>`. See [Conditional compilation and pragmas](language/02-conditional-compilation.md#pragmas).

**Procedure type.** A type whose values are procedures with a given list of parameters, so that a procedure can be stored in a variable or passed as an argument. See [Types](language/03-types.md#procedure-types).

**Program module.** A module that contains a main program, starting with `MODULE Name;`. See [Modules](language/08-modules.md#module).

## Q

**Qualified identifier.** A name written with the module that exports it, such as `STextIO.WriteString`. See [Modules](language/08-modules.md#import).

## R

**RISC OS name.** A file name in RISC OS's form, with `.` between directories and `$` for the root. See [Files, names and system variables](riscos/02-files-and-system-variables.md#risc-os-names).

**ROSLIN.** The RISC OS desktop rebuilt as ordinary Linux programs, of which `!Modula2` is a part. See [README](README.md).

**Run target.** The place where a program shows its output: a command, GraphTask, the game pane or the desktop. See [Run targets and bundles](guide/06-run-targets-and-bundles.md).

## S

**Scope.** The part of a program in which a name can be used. See [Declarations and scope](language/04-declarations.md#scope).

**Search path.** The directories in which the compiler looks for imported modules, which are the program's own directory and then the library's. See [Source files and the search path](guide/03-source-files.md#the-search-path).

**Set type.** A type whose values are sets of the values of a small ordinal type, written `SET OF T`. See [Types](language/03-types.md#set-types).

**Subrange.** A type whose values are a contiguous part of another ordinal type, such as `[1..10]`. See [Types](language/03-types.md#subranges).

**SWI.** A software interrupt, which is a call into RISC OS with arguments and results in ten registers. See [SWIs](riscos/01-swis.md).

**System variable.** A named value that RISC OS keeps for all programs, such as `Modula2$Dir`. See [Files, names and system variables](riscos/02-files-and-system-variables.md#system-variables).

**SYSTEM.** The module, provided by the compiler, that provides low-level types and procedures. See [SYSTEM and COROUTINES](library/02-system-and-coroutines.md).

## T

**Task window.** A desktop window that contains a text-only command session. Double-clicking a Modula-2 program runs it in one. See [Running programs](guide/05-running-programs.md).

## U

**UCHAR.** A 16-bit character type with the same size and range as `CHAR`. A character literal with the suffix `U` has this type. See [Types](language/03-types.md#uchar).

## V

**VAR parameter.** A parameter that refers to the caller's variable itself, so that the procedure can change it. See [Procedures](language/07-procedures.md#parameters).

**Variant record.** A record type with a `CASE` part whose fields depend on the value of a tag. See [Types](language/03-types.md#record).

**VDU.** The stream of bytes that RISC OS's text and graphics output is sent as. It consists of characters, and control codes with parameters. See [VDU graphics](riscos/05-vdu-graphics.md).

## W

**Wimp.** The RISC OS window manager. A Wimp task is a program with a place on the desktop, which calls `Wimp_Poll` to take its turn. See [Declaritive windows](riscos/03-declaritive.md).

## X

**X form.** The form of a SWI that returns an error instead of raising it, used by `SWI.XCall`. See [SWIs](riscos/01-swis.md).
