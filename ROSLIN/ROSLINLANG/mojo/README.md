# Mojo

Mojo is a compiled programming language whose syntax follows Python's. It has static types, structs and traits, values with a single owner, and compile-time parameters, and it compiles to native code through LLVM. This manual describes Mojo as ROSLIN provides it: the language, its standard library, the riscos package through which a Mojo program reaches RISC OS's calls and the desktop, and the tools that build and run Mojo programs.

ROSLIN is a desktop inspired by RISC OS, made of ordinary Linux programs. On ROSLIN a Mojo program is an ordinary 64-bit Linux process, on AArch64 or x86-64, which reaches the desktop through ROSLIN's library, libriscos. It can print in a task window, draw as BBC BASIC draws in a GraphTask window, or be a desktop application with windows, menus and an icon on the icon bar.

## Where this implementation comes from

The compiler is our fork of Modular's Mojo compiler, `Mojo 1.1.0.dev0`, one binary for each processor, with its standard library precompiled by the same binary. ROSLIN's SDK includes it at `/roslin/sdk/usr/lib/mojo`, checked against pinned SHA-256 sums. Mojo is Modular's, under the Apache License 2.0 with LLVM exceptions, and our fork keeps that licence.

The riscos package has four modules that are specific to ROSLIN. `riscos.swi` answers SWIs through `apps/mojo/mojo_os.c` and `mojo_swis.c`, `riscos.declaritive` calls ROSLIN's Declaritive library directly, `riscos.gamepane` draws in the game pane, and `riscos.gamepad` reads game controllers. Programs are built by !Code's engine, whether !Code, the `*Mojo` command or StrongED requests the build.

This version of Mojo differs in places from what most published Mojo material describes. The [differences](appendix/03-differences.md) appendix lists them.

## A first program

```mojo
from riscos import system


def greet(name: String) -> String:
    return "Hello, " + name + "!"


def main():
    print(greet("ROSLIN"))
    print("The time is", system.date_text("%24:%MI"))
    for i in range(1, 4):
        print(i, "squared is", i * i)
```

Save it as `Hello/mojo` (the Linux file `Hello.mojo`), open it in !Code and press Ctrl-F5. Alternatively, type `*Mojo Hello/mojo` in a task window and then `*Hello`. See [getting started](guide/01-getting-started.md).

## How this manual is arranged

### Using Mojo

How to write, build and run Mojo programs on ROSLIN.

- [Getting started](guide/01-getting-started.md): what you need, source files, a first program three ways, the examples.
- [The *Mojo command](guide/02-the-mojo-command.md): the command, its errors, and how a program is built and linked.
- [!Code](guide/03-code-ide.md): the IDE's colouring, language server, building, running, packaging and debugging.
- [Kinds of program](guide/04-kinds-of-program.md): commands, VDU programs and Wimp tasks; where each runs; making an application.
- [Tutorial](guide/05-tutorial.md): one program, built up from a calculation to an application on the icon bar.

### Language reference

The Mojo language, complete.

- [Lexical structure](language/01-lexical-structure.md): source files, indentation, comments, names, reserved words, literals.
- [Types and values](language/02-types-and-values.md): integers, floating point, SIMD, `Bool`, strings, `None`, tuples, conversions.
- [Variables and constants](language/03-variables-and-constants.md): `var`, `let`, `comptime`, scope.
- [Expressions and operators](language/04-expressions-and-operators.md): every operator, with its precedence.
- [Statements](language/05-statements.md): assignment, `if`, `while`, `for`, `with`, `assert` and the rest.
- [Functions](language/06-functions.md): `def`, argument conventions, defaults, variadic arguments, closures, decorators, `main`.
- [Structs and traits](language/07-structs-and-traits.md): fields, methods, constructors, lifecycle methods, special methods, traits.
- [Ownership and lifetimes](language/08-ownership-and-lifetimes.md): copying, moving, destruction, origins, and memory passed to RISC OS.
- [Errors and error handling](language/09-errors.md): `Error`, `raises`, `raise`, `try`, and RISC OS errors.
- [Modules and packages](language/10-modules-and-packages.md): `import`, packages, where modules are found, the prelude.
- [Compile-time programming](language/11-compile-time-programming.md): parameters, `comptime if`, `comptime for`, `comptime assert`.

### Library reference

The standard library.

- [Built-in functions](library/01-built-in-functions.md): `print`, `input`, `open`, `len`, `range`, `sort` and the rest of the prelude.
- [Numbers and mathematics](library/02-numbers-and-mathematics.md): the numeric types, SIMD, `std.math`, `std.bit`.
- [Strings](library/03-strings.md): `String`, `StringSlice`, `Codepoint`, formatting.
- [Collections](library/04-collections.md): `List`, `Dict`, `Set`, `Optional`, `Tuple`, `Deque`, `Counter` and others.
- [Memory and pointers](library/05-memory-and-pointers.md): `Pointer`, allocation, `Span`, `external_call`.
- [System, time and files](library/06-system-and-files.md): `std.sys`, `std.os`, `std.pathlib`, `std.time`, `std.random`, `std.testing`.
- [Standard traits](library/07-traits.md): `Copyable`, `Writable`, `Comparable`, `Iterator` and the others.

### RISC OS and ROSLIN

The riscos package, and how a program reaches RISC OS on ROSLIN.

- [The riscos package](riscos/01-the-riscos-package.md): its modules, how a call reaches ROSLIN, registers and addresses, errors.
- [riscos.swi](riscos/02-swi.md): any SWI, registers, buffers, memory and strings.
- [riscos.files](riscos/03-files.md): files and directories by RISC OS names.
- [riscos.system](riscos/04-system.md): `*` commands, system variables, the time, the keyboard.
- [riscos.vdu](riscos/05-vdu-graphics.md): BBC BASIC's graphics.
- [Sprites and fonts](riscos/06-sprites-and-fonts.md): `riscos.sprites` and `riscos.fonts`.
- [Desktop applications](riscos/07-desktop-applications.md): `riscos.desktop`, windows, icons, menus and the poll loop.
- [riscos.declaritive](riscos/08-declaritive.md): windows described in JSON.
- [The wimp module](riscos/09-the-wimp-module.md): the Window Manager at its lowest level.
- [Workers, text and maths](riscos/10-workers-text-and-maths.md): `riscos.workers`, `riscos.text`, `riscos.maths`.
- [The generated modules](riscos/11-generated-modules.md): every generated SWI binding, `riscos.clib` and `demos`.
- [SWIs on ROSLIN](riscos/12-swis-on-roslin.md): every SWI a Mojo program can call, and how it behaves.
- [Tk windows](riscos/13-tk.md): the `tk` package, Tk's widgets, callbacks, menus and dialogues.
- [The game pane](riscos/14-gamepane.md): `riscos.gamepane`, drawing on `!GamePane`'s canvas, its keys and its sound, and `riscos.gamepad`, game controllers.

### Appendices

- [Error messages](appendix/01-error-messages.md)
- [Limits](appendix/02-limits.md)
- [Differences](appendix/03-differences.md), from earlier Mojo and from Python
- [Keyword table](appendix/04-keyword-table.md)
- [Character set](appendix/05-character-set.md)

The [glossary](glossary.md) explains the terms of Mojo, RISC OS and ROSLIN that the manual uses.
