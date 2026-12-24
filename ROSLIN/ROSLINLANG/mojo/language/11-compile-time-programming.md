# Compile-time programming

Mojo lets a program compute some things while it is compiled rather than while it runs. A function or struct can take compile-time parameters, a block can be chosen or repeated by the compiler, and a condition can be checked before the program is built. This chapter describes these features. The word `comptime` marks most of them.

## Parameters

### Parameters

```
def name[param: Type, ...](arguments) -> Type:
struct Name[param: Type, ...](Traits):
```

Square brackets after a name declare compile-time parameters. A parameter's value must be known when the program is compiled: a literal, a `comptime` constant, a type, or another parameter. Arguments, in parentheses, are run-time values.

A parameter may be a value, such as an `Int` or a `DType`, or a type, constrained by a trait.

```mojo
def repeat[count: Int](s: String) -> String:
    var out = String()
    comptime for _ in range(count):
        out += s
    return out


def larger[T: Comparable & Copyable](a: T, b: T) -> T:
    return a.copy() if a > b else b.copy()


def main():
    print(repeat[3]("ab"))            # ababab
    print(larger(3, 7), larger[Float64](2.5, 1.5))
```

The compiler generates a separate copy of the function for each set of parameters it is used with. A parameter has no run-time cost.

See also: [comptime](03-variables-and-constants.md#comptime), [Using a trait](07-structs-and-traits.md#using-a-trait).

### Inferred parameters

When a parameter can be worked out from the arguments, the caller need not supply it, so `larger(3, 7)` infers `T` as `Int`. A parameter list may put `//` after the parameters that are always inferred, so that callers cannot pass them by position. The standard library's `hex` is declared `def hex[T: Intable, //](value: T, ...)`.

### Parameters with defaults and keywords

A parameter may have a default value, and may be passed by name. For example, `def f[width: Int = 8]()` is called as `f()` or `f[width=16]()`.

### Variadic parameters

`*Ts: Trait` declares any number of type parameters, a parameter pack. A function's arguments may then have one type each, as `print` does: `def print[*Ts: Writable](*values: *Ts, ...)`. A struct's `Tuple[*Ts]` is built the same way.

## comptime

### comptime if

```
comptime if condition:
    block
elif condition:
    block
else:
    block
```

The compiler evaluates the condition and compiles only the chosen block. The others are not compiled at all, so they may use names or calls that exist only on another platform. The condition must be known at compile time.

The standard library uses this to choose code for each operating system and processor:

```mojo
from std.sys import CompilationTarget


def platform() -> String:
    comptime if CompilationTarget.is_linux():
        return "Linux"
    elif CompilationTarget.is_macos():
        return "macOS"
    else:
        return "other"


def main():
    print(platform())
```

A ROSLIN program is always compiled for Linux, on an x86-64 or an AArch64 processor.

### comptime for

```
comptime for name in range(...):
    block
```

The compiler repeats the block once for each value, with `name` a compile-time constant in each copy. The loop is unrolled, so there is no loop at run time. The range must be known at compile time.

```mojo
def main():
    comptime for bit in range(4):
        print("bit", bit, "is", 1 << bit)
```

### comptime assert

```
comptime assert condition, message
```

Checks a condition while compiling. If it is false, compilation stops with the message. Use it to state an assumption the code relies on.

```mojo
from std.sys import size_of


def main():
    comptime assert size_of[Int]() == 8, "this program needs a 64-bit Int"
    print("Int is", size_of[Int]() * 8, "bits")
```

The older spellings `@parameter if`, `@parameter for` and `__comptime_assert` produce warnings that name the new forms.

### comptime constants

See [comptime](03-variables-and-constants.md#comptime) for constants. Inside a struct, `comptime NAME = value` declares a constant of the struct, read as `Name.NAME`. Inside a trait, `comptime NAME: Type` declares a constant that each conforming struct must supply:

```mojo
trait Named:
    comptime kind: StaticString

    def name(self) -> String: ...


struct Dog(Named):
    comptime kind: StaticString = "dog"

    def __init__(out self):
        pass

    def name(self) -> String:
        return "Rex"


def main():
    print(Dog.kind, Dog().name())
```

## Conditional conformance

A method of a generic struct may be available only for some parameters. The standard library writes this with a `where` clause after the signature: `List.__eq__` is declared `... -> Bool where conforms_to(Self.T, Equatable)`, so two lists can be compared only when their elements can. A program meets such clauses as errors when it calls a method its types do not allow. A `where` clause inside a parameter list is not supported.

## Compile-time queries

The standard library's `std.sys` module answers questions about the target while compiling:

| Function | Returns |
|---|---|
| `size_of[T]()` | The size of a type in bytes |
| `align_of[T]()` | Its alignment in bytes |
| `bit_width_of[T]()` | Its width in bits |
| `simd_width_of[dtype]()` | How many elements of a type the processor's vector unit holds |
| `is_64bit()`, from `std.sys.info` | Whether pointers are 64 bits: true on ROSLIN |
| `is_little_endian()`, `is_big_endian()` | The byte order: little-endian on ROSLIN |
| `CompilationTarget.is_linux()`, `is_macos()`, `is_windows()` | The operating system |
| `CompilationTarget.is_x86()`, `has_neon()`, `has_avx2()` and the rest | The processor and its features |

`num_logical_cores()` and `num_physical_cores()` are also in `std.sys`, but they are run-time calls.

## See also

- [Functions](06-functions.md)
- [Generic structs](07-structs-and-traits.md#generic-structs)
- [System, time and files](../library/06-system-and-files.md)
