# The *Mojo command

`*Mojo` compiles a Mojo source file into a program. It is one of ROSLIN's BoxTools commands, in `libriscos/boxtools.cpp`, and it runs !Code's own build. It passes the source to !Code's engine, which runs the same steps as !Code's Build. A program is therefore built in the same way whether !Code, StrongED or a command line requests it.

## Syntax

### *Mojo

```
*Mojo <source> [-o <program>]
```

| Parameter | Meaning |
|---|---|
| `<source>` | The Mojo source file. Only one source may be given, and the modules it imports are found beside it |
| `-o <program>` | The program to write. Without it, the program is named after the source |

The parameters may be given in either order. Any other word that starts with `-` is an error. A name may be a RISC OS name or a Linux path.

```
*Dir &.Documents.Samples.Examples.Mojo
*Mojo Hello/mojo
*Run Hello

*Mojo Scratch/mojo -o Test
```

`*Help Mojo` shows the syntax.

### The program's name

| Source | Program |
|---|---|
| `Hello/mojo`, the Linux file `Hello.mojo` | `Hello`, beside the source |
| `mojo.Hello`, in a directory called `mojo` | `Hello`, beside the `mojo` directory |
| Any other name | Given with `-o`. Without it, the command fails |

The directory may be called `mojo` in upper or lower case. A program that would be written over its source is refused.

### Messages and throwback

The compiler's messages appear as they are produced, in the task window where `*Mojo` was typed or in StrongED's task window. If the compile fails, the places the compiler reports are also sent to the desktop's editor by throwback. StrongED opens its throwback window, and clicking on an error moves to its line. A place in the copy that `*Mojo` made of a RISC OS-named source is reported as a place in the source itself.

If a program does not compile, `*Mojo` fails with an error, so an Obey file stops there. Escape in the task window stops the compile.

### Files used

| File | When |
|---|---|
| `<program>.mojo-src` | A directory holding a copy of the source, and of the other Mojo files beside it, when the source's Linux name does not end `.mojo`. It is removed afterwards |
| `<program>.o` | The compiled object, between the two steps of the build. It is removed afterwards |

The program's directory must therefore be writable.

### Errors

| Error | Cause |
|---|---|
| `Syntax: *Mojo <source> [-o <program>]` | No source was given |
| `Mojo: -o needs a value` | `-o` was the last word |
| `Mojo: <word> is not an option` | A word that starts with `-` and is not `-o` |
| `Mojo: one source (<word>?)` | Two sources were given |
| `Mojo: <source> is not there` | The source is not a file |
| `Mojo: the source is not mojo.<name> or <name>/mojo: give -o <program>` | No program name can be made from the source's name |
| `Mojo: the program would be written over its source` | The program's name is the source's |
| `Mojo: !Code builds Mojo programs, and it has not been seen (Code$Dir is not set)` | The Filer has not seen !Code, whose engine does the build |
| `Mojo: the source could not be copied to <directory>` | The program's directory cannot be written |
| `Mojo: <source> did not compile` | The compiler's own messages, above the error, say what is wrong |
| `Escape` | Escape was pressed, and the compile stopped |

BOX's `*Mojo` has an option `--kernel` that makes a Worker kernel file. ROSLIN's has no such option, because ROSLIN cannot load application kernels.

## How a program is built

!Code's engine builds a Mojo program in two steps:

```mermaid
flowchart TD
    src["Source file Hello.mojo"] --> build["mojo build --emit object"]
    build --> obj["Object file Hello.o"]
    obj --> q{"imports riscos or demos?"}
    q -->|"yes"| rsp["clang with mojo-riscos.rsp"]
    q -->|"no"| rt["clang with mojo_rt.o"]
    rsp --> big["Static program with libriscos, about 11 MB"]
    rt --> small["Small static program"]
    big --> run["Run from a task window, !Code or the Filer"]
    small --> run
```


1. **Compile.** The SDK's `mojo` compiles the source to an object for the machine's own processor:

   ```
   mojo build --emit object --target-triple <cpu>-unknown-linux-musl <source> -o <program>.o
   ```

   `<cpu>` is `aarch64` or `x86_64`. A debug build adds `-O0 --debug-level=full`. A program on the riscos package also has six `--ignore-deprecated` options, for the pointer operations the package uses that this standard library has deprecated: `UnsafePointer`, `Pointer.__getitem__`, `Pointer.__setitem__`, `Pointer.__add__`, `Pointer.bitcast` and `StringLiteral.unsafe_ptr`. Their warnings concern the package, not the program.

2. **Link.** The SDK's `clang` links the object into a program:

   - A program that imports `riscos` or `demos`, or imports a module beside it that does (and so on), is linked with ROSLIN's libraries, using the link line in the SDK's `roslin/lib/mojo-riscos.rsp`. Such a program is about 11 MB.
   - Any other program is linked with the Mojo runtime alone, `mojo_rt.o`, from the SDK's `roslin/lib` or from `!Code.SDK.<cpu>`.

   ```
   clang --target=<cpu>-unknown-linux-musl --sysroot=<sdk> <program>.o @<sdk>/roslin/lib/mojo-riscos.rsp -o <program>
   ```

The link line `mojo-riscos.rsp` links statically, with these parts:

| Part | What it is |
|---|---|
| `mojo_main.o` | ROSLIN's `lowmem.c`, which provides the program's real `main`. It sets up a stack below 2 GB and then calls the program's `main`, so that the program is 32-bit clean |
| `libmojomods.a` | The RISC OS modules a program finds by SWI: ColourTrans, the Font Manager, OS_SpriteOp, Territory, Draw and JPEG, linked whole, because they register their SWIs when the program starts |
| `libmojoriscos.a` | The Mojo runtime, the SWI back end under `riscos.swi` (`mojo_os.c`, `mojo_swis.c`), and the shims of the generated modules |
| `libroslin.a` and the graphics libraries | libriscos, and the libraries it draws with: Skia, FreeType, PNG, zlib, JPEG |

The result is an ordinary static 64-bit Linux program, with no shared libraries.

### A program that calls Python

A program that imports `std.python`, or a module beside it that does, calls Python through `!Python3`:

```mojo
from std.python import Python


def main() raises:
    var math = Python.import_module("math")
    print(math.sqrt(2))
```

Mojo loads Python's library when the program runs, so the engine links such a program dynamically, on the C library's loader in `/roslin/lib`, with the SDK's `usr/bin/roslin-shared.cfg`. The program needs `!Python3` on the machine where it runs. It sees Python's own library and the packages that `*Pip` installed. The environment variable `MOJO_PYTHON` names another Python, such as a virtual environment's.

### The compiler's settings

`mojo` and `mojo-lsp-server` read their settings from `modular.cfg` in the directory that `MODULAR_HOME` names. For the SDK at `/roslin/sdk` that is `/roslin/sdk/etc/modular`. For an SDK elsewhere, !Code's engine writes one in `$TMPDIR/roslin-code-<pid>`. The settings name:

- `import_path`: the standard library, `<sdk>/usr/lib/mojo/lib/mojo`, and the riscos package, `<sdk>/roslin/mojo`, so a program imports both with no `-I`;
- `linker_driver`: the SDK's `clang`;
- crash reporting and telemetry, both turned off.

The compiler keeps a cache of compiled modules. Because the SDK cannot be written to, the cache is `$TMPDIR/roslin-mojo-cache`, shared by every engine that runs. The last engine to finish removes it.

### Exit status

`*Mojo` runs the engine as a command, `Engine-<cpu> --mojo SRC [-o PROG]`. Its exit status shows the result of the build:

| Status | Meaning |
|---|---|
| 0 | Every step succeeded |
| The step's own status | A step failed |
| 1 | The source could not be read, the steps could not be made, or a step could not be run |
| 2 | Bad arguments |
| 130 | A step ended on a signal, such as Escape |

The engine is found by `$ROSLIN_CODE_ENGINE`, or in `<Code$Dir>`, or else in `/roslin/Apps/!Code` or `/roslin/apps/!Code`.

## Running the program

The program is an ordinary Linux program that ROSLIN's command line runs by its name.

| Kind of program | Run it with |
|---|---|
| One that prints | `*Run Hello`, or its name, in a task window |
| A Wimp task | Its name, or `*WimpTask Hello`, or a double-click in the Filer |
| One that draws with `riscos.vdu` | In `!GraphTask`: `*Run <GraphTask$Dir> <program>`, with the program given by its Linux path; or from StrongED's Compile and run in GraphTask; or from !Code with Run set to GraphTask |

See [kinds of program](04-kinds-of-program.md).

## See also

- [!Code](03-code-ide.md)
- [Kinds of program](04-kinds-of-program.md)
- [Error messages](../appendix/01-error-messages.md)
