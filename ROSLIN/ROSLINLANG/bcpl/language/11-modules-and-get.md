# Modules and GET

A program can be built from several files in two ways. `GET` includes another file's text, as if it were written in place. A library module is a file in the application's `lib` directory whose routines a program uses by name, with the module's name as a prefix. This chapter describes both.

## GET

### GET

```bcpl
GET "name"
```

`GET` reads the named file and adds its declarations to the program at that point. The included file may declare procedures, constants and globals, and may itself use `GET`. `GET` is a top-level declaration: write it at the top level of a file, outside any procedure. A `GET` inside a procedure is not carried out.

The compiler looks for the file in these places, in order, and uses the first that exists:

1. Beside the file that contains the `GET`, under the given name with each `.` replaced by `/`. So `GET "util.bcl"` looks for `util/bcl`, the RISC OS form of `util.bcl`.
2. Beside it, under the name followed by `/bcl`.
3. Beside it, under the name without its last `.` part, followed by `/bcl`.
4. Beside it, under the name without its last `.` part.
5. In the library directory, as the name followed by `.bcl`.
6. In the library directory, as the name without its last `.` part, followed by `.bcl`.
7. In the library directory, under the name unchanged.

"Beside it" means in the same RISC OS directory. A file with a file type, such as `util,a76`, is found from its plain name, `util`. So `GET "libhdr"`, `GET "libhdr.h"` and `GET "libhdr.bcl"` all find the library's `libhdr.bcl` when there is no `libhdr` beside the program.

```bcpl
GET "libhdr"                    // ENDSTREAMCH

LET START() BE $(
    LET c = RDCH()
    UNTIL c = ENDSTREAMCH DO $( WRCH(c); c := RDCH() $)
$)
```

#### Errors

- ``GET "name": not found beside it or in the library``, reported against the file that holds the `GET` with line 0.
- ``cannot be read``, reported against the file that was found.
- ``GET nesting is more than 32 deep (a GET that includes itself?)``.
- ``expected string literal after GET, got `...` ``.

A lexical or syntax error inside an included file is reported with that file's name and its own line number. A checking error is reported with the name of the program's own file but the line in the included file.

## Library modules

A library module is a BCPL file in the library directory, `<BCPL$Dir>.lib`, whose name ends `.bcl`. The part of the name before `.bcl` is the module's name, its stem. ROSLIN's library contains these modules.

| Module | Chapter |
|---|---|
| `riscos` | [The riscos module](../riscos/02-the-riscos-module.md) |
| `declaritive` | [Declaritive windows](../riscos/04-declaritive.md) |
| `gamepane` | [The game pane](../riscos/05-gamepane.md) |
| `gamepad` | [Game controllers](../riscos/05-gamepane.md#game-controllers) |
| `maths`, `geom` | [Library modules](../library/07-library-modules.md) |
| `libhdr` | [Library modules](../library/07-library-modules.md#libhdr) |

### How a module is linked

A program uses a module's routine by writing the module's name, an underscore and the routine's name: `riscos_time()`, `declaritive_init("Name")`, `maths_sq(5)`. No declaration is needed.

1. Before compiling, the compiler scans the text of the program's own file for each module's name followed by `_`. Files included by `GET` are not scanned, so a module that only an included file names is not linked, and its routines fail with `no such routine`. Name the module in the program's file too, if only in a comment. The name must not follow a letter, digit, underscore or dot, so `myriscos_time` does not count.
2. Each module that is named is read, and its own text is scanned in the same way, so a module can use another. `maths`, for example, uses `geom`.
3. Each module is compiled, and every top-level procedure in it is renamed `<stem>_<name>`. A module's procedures call each other by their plain names.
4. The modules are linked with the program into one.

A module can contain [classes](14-classes-and-objects.md#classes-in-several-files), whose names take the same prefix: the class `Animal` of the module `zoo` is `zoo_Animal` in the program.

The scan reads the raw text, so a module's name in a comment or a string, such as `// see riscos_time`, also links that module. That does no harm, because an unused module only adds a little compile time.

A module's `GLOBAL` and `MANIFEST` names are not renamed. They share one space with the program's names. A program that uses a module should not declare globals with the same names.

`libhdr` declares only a constant, which no prefix can reach. Include it with `GET "libhdr"`.

### Writing a module

A module is an ordinary BCPL file without `START`. To make one, put the file in `<BCPL$Dir>.lib` with a name that ends `.bcl`:

```bcpl
// lib/strings.bcl: a module called strings
LET same(a, b) = VALOF $(
    LET n = LEN(a)
    IF n ~= LEN(b) RESULTIS FALSE
    FOR i = 0 TO n - 1 DO IF a % i ~= b % i RESULTIS FALSE
    RESULTIS TRUE
$)
```

A program then calls `strings_same(x, y)`. A [bundle](../guide/04-running-programs.md#bundles) carries a copy of the whole library, so a bundle built from such a program works without the module being installed.

For code shared by your own programs, `GET` is often simpler. Keep the shared file beside the programs.

### Errors

An error in a module is reported with the module's path and line, in the same form as an error in the program. A name that no module or program defines is reported as `no such routine: name` at link time, as is a misspelt module routine.

## See also

- [Library modules](../library/07-library-modules.md)
- [Procedures and programs](06-procedures-and-programs.md#the-structure-of-a-program)
- [The application](../guide/01-the-application.md#the-library-directory)
