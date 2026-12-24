# Glossary

This glossary explains the terms that this manual uses. Each entry links to the chapter that covers the term. The entries are in alphabetical order, ignoring a leading `!`, `*` or `&`.

## A

**Abstract class.** A class that exists to be extended, and has no objects itself. See [ABSTRACT](language/14-classes-and-objects.md#abstract).

**Address.** A word that holds the location of a byte in memory. On ROSLIN an address is a full 64-bit Linux address. Vectors, strings and lists are addresses. See [values and types](language/02-values-and-types.md#addresses).

**AND chain.** A `LET` that declares several procedures joined by `AND`. See [procedures and programs](language/06-procedures-and-programs.md#the-and-chain).

**Annotation.** An `AS Type` after a variable or parameter that tells the compiler what kind of value it holds. See [AS annotations](language/02-values-and-types.md#as-annotations).

**Application directory.** A RISC OS directory whose name starts with `!`, which the desktop shows as one program. `!BCPL` is one. See [the !BCPL application](guide/01-the-application.md).

## B

**BCPL.** A small systems programming language with one data type, the word. This manual describes the dialect that ROSLIN provides. See [the home page](README.md).

**Base class.** The class that another class extends, and whose fields and methods it has. See [EXTENDS](language/14-classes-and-objects.md#extends).

**Block.** Statements grouped in `$( $)` or `{ }`, which count as one statement and open a scope for names. See [statements](language/05-statements.md#blocks).

**BOX.** A sister project of ROSLIN that runs RISC OS, translated to C, as one Linux process. ROSLIN's BCPL compiler, library and examples come from BOX. See [differences](appendix/03-differences.md#from-bcpl-in-box).

**Brace block.** A block written in `{ }`, which frees the memory of its own vectors at its closing brace. See [vectors and memory](language/07-vectors-and-memory.md#brace-blocks).

**Bundle.** One executable file, of type &FE6, that contains the BCPL compiler, a program and the library. The IDE's Build for command creates it. See [running programs](guide/04-running-programs.md#bundles).

## C

**Cell.** One link of a list, consisting of a value and the address of the next cell, 16 bytes in all. See [lists](language/09-lists.md#the-layout-of-a-list).

**Character constant.** A character in single quotes, such as `'A'`, whose value is the character's code. See [lexical elements](language/01-lexical-elements.md#character-constants).

**Class.** A description of a kind of object, with its fields and its methods. See [classes and objects](language/14-classes-and-objects.md).

**Constructor.** The method `CREATE`, which `NEW` calls for a new object. See [CREATE](language/14-classes-and-objects.md#create).

**Console.** The task window or IDE pane in which a program's text appears and where it reads its input. Streams 1 and 2 are the console. See [input and streams](library/02-input-and-streams.md#streams).

## D

**Declaritive.** ROSLIN's widget library, in which a program describes a window as JSON. The `declaritive` module gives BCPL programs access to it. See [Declaritive windows](riscos/04-declaritive.md).

**Destructor.** The method `RELEASE`, which is called when an object is freed. See [RELEASE](language/14-classes-and-objects.md#release).

## E

**Error block.** RISC OS's form of an error: a 32-bit number followed by text that ends with a zero byte. `XSYS` returns its address. See [SWI calls](riscos/01-swi-calls.md#error-blocks).

**Escape.** The key, and the condition it raises, that stops a running program. In the IDE, Escape ends the program. See [running programs](guide/04-running-programs.md#stopping-a-program).

**Exit status.** The number from 0 to 255 with which a program ends, read by whatever ran it. See [the *BCPL command](guide/02-the-bcpl-command.md#exit-status).

## F

**Fault.** An access to memory that a program does not own, or an instruction that the processor refuses. The compiler catches it and ends the program. See [running programs](guide/04-running-programs.md#faults).

**Field.** A value that each object of a class has. See [DECL](language/14-classes-and-objects.md#decl).

**File type.** RISC OS's 12-bit number for the kind of a file, such as &A76 for BCPL source. ROSLIN stores it as a `,xxx` suffix on the Linux name. See [files and names](riscos/03-files-and-names.md#file-types).

**Float.** A 64-bit IEEE double, held in a word. See [values and types](language/02-values-and-types.md#floating-point-numbers).

**Function.** A procedure whose body is an expression, declared with `LET name(params) = expression`. See [procedures and programs](language/06-procedures-and-programs.md#functions).

## G

**Game pane.** `!GamePane`'s picture of 640 by 360 pixels, each a colour number, drawn sixty times a second. See [the game pane](riscos/05-gamepane.md).

**Global.** A variable declared with `GLOBAL`, which every procedure can use and which keeps its value for the whole run. See [declarations](language/03-declarations.md#global).

**GraphTask.** The ROSLIN application that runs a program and draws its VDU codes as graphics in a window. See [graphics and sound](riscos/06-graphics-and-sound.md#vdu-graphics-in-graphtask).

## H

**Heap.** The memory from which `GETVEC`, lists and strings made at run time are allocated. A heap block lives until it is freed or the program ends. See [vectors and memory](language/07-vectors-and-memory.md#where-memory-comes-from).

**Hint.** The compiler's note of what kind of value an expression holds, which decides between integer and float instructions. See [values and types](language/02-values-and-types.md#how-the-compiler-infers-kinds).

## I

**IDE.** The integrated development environment: the editor that runs a program with F5 and shows its output. See [the IDE](guide/03-the-ide.md).

**INKEY number.** A negative number that names one key of the keyboard, as BBC BASIC's `INKEY` uses it, such as -99 for Space. See [the game pane](riscos/05-gamepane.md#gamepane_key).

## J

**JIT.** Just-in-time compilation, which generates machine code in memory just before it runs. The compiler uses LLVM's MCJIT for this. See [running programs](guide/04-running-programs.md#the-stages-of-a-run).

## L

**Lane.** One of the small numbers inside a pack, read with `p.|k|`. See [packs](language/10-packs.md#lane-access).

**Latin-1.** The character set ISO 8859-1, RISC OS's alphabet, in which every character is one byte. See [the character set](appendix/05-character-set.md).

**libriscos.** ROSLIN's library of RISC OS calls, which handles the SWIs that a BCPL program makes. See [SWI calls](riscos/01-swi-calls.md).

**Library module.** A BCPL file in `<BCPL$Dir>.lib` whose routines a program calls with the module's name as a prefix, such as `riscos_time`. See [modules and GET](language/11-modules-and-get.md#library-modules).

**List.** A chain of cells, each holding a value and the next cell's address. The empty list is 0. See [lists](language/09-lists.md).

**LLVM.** The compiler framework that turns the program into machine code. ROSLIN's BCPL uses LLVM 22. See [the home page](README.md#where-this-bcpl-comes-from).

## M

**Manifest constant.** A name declared with `MANIFEST`, replaced by its value wherever it appears. See [declarations](language/03-declarations.md#manifest).

**MCJIT.** LLVM's engine that compiles a program to machine code in memory and runs it. See [running programs](guide/04-running-programs.md#the-stages-of-a-run).

**Method.** A routine or function that belongs to a class and is called for an object. See [classes and objects](language/14-classes-and-objects.md#routine-and-function).

## N

**Nil.** The value 0 where an object is expected. See [nil](language/14-classes-and-objects.md#nil).

**Null word.** `?`, the value 0 used to mean "nothing yet". See [values and types](language/02-values-and-types.md#the-null-word).

## O

**Object.** Some data together with the methods of its class, created by `NEW`. See [NEW](language/14-classes-and-objects.md#new).

**OS unit.** RISC OS's unit of screen coordinates, with y counting upwards. In GraphTask a pixel is two OS units. See [graphics and sound](riscos/06-graphics-and-sound.md#vdu-graphics-in-graphtask).

**Override.** To declare a method that a base class already has, so that it is used instead for objects of the new class. See [EXTENDS](language/14-classes-and-objects.md#extends).

## P

**Pack.** A value that holds several small numbers, its lanes, such as a `PAIR` of two 32-bit integers. See [packs](language/10-packs.md).

**Parameter.** A local variable of a procedure that receives one argument of a call. See [procedures and programs](language/06-procedures-and-programs.md#parameters).

**Procedure.** A function or a routine. See [procedures and programs](language/06-procedures-and-programs.md).

## R

**Register.** One of the ten values R0 to R9 that a SWI takes and returns. A BCPL program holds them in a vector, `VEC 9`. See [SWI calls](riscos/01-swi-calls.md#registers).

**RISC OS name.** A file name written in the RISC OS style, with dots between directories, such as `RAM::RamDisc0.$.Hello`. See [files and names](riscos/03-files-and-names.md).

**Routine.** A procedure whose body is a statement, declared with `LET name(params) BE statement`. See [procedures and programs](language/06-procedures-and-programs.md#routines).

**Run target.** Where a program shows its output: a command window, GraphTask, the game pane or its own windows. See [running programs](guide/04-running-programs.md#run-targets).

## S

**Scope.** The part of a program in which a name is known. See [declarations](language/03-declarations.md#scope).

**Section brackets.** `$(` and `$)`, which enclose a block. See [lexical elements](language/01-lexical-elements.md#section-brackets).

**START.** The procedure that every program has, which is called when the program runs. See [procedures and programs](language/06-procedures-and-programs.md#start).

**Stream.** A numbered source of input or destination of output: the keyboard, the screen or a file. See [input and streams](library/02-input-and-streams.md).

**String.** The address of a sequence of bytes that ends with a zero byte, with a hidden header that holds the length. See [strings and characters](language/08-strings-and-characters.md).

**SWI.** A RISC OS system call, named and numbered, such as `OS_Write0`, &02. See [SWI calls](riscos/01-swi-calls.md).

**System variable.** A named string that RISC OS keeps for all programs, such as `Wimp$ScrapDir`. See [files and names](riscos/03-files-and-names.md#system-variables).

## T

**Task window.** A desktop window that acts as a text terminal for one program. A double-clicked BCPL file runs in one. See [running programs](guide/04-running-programs.md#task-windows).

## V

**VALOF.** The construct that turns a statement into an expression, whose value is set by `RESULTIS`. See [expressions and operators](language/04-expressions.md#valof).

**VDU.** RISC OS's stream of text and graphics codes. In GraphTask the codes draw graphics. See [graphics and sound](riscos/06-graphics-and-sound.md).

**Vector.** A row of words in memory, reached through its address with `!`. See [vectors and memory](language/07-vectors-and-memory.md).

## W

**Wimp task.** A desktop program with its own windows. A BCPL program becomes one by calling `declaritive_init`. See [Declaritive windows](riscos/04-declaritive.md).

**Word.** The only kind of storage in BCPL. It is 64 bits, read as an integer, float, address or character as the operators require. See [values and types](language/02-values-and-types.md#the-word).

## X

**X form.** The form of a SWI that returns an error instead of stopping the program. `XSYS` and `XSYSN` use it. See [SWI calls](riscos/01-swi-calls.md#xsys).
