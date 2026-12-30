# Getting started

This chapter shows what you need to write and run a Mojo program on ROSLIN, and takes you from an empty file to a running program in each of the three ways ROSLIN offers: the !Code IDE, the `*Mojo` command, and StrongED's Mojo mode.

## What you need

Mojo programs are compiled, not interpreted. ROSLIN's SDK contains the compiler and everything needed to build a program:

| In the SDK, `/roslin/sdk` | What it is |
|---|---|
| `usr/bin/mojo` | The Mojo compiler, for the machine's own processor |
| `usr/lib/mojo` | The compiler's own files, and `std.mojoc`, the standard library, precompiled |
| `usr/bin/mojo-lsp-server` | Mojo's language server, which !Code uses for completion and errors as you type |
| `etc/modular/modular.cfg` | The compiler's settings: where the standard library and the riscos package are |
| `roslin/mojo` | The riscos and demos packages, as source |
| `roslin/lib` | The Mojo runtime (`mojo_rt.o`), and the link line and libraries for a program on the riscos package (`mojo-riscos.rsp`) |
| `examples` | `hello.mojo`, `twice.mojo`, `picture.mojo` and `tkhello.mojo` |

The SDK is found at `/roslin/sdk`, or at the place named by the system variable `ROSLIN$SDK` or the environment variable `ROSLIN_SDK`. !Code also has its own small SDK directory, containing the Mojo runtime, for a machine without an SDK. However, a program that imports the riscos package needs the full SDK.

!Code's engine performs the builds, so the Filer must have seen !Code (its `!Boot` sets `Code$Dir`) before `*Mojo` will work. !Code is in the Editors folder of Apps.

## Mojo source files

A Mojo source file is a text file whose Linux name ends `.mojo`. The Filer shows it as `Name/mojo`, with the file type &A6E, `Mojo`. Double-clicking one opens it in !Code.

A source may also be called `mojo.Name`, inside a directory called `mojo`, as C sources are called `c.Name`. It may also be a file of type &A6E without the extension. `*Mojo` and !Code build such a file from a copy with the right name.

## Your first program

Every program has a function called `main`. Create a file `Hello/mojo` (in Linux terms `Hello.mojo`) containing this text:

```mojo
def main():
    print("Hello from Mojo")
    for i in range(1, 6):
        print(i, "squared is", i * i)
```

### Running it from !Code

1. Double-click `Hello/mojo`. It opens in !Code, coloured as Mojo.
2. Press Ctrl-F5.
3. !Code saves the file, compiles it and links it into a program called `Hello` beside the source, then runs it in a task window. The output appears in the Output tab.

If the program has an error, the compiler's messages appear in the Output tab, the line is marked, and F8 moves to each error in turn.

### Running it from the command line

1. Open a task window: press Ctrl-F12.
2. Select the directory: `*Dir &.Documents` (or wherever the file is).
3. Compile it: `*Mojo Hello/mojo`. The program `Hello` is written beside the source.
4. Run it: `*Hello`, or `*Run Hello`.

`*Mojo` accepts `-o <program>` to name the program. See [the *Mojo command](02-the-mojo-command.md).

### Running it from StrongED

StrongED's Mojo mode has two entries on its Mojo menu:

- **Compile** saves the file and compiles it with `*Mojo`.
- **Compile and run in GraphTask** saves the file, compiles it to a scrap program with `*Mojo`, and runs it in a `!GraphTask` window, which gives it its own screen, whatever the program imports. The scrap program is removed when the program ends or its window is closed.

F1 on a word in Mojo mode looks it up in ROSLIN's Mojo manual first, then in the other manuals.

## What a program can do

A Mojo program on ROSLIN is an ordinary 64-bit Linux program, and reaches the desktop through ROSLIN's libraries. It can:

- print text, which a task window shows: `print`;
- read and write files, by Linux paths with the standard library or by RISC OS names with [`riscos.files`](../riscos/03-files.md);
- draw as BBC BASIC does, in a `!GraphTask` window: [`riscos.vdu`](../riscos/05-vdu-graphics.md);
- be a desktop application, with windows, menus and an icon bar icon: [`riscos.desktop`](../riscos/07-desktop-applications.md) or [`riscos.declaritive`](../riscos/08-declaritive.md);
- call any SWI that ROSLIN answers: [`riscos.swi`](../riscos/02-swi.md).

[Kinds of program](04-kinds-of-program.md) describes each kind and where it runs.

## The examples

ROSLIN comes with example programs in `&.Documents.Samples.Examples.Mojo`:

| Example | What it shows |
|---|---|
| `Hello` | Output through the riscos package's `os.write0` and `demos.vdu` |
| `Survey` | Generated SWI bindings: the time since the machine started, the screen's size, and a timed loop |
| `Window` | A small Wimp program with `riscos.wimp`, which shows one window until it is closed |
| `Mandel` | The Mandelbrot set in a window. Select zooms in and Adjust zooms out |
| `Viewer` | A text viewer on the icon bar, with `riscos.desktop` and `riscos.files`. Drop a text file on it, and save with a save box |
| `Shapes` | Graphics as BBC BASIC draws them, with `riscos.vdu`, in a GraphTask window |
| `Workers` | The Mandelbrot set on every core with `riscos.workers`, in a desktop window |
| `PrimeKernel`, `Primes` | A Worker kernel written in Mojo, and a program that uses it. Application kernels cannot be made or loaded on ROSLIN, so these two show the source only |

Some of them are also applications in Apps. `!Window`, `!Shapes`, `!Mandel` and `!Workers` are in its Examples folder, with `!MojoControls` and `!MojoLinks`, which show Declaritive's controls. `!SysInfo`, a Declaritive program that shows the machine's state, is in Tools.

## No interactive prompt

Mojo's compiler has a read-evaluate-print loop on some systems, but ROSLIN does not provide one, so every Mojo program is compiled and then run. Ctrl-F5 in !Code makes the cycle of editing and running quick. For an interactive language on ROSLIN, use BBC BASIC, Lua or Python.

## See also

- [The *Mojo command](02-the-mojo-command.md)
- [!Code](03-code-ide.md)
- [Tutorial](05-tutorial.md)
- [The language reference](../language/01-lexical-structure.md)
