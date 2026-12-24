# Modules and packages

A Mojo program may be split across several files. Each file is a module, and a directory of modules with an `__init__.mojo` file is a package. This chapter describes how modules and packages are written, how `import` finds them, and which packages a ROSLIN program can import.

## Modules

A module is one `.mojo` file. Its name is the file's name without `.mojo`, so `helper.mojo` is the module `helper`. A module contains functions, structs, traits, `comptime` constants and imports. It cannot contain variables. See [no global variables](03-variables-and-constants.md#no-global-variables).

A program is the module that has a `main` function, and the modules it imports. Only that one module needs `main`.

```mojo
# geometry.mojo
comptime PI = 3.141592653589793


def circle_area(r: Float64) -> Float64:
    return PI * r * r
```

```
# main.mojo
from geometry import circle_area


def main():
    print(circle_area(2.0))
```

## import

### import

```
import module
import module as name
import package.module
from module import name1, name2
from module import name as other
from module import (name1,
                    name2)
from module import *
from . import module
from .module import name
```

`import` makes a module's names available.

| Form | Effect |
|---|---|
| `import m` | Names in `m` are used as `m.name` |
| `import m as x` | The same, through the shorter name `x` |
| `import p.m` | A module in a package, used as `p.m.name` |
| `from m import a, b` | `a` and `b` are used without a prefix |
| `from m import a as c` | `a` is used as `c` |
| `from m import (a, b)` | A list of names in parentheses, which may run over several lines |
| `from m import *` | Every public name of `m` is used without a prefix |
| `from . import m` | Inside a package: the module `m` of the same package |
| `from .m import a` | Inside a package: a name from a module of the same package |

These rules apply to `import`:

- An import is written at the top of a module, or at the top of a function's body. An import inside a nested block of a function causes the error `'import' statements must be at module or function scope`.
- Using a name without importing it causes the error `use of unknown declaration`. For a standard library type that is not imported by default, the error names the module to import it from, for example `did you mean to import it from 'std.collections'? Add 'from std.collections import Set'`.
- A module that cannot be found causes the error `unable to locate module 'name'`.

```mojo
from std.math import sqrt, sin, cos
from std.collections import Set
import std.time as time


def main():
    var s: Set[Int] = {1, 2, 3}
    var t0 = time.perf_counter_ns()
    print(sqrt(2.0), sin(0.0), cos(0.0), len(s))
    print(time.perf_counter_ns() - t0, "ns")
```

See also: [Packages](#packages), [Where modules are found](#where-modules-are-found), [The prelude](#the-prelude).

## Packages

A package is a directory that contains a file called `__init__.mojo`, and the modules and sub-packages of the package. Its name is the directory's name.

```
geo/
    __init__.mojo
    shapes.mojo
    units.mojo
```

`__init__.mojo` runs no code. It is a module like any other, whose names are the package's own. It usually contains the package's docstring and imports that make the most useful names available directly from the package:

```
"""geo: shapes and their measurements."""
from .shapes import area, perimeter
```

With that, `from geo import area` works as well as `from geo.shapes import area`.

The riscos package is built this way. Its `__init__.mojo` imports each generated SWI module, so `from riscos import os, wimp` works. The hand-written modules are imported by their full names: `from riscos import files`, `from riscos.desktop import Desktop`.

## Where modules are found

When a program imports a module, the compiler looks for it in these places, in order:

1. The directory the compiler is run in, and the source's own directory. A program's own modules are kept beside it.
2. Each directory given to the compiler with `-I`.
3. The directories in the `import_path` of the compiler's settings file, `modular.cfg`.

```mermaid
flowchart TD
    imp["from riscos import files"] --> d1{"Beside the source?"}
    d1 -->|"found"| use["The module is compiled into the program"]
    d1 -->|"not found"| d2{"In a -I directory?"}
    d2 -->|"found"| use
    d2 -->|"not found"| d3{"In the import_path of modular.cfg?"}
    d3 -->|"found"| use
    d3 -->|"not found"| err["Compile error: unable to locate module"]
```

On ROSLIN the settings file names the standard library and the riscos packages, so a program imports both with no `-I`:

| Settings file | `import_path` |
|---|---|
| The SDK's, `/roslin/sdk/etc/modular/modular.cfg` | `/roslin/sdk/usr/lib/mojo/lib/mojo` (the standard library) and `/roslin/sdk/roslin/mojo` (the riscos and demos packages) |
| One that [!Code's engine](../guide/03-code-ide.md) writes for another SDK | The SDK's `usr/lib/mojo/lib/mojo`, and its `roslin/mojo` when that contains `riscos` |

[`*Mojo`](../guide/02-the-mojo-command.md) builds a source named the RISC OS way (`mojo.Name`, or a file typed Mojo without `.mojo`) from a copy, in a directory `<program>.mojo-src`. It copies the other Mojo files of the source's directory there too, so that the program's imports of its own modules still work.

## The packages a ROSLIN program can import

| Package | What it is | Imported as |
|---|---|---|
| `std` | Mojo's standard library, precompiled as `std.mojoc` | `from std.math import sqrt`. Its core is imported into every module by default: see [the prelude](#the-prelude) |
| `riscos` | The RISC OS package: SWI bindings and a library over them | `from riscos import files`. See [the riscos package](../riscos/01-the-riscos-package.md) |
| `demos` | A small package of console output helpers | `from demos.vdu import puts`. See [demos](../riscos/11-generated-modules.md#demos) |
| The program's own | Modules and packages beside the source | By their names |

The standard library is reached only through `std.`, so `from math import sqrt` causes the error `unable to locate module 'math'`. Write `from std.math import sqrt`.

A program that imports `riscos` or `demos`, or imports a module beside it that does, is linked with ROSLIN's libraries. Any other program is linked with the Mojo runtime alone. See [how a program is built](../guide/02-the-mojo-command.md#how-a-program-is-built).

There is no `riscos.gamepane` module on ROSLIN.

The standard library's `std.python` module calls Python. It loads `!Python3`'s interpreter when the program runs, so a program that imports it is linked dynamically, by the SDK. Every other Mojo program is linked statically.

## The prelude

The standard library's prelude is imported into every module automatically. The prelude contains the names most programs need:

- Types: `Int`, `UInt`, the fixed-width integers, `Float16`, `Float32`, `Float64`, `BFloat16`, `Bool`, `Byte`, `SIMD`, `Scalar`, `DType`, `String`, `StringSlice`, `StaticString`, `StringLiteral`, `Codepoint`, `List`, `Dict`, `Optional`, `Tuple`, `Span`, `Error`, `NoneType`, `Pointer`, `UnsafePointer`, `OpaquePointer`, `FileHandle` and `Slice`.
- Functions: `print`, `input`, `open`, `len`, `range`, `abs`, `min`, `max`, `pow`, `round`, `divmod`, `all`, `any`, `sort`, `partition`, `swap`, `enumerate`, `zip`, `map`, `iter`, `next`, `reversed`, `hash`, `repr`, `chr`, `ord`, `ascii`, `atol`, `atof`, `bin`, `hex`, `oct`, `index`, `rebind`, `alloc`, `debug_assert` and `breakpoint`.
- Traits: `AnyType`, `Copyable`, `ImplicitlyCopyable`, `Movable`, `Deinitable`, `Defaultable`, `Writable`, `Writer`, `Equatable`, `Comparable`, `Hashable`, `Sized`, `Boolable`, `Intable`, `Floatable`, `Indexer`, `Iterable` and `Iterator`.
- Origins: `MutAnyOrigin`, `ImmutAnyOrigin`, `MutUntrackedOrigin`, `ImmUntrackedOrigin` and the others.

The [built-in functions](../library/01-built-in-functions.md) chapter describes each function.

## Visibility

Every name declared at the top of a module can be imported by another module. There is no keyword to hide one. By convention, a name that starts with an underscore is private to its module and should not be imported.

## See also

- [The riscos package](../riscos/01-the-riscos-package.md)
- [The *Mojo command](../guide/02-the-mojo-command.md)
- [Built-in functions](../library/01-built-in-functions.md)
