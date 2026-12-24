# Types and values

Every value in a Mojo program has a type, and the compiler knows every type before the program runs. This chapter describes the types that the language and its standard library provide for numbers, truth values, text, the absence of a value and groups of values. It also covers how one type is converted to another. The methods of each type are listed in the [library reference](../library/01-built-in-functions.md).

## Static typing

Mojo is statically typed. A variable holds values of one type for its whole life, and a function states the types of its arguments and its result. The compiler checks each use, and a mismatch is an error before the program runs:

```mojo
def main():
    var count: Int = 3
    count = "three"        # error: cannot implicitly convert 'StringLiteral["three"]' value to 'Int'
```

A variable's type may be omitted when it is given a value, because the compiler takes the type from the value. `var count = 3` makes `count` an `Int`. See [variables and constants](03-variables-and-constants.md).

## Value semantics

Types in Mojo are value types. Assigning a value to a new variable, or passing it to a function, gives the receiver its own value, not a shared reference to the first one. How that happens depends on the type:

- A small type such as `Int`, `Float64` or `Bool` is copied implicitly. Such types conform to the trait `ImplicitlyCopyable`.
- A type that owns memory, such as `String`, `List` or `Dict`, is not copied implicitly when it would be costly. The program copies it with `.copy()` or moves it with the transfer operator `^`. A `String` is an exception and copies implicitly.

```mojo
def main():
    var a: List[Int] = [1, 2]
    var b = a.copy()        # an independent copy
    var c = a^              # a is moved into c and cannot be used again
    b.append(3)
    print(len(b), len(c))   # 3 2
```

The [ownership and lifetimes](08-ownership-and-lifetimes.md) chapter describes copying, moving and destruction in full.

## Integers

`Int` is the integer type of the language. On ROSLIN it is 64 bits wide and signed, from `Int.MIN` (-9223372036854775808) to `Int.MAX` (9223372036854775807). A pointer is also 64 bits. Indexes, lengths and counts are `Int`.

This differs from BOX, where a Mojo program is a 32-bit ARM program and `Int` is 32 bits. A program written for BOX that relies on a 32-bit `Int` wrapping round behaves differently on ROSLIN. A RISC OS block's words stay 32 bits whatever `Int` is, and the riscos package reads and writes them as 32-bit values. See [registers and blocks](../riscos/01-the-riscos-package.md#registers-words-and-addresses).

The integer types of fixed width are these:

| Type | Bits | Signed | Range |
|---|---|---|---|
| `Int8` | 8 | yes | -128 to 127 |
| `UInt8`, also called `Byte` | 8 | no | 0 to 255 |
| `Int16` | 16 | yes | -32768 to 32767 |
| `UInt16` | 16 | no | 0 to 65535 |
| `Int32` | 32 | yes | -2147483648 to 2147483647 |
| `UInt32` | 32 | no | 0 to 4294967295 |
| `Int64` | 64 | yes | as `Int` |
| `UInt64` | 64 | no | 0 to 18446744073709551615 |
| `Int128`, `UInt128` | 128 | yes, no | |
| `Int256`, `UInt256` | 256 | yes, no | |
| `Int` | 64 on ROSLIN | yes | `Int.MIN` to `Int.MAX` |
| `UInt` | 64 on ROSLIN | no | 0 to `UInt.MAX` |

Each type has the constants `MIN` and `MAX`, for example `Int32.MAX`.

Integer arithmetic wraps round on overflow, in two's complement, as the processor's does. For example, adding 1 to an `Int8` holding 127 gives -128.

Division of integers needs care:

- `a // b` divides and rounds down, towards minus infinity, so `-7 // 2` is -4. `a % b` is the matching remainder, with the sign of `b`, so `-7 % 2` is 1.
- `a / b` between two integers gives an integer of the same type, rounded towards zero. Write `Float64(a) / Float64(b)` for a fractional result.
- An integer `//` or `%` by zero gives 0. It is not an error.

The generated SWI bindings of the riscos package take and return `Int32`, the width of a RISC OS register on BOX. The hand-written modules take and return `Int`. See [the generated modules](../riscos/11-generated-modules.md).

## Floating-point numbers

The floating-point types follow IEEE 754:

| Type | Bits | Notes |
|---|---|---|
| `Float64` | 64 | Double precision. The type of a floating-point literal by default |
| `Float32` | 32 | Single precision |
| `Float16` | 16 | Half precision |
| `BFloat16` | 16 | The "brain" format: Float32's range with less precision |
| `Float8_e4m3fn`, `Float8_e4m3fnuz`, `Float8_e5m2`, `Float8_e5m2fnuz`, `Float8_e8m0fnu` | 8 | Formats for machine learning |

`print` and `String()` write a `Float64` in full, as the shortest decimal that reads back as the same number. For example, `print(1.0 / 3.0)` writes `0.3333333333333333`. To write a number to a fixed number of decimal places, use [`riscos.text.fixed`](../riscos/10-workers-text-and-maths.md#fixed).

The mathematical functions (`sqrt`, `sin`, `exp` and the rest) are in the module `std.math`. See [numbers and mathematics](../library/02-numbers-and-mathematics.md).

## SIMD, DType and Scalar

Every numeric type above is a scalar case of one generic type, `SIMD[dtype, width]`. A `SIMD` value holds `width` numbers of the element type `dtype` and operates on them all at once, which the processor's vector unit does in one instruction. `Scalar[dtype]` is `SIMD[dtype, 1]`, and `Int` is `Scalar[DType.int]`.

`DType` names an element type. Its members are `DType.bool`, `DType.int`, `DType.uint`, `DType.int8` to `DType.int256`, `DType.uint8` to `DType.uint256`, `DType.float16`, `DType.bfloat16`, `DType.float32`, `DType.float64` and the 8-bit float formats.

```mojo
def main():
    var v = SIMD[DType.float32, 4](1.0, 2.0, 3.0, 4.0)
    var w = v * 2.0                  # every element doubled
    print(w, w.reduce_add())         # [2.0, 4.0, 6.0, 8.0] 20.0
```

The [SIMD section](../library/02-numbers-and-mathematics.md#simd) of the library reference lists the operations.

## Bool

`Bool` has two values, `True` and `False`. Comparisons return a `Bool`, and `if`, `while` and the operators `and`, `or` and `not` take one.

A value of another type can be used where a `Bool` is required when the type conforms to the trait `Boolable`. Numbers are true when they are not zero. A `String`, a `List`, a `Dict` or a `Set` is true when it is not empty. An `Optional` is true when it holds a value.

```mojo
def main():
    var name = String("")
    if not name:
        print("no name given")
```

`Int(True)` is 1 and `Int(False)` is 0.

## Strings

Mojo has several string types. All hold UTF-8 text.

| Type | What it is |
|---|---|
| `String` | A string the program owns and may change. It grows as text is added |
| `StringLiteral` | The type of a literal such as `"Hello"` while the program is compiled. It becomes a `String` or `StaticString` when used |
| `StaticString` | A string that lasts for the whole program, such as a literal. Struct and function parameters take this type |
| `StringSlice` | A view of part of another string, which it does not own. `strip`, `split` and similar methods return views |
| `Codepoint` | One Unicode character |

A string's length in bytes is `s.byte_length()`. The function `len` is not defined on strings, because a length in bytes, a length in characters and a length in what the reader sees are different numbers for UTF-8 text. Use `s.count_codepoints()` for the number of characters.

A view is converted to a `String` with `String(view)`. The [strings chapter](../library/03-strings.md) describes the methods.

RISC OS strings are different again, being bytes in memory terminated by a control character. The riscos package converts between the two. See [`get_string`](../riscos/02-swi.md#get_string) and [`copy_string`](../riscos/02-swi.md#copy_string).

## None and Optional

`None` is the only value of the type `NoneType`. A function that returns nothing returns `None`, and its return type may be written `-> None` or left out.

`Optional[T]` holds either a value of type `T` or nothing. It is used to show that a value may be missing:

```mojo
def find_even(xs: List[Int]) -> Optional[Int]:
    for x in xs:
        if x % 2 == 0:
            return x
    return None


def main():
    var xs: List[Int] = [3, 5, 8]
    var found = find_even(xs)
    if found:
        print("found", found.value())
```

See [`Optional`](../library/04-collections.md#optional) for its methods.

## Tuples

A tuple groups a fixed number of values, each with its own type. It is written in parentheses, and its type is `Tuple[T1, T2, ...]`:

```mojo
def min_max(xs: List[Int]) -> Tuple[Int, Int]:
    var lo = xs[0]
    var hi = xs[0]
    for x in xs:
        lo = min(lo, x)
        hi = max(hi, x)
    return (lo, hi)


def main():
    var xs: List[Int] = [4, 9, 1]
    var lo, hi = min_max(xs)
    var both = min_max(xs)
    print(lo, hi, both[0], both[1])
```

An element is read by its index in square brackets, which must be a literal. A tuple cannot be iterated with `for`. See [`Tuple`](../library/04-collections.md#tuple).

## Collections

The standard library provides `List`, `Dict`, `Set`, `Deque`, `Counter` and others. `List`, `Dict` and `Optional` are always available. `Set` and the others are imported from `std.collections`. See the [collections chapter](../library/04-collections.md).

## Literal types

A literal does not have a run-time type while the compiler reads it. An integer literal is an `IntLiteral`, a floating-point literal a `FloatLiteral` and a string literal a `StringLiteral`. These are compile-time types, which hold the exact value, and the compiler converts each to a run-time type where it is used.

| Literal | Becomes by default | Can also become |
|---|---|---|
| `IntLiteral`, such as `42` | `Int` | any integer or floating-point type |
| `FloatLiteral`, such as `2.5` | `Float64` | any floating-point type |
| `StringLiteral`, such as `"hi"` | `String` | `StaticString`, `StringSlice` |

The conversion happens where the context requires a type. For example, `var b: UInt8 = 200` makes 200 a `UInt8`. A literal that does not fit is an error before the program runs.

## Conversions

Mojo converts between types only where the target type allows it. Most conversions are explicit, and the program writes the target type's name as a function.

| Conversion | Written as | Notes |
|---|---|---|
| Between integer types | `Int32(x)`, `Int(x)`, `UInt8(x)` | Keeps the low bits when the target is narrower |
| Integer to floating point | `Float64(n)` | |
| Floating point to integer | `Int(f)` | Drops the fraction, towards zero |
| Number to string | `String(n)` | Decimal |
| String to integer | `Int(s)` or `atol(s, base)` | Raises an error if the text is not a number |
| String to floating point | `Float64(s)` or `atof(s)` | Raises an error if the text is not a number |
| Codepoint to string | `chr(n)` | |
| One-character string to codepoint | `ord(s)` | |
| Anything to Bool | `Bool(x)` | For a type that conforms to `Boolable` |

A struct can allow an implicit conversion by marking one of its constructors with `@implicit`. A value of the constructor's argument type is then accepted where the struct is expected. See [implicit conversion](07-structs-and-traits.md#implicit-conversion).

```mojo
def main() raises:
    var n = Int("42")
    var big = Int64(n) * 1000000000
    var f = Float64(n) / 8.0
    print(n, big, f, Int(f), String(n) + "!")
```

## See also

- [Variables and constants](03-variables-and-constants.md)
- [Numbers and mathematics](../library/02-numbers-and-mathematics.md)
- [Strings](../library/03-strings.md)
- [Collections](../library/04-collections.md)
- [Limits](../appendix/02-limits.md)
