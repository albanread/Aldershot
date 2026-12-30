# Glossary

This glossary explains the terms that this manual uses, for Lua and for RISC OS and ROSLIN. Each entry links to the chapter that covers the term. The entries are in alphabetical order, ignoring a leading `!`, `*` or `&`.

## A

**Alias.** A `*` command defined as text in the system variable `Alias$Name`. `!LuaJIT` defines `*LuaJIT` this way, and `Alias$@RunType_18C` is the command that runs a Lua file when it is double-clicked. See [the application](guide/01-the-application.md#what-boot-sets-up).

**Application directory.** A directory whose name starts with `!`, which the desktop shows as one icon and runs when it is double-clicked. It contains a `!Boot` file, a `!Run` file, icons and the program. `!LuaJIT` is an example. See [the application](guide/01-the-application.md#the-application-directory).

**arg.** The global table that holds a script's command line. `arg[0]` is the script, and `arg[1]` onwards are its arguments. See [running programs](guide/02-running-programs.md#the-arg-table).

## B

**Bitwise operator.** An operator that works on the bits of 32-bit integers: `&`, `|`, `~`, `<<`, `>>` and `~>>`. See [operators](language/05-operators.md#bitwise-operators).

**Block.** In Lua, a list of statements that forms a unit of scope, such as the body of a loop. In the `riscos` library, a block of memory made by `riscos.dim`. See [statements](language/06-statements.md#blocks-and-chunks) and [riscos.dim](riscos/01-the-riscos-library.md#riscosdim).

**!Boot.** The Obey file of an application directory that the Filer runs when it first sees the application. In `!LuaJIT` it sets `LuaJIT$Dir`, the `*LuaJIT` command and the Lua file type. See [the application](guide/01-the-application.md#what-boot-sets-up).

**BOX.** ROSLIN's sister project, from which the `riscos` library, the game pane and Declaritive come. See [the riscos library](riscos/01-the-riscos-library.md).

**Bytecode.** The compact form into which LuaJIT itself translates source code before it runs it. `!LuaJIT`, which is built on NewLua, has none. Its `string.dump` returns a function in a form of NewLua's own, which `load` accepts. See [string.dump](library/02-string.md#stringdump).

## C

**cdata.** The type of C data made by the FFI library, including 64-bit integers such as `1LL`. See [types and values](language/02-types-and-values.md#cdata).

**Chunk.** A unit of Lua code that is compiled as a whole: a file, a string given to `load`, or a line at the prompt. See [lexical structure](language/01-lexical-structure.md).

**Closure.** A function together with the local variables of the enclosing functions that it uses. See [variables and scope](language/03-variables-and-scope.md#upvalues-and-closures).

**!Code.** ROSLIN's development environment, which edits, runs and debugs Lua files. See [editing and debugging](guide/04-editing-and-debugging.md).

**Coroutine.** A function that can suspend itself and be resumed later, keeping its place. Its type is `thread`. See [coroutines](language/10-coroutines.md).

## D

**Declaritive.** ROSLIN's component that builds desktop windows from a description, a tree of nodes. The `declaritive` module makes it available to Lua. See [Declaritive windows](riscos/04-declaritive.md).

## E

**Environment.** The table in which a function looks up its global variables, normally the global table. See [variables and scope](language/03-variables-and-scope.md#environments).

**Escape.** The key that interrupts a program in a task window. It stops a running Lua script immediately, and also ends the interactive prompt. See [running programs](guide/02-running-programs.md#escape).

## F

**FFI.** The foreign function interface, LuaJIT's library for C types and C data. See [the ffi library](library/13-ffi.md).

**File type.** RISC OS's 12-bit number for the kind of a file, written in hexadecimal with `&`. Lua files are &18C. On ROSLIN the type is kept as a `,xxx` suffix on the Linux name. See [files and path names](riscos/03-files-and-paths.md#file-types).

**Filer.** The desktop program that shows directories and files in windows, and runs files when they are double-clicked.

## G

**Game pane.** A 640 by 360 picture for games, shown by `!GamePane`, with a palette of 256 colours, text, scenes and sound. See [the game pane](riscos/05-gamepane.md).

**Global table.** The table `_G` that holds the global variables. See [variables and scope](language/03-variables-and-scope.md#the-global-table).

**GraphTask.** The application `!GraphTask`, which gives a program a RISC OS screen in a desktop window and draws its VDU output. See [GraphTask and VDU output](riscos/06-graphtask-and-vdu.md).

## H

**HostFS.** The filing system through which ROSLIN shows Linux directories. `HostFS::Home.$` is the home directory. See [files and path names](riscos/03-files-and-paths.md#the-two-kinds-of-name).

## I

**INKEY number.** A negative number that names one key, as BBC BASIC's `INKEY` uses it. `pane:key` takes one. See [the game pane](riscos/05-gamepane.md#panekey).

## J

**JIT compiler.** The just-in-time compiler that turns busy parts of a program into machine code while it runs. In `!LuaJIT` it is NewLua's, and it is present on ARM and on Intel machines. See [the jit library](library/12-jit.md).

## L

**libriscos.** The library inside every ROSLIN program that provides the RISC OS calls, including the SWIs that `riscos.sys` makes. See [SWI calls](riscos/02-swi-calls.md#how-a-call-works-on-roslin).

**LuaJIT.** Mike Pall's implementation of Lua: Lua 5.1 with extensions, its own virtual machine and a JIT compiler. `!LuaJIT` runs its language on [NewLua](#n). See [the home page](README.md).

## M

**Metamethod.** A function in a metatable, under a name such as `__index` or `__add`, that Lua calls for an operation. See [metatables](language/08-metatables.md#the-metamethods).

**Metatable.** A table that changes the behaviour of another value through its metamethods. See [metatables](language/08-metatables.md).

**Module.** Lua code loaded by name with `require`, usually returning a table of functions. See [modules](language/11-modules.md).

## N

**NewLua.** ROSLIN's own Lua compiler, on which `!LuaJIT` is built. It accepts LuaJIT 2.1's language and libraries. See [the home page](README.md#where-this-implementation-comes-from) and [the jit library](library/12-jit.md#the-compiler-on-roslin).

## O

**Obey file.** A RISC OS file of type &FEB that contains `*` commands, one per line. `!Boot` and `!Run` are Obey files. See [the application](guide/01-the-application.md).

**OS unit.** RISC OS's unit of screen distance, half a pixel in the usual modes. Graphics coordinates are given in OS units. See [GraphTask and VDU output](riscos/06-graphtask-and-vdu.md#starting-a-program-in-graphtask).

## P

**Path variable.** A system variable `Name$Path` that holds a list of directories, used in names written `Name:file`. See [files and path names](riscos/03-files-and-paths.md#the-two-kinds-of-name).

**Prompt.** The interactive mode of `*LuaJIT`, which runs each line typed and prints its value. It is also called a REPL. See [the prompt](guide/03-the-prompt.md).

## R

**Registers.** The values R0 to R9 through which a SWI takes its arguments and returns its results. `riscos.sys` passes and returns R0 to R7. See [riscos.sys](riscos/01-the-riscos-library.md#riscossys).

**REPL.** Read, evaluate, print loop: the [prompt](guide/03-the-prompt.md).

**RiscLua.** A Lua for RISC OS, from which the `riscos` library comes. See [differences](appendix/03-differences.md#compared-with-risclua).

**RISC OS.** The operating system of Acorn computers and their successors, whose desktop ROSLIN rebuilds.

**RISC OS name.** A file name in RISC OS form, with `.` between its parts, such as `HostFS::Home.$.Documents.Notes`. See [files and path names](riscos/03-files-and-paths.md).

**RMA.** The relocatable module area, RISC OS's shared block of memory. `OS_Module` 6 claims memory from it. See [SWI calls](riscos/02-swi-calls.md#os_module).

**ROSLIN.** A desktop inspired by RISC OS, made of ordinary Linux programs, on which this Lua runs.

## S

**Sequence.** A table whose positive keys are exactly 1 to some `n`, used as a list. See [the length operator](language/05-operators.md#length-operator).

**Soft keyword.** A word that is a keyword only where its statement can begin: `goto`, `continue` and `const`. See [lexical structure](language/01-lexical-structure.md#keywords).

**String buffer.** A growable area of bytes for building strings and serialising values. See [string buffers](library/14-string-buffer.md).

**SWI.** Software interrupt, a RISC OS system call. It has a name, such as `OS_WriteC`, and a number. See [SWI calls](riscos/02-swi-calls.md).

**System variable.** A named value that RISC OS keeps for all programs, such as `LuaJIT$Dir`. On ROSLIN, `wimpd` keeps them. See [files and path names](riscos/03-files-and-paths.md#system-variables).

## T

**Tail call.** A call in the form `return f(args)`, which replaces the calling function on the stack. See [functions](language/07-functions.md#tail-calls).

**Task window.** A desktop window that acts as a terminal, with a `*` prompt at which commands are typed. See [running programs](guide/02-running-programs.md#running-a-program-in-a-task-window).

**Tk.** The window toolkit of Tcl, whose widgets the `tk` module makes available to Lua. On ROSLIN its windows are desktop windows and its menus are Wimp menus. See [Tk windows](riscos/07-tk.md).

**Trace.** A path through a program that LuaJIT's own compiler records and compiles to machine code. NewLua compiles functions and loops instead, and makes no traces. See [the jit library](library/12-jit.md#the-compiler-on-roslin).

## U

**Upvalue.** A local variable of an enclosing function that an inner function uses. See [variables and scope](language/03-variables-and-scope.md#upvalues-and-closures).

**Userdata.** A block of memory owned by C code, such as a file handle or a `riscos.dim` block. See [types and values](language/02-types-and-values.md#userdata).

## V

**Vararg.** The extra arguments of a function, written `...`. See [functions](language/07-functions.md#variable-arguments).

**VDU.** RISC OS's text and graphics output stream, and the codes in it, which `OS_WriteC` writes. See [GraphTask and VDU output](riscos/06-graphtask-and-vdu.md#vdu-codes).

## W

**Weak table.** A table whose keys or values do not keep objects alive. See [metatables](language/08-metatables.md#weak-tables).

**Wimp.** The RISC OS window manager. On ROSLIN, `wimpd` takes its place. See [SWI calls](riscos/02-swi-calls.md).

**wimpd.** ROSLIN's window server, which keeps the windows, tasks and system variables of the desktop. See [SWI calls](riscos/02-swi-calls.md#how-a-call-works-on-roslin).
