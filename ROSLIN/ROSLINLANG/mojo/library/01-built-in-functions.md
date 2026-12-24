# Built-in functions

These functions are part of the standard library's prelude, which every module imports automatically. A program can use them without an `import`. The types of the prelude, such as `Int`, `String` and `List`, have their own chapters: [numbers](02-numbers-and-mathematics.md), [strings](03-strings.md) and [collections](04-collections.md).

The signatures below are simplified. They leave out the compile-time parameters that the compiler infers, and show the common forms of overloaded functions.

## Output and input

### print

```
print(*values, sep=" ", end="\n", flush=False, file=stdout)
```

Writes values as text to the program's standard output, separated by `sep` and followed by `end`. Any value of a type that conforms to `Writable` can be printed: numbers, strings, lists, tuples, `Optional`, and structs that conform to `Writable`.

| Argument | Default | Meaning |
|---|---|---|
| `values` | none | The values to write |
| `sep` | `" "` | Written between values |
| `end` | `"\n"` | Written after the last value |
| `flush` | `False` | Whether to flush the output immediately |
| `file` | `stdout` | Where to write: `stdout` or `stderr` from `std.sys` |

On ROSLIN a program's standard output is the task window it runs in, or the Output tab of [!Code](../guide/03-code-ide.md). A program that is not a Wimp task and draws with [riscos.vdu](../riscos/05-vdu-graphics.md) also writes its VDU codes to standard output, so `print` and VDU output are mixed in one stream.

```mojo
def main():
    print("Hello")
    print(1, 2.5, True, "four")
    print("a", "b", "c", sep=", ", end="!\n")
    for i in range(3):
        print(i, end=" ")
    print()
```

See also: [input](#input), [riscos.vdu.write](../riscos/05-vdu-graphics.md#write).

### input

```
input(prompt: String = "") raises -> String
```

Writes the prompt, then reads one line from standard input and returns it without its line end. It raises an error at the end of the input.

In a task window the user types the line. In !Code's Output tab a program's standard input is `/dev/null`, so `input` raises an error immediately. Run a program that reads input in a task window instead.

```mojo
def main() raises:
    var name = input("What is your name? ")
    print("Hello,", name)
```

See also: [print](#print), [riscos.system.get_key](../riscos/04-system.md#get_key).

### open

```
open(path, mode: StringSlice) raises -> FileHandle
```

Opens a file by its Linux path and returns a [`FileHandle`](06-system-and-files.md#filehandle). The mode is `"r"` to read, `"w"` to write (the file is emptied or created), `"a"` to append, or `"rw"` to read and write. It raises an error if the file cannot be opened.

`open` takes a Linux path, such as `/tmp/notes.txt` or `/roslin/Home/Documents/Notes`. For a RISC OS name, such as `<Choices$Write>.MyApp`, use [riscos.files](../riscos/03-files.md), which translates the name.

```mojo
def main() raises:
    var f = open("/tmp/greeting.txt", "w")
    f.write("Hello from Mojo\n")
    f.close()
    var g = open("/tmp/greeting.txt", "r")
    print(g.read())
    g.close()
```

See also: [FileHandle](06-system-and-files.md#filehandle), [riscos.files.load_text](../riscos/03-files.md#load_text).

## Sizes, ranges and iteration

### len

```
len(value) -> Int
```

The number of elements of a value whose type conforms to `Sized`: a `List`, `Dict`, `Set`, `Tuple`, `Span`, `Deque`, a variadic argument list, and the riscos package's `Directory`.

`len` is not defined on strings. `len(s)` is an error, whose message explains that a string's length could mean bytes, characters or what the reader sees. Use `s.byte_length()` or `s.count_codepoints()`.

```mojo
def main():
    var xs: List[Int] = [1, 2, 3]
    print(len(xs))       # 3
```

See also: [String.byte_length](03-strings.md#lengths).

### range

```
range(end)
range(start, end)
range(start, end, step)
```

Returns the integers from `start` (0 if omitted) up to but not including `end`, in steps of `step` (1 if omitted). A negative step counts down, and the range then stops above `end`. The arguments are `Int` or another integer type.

```mojo
def main():
    for i in range(5):
        print(i, end=" ")          # 0 1 2 3 4
    print()
    for i in range(10, 0, -3):
        print(i, end=" ")          # 10 7 4 1
    print()
```

See also: [for](../language/05-statements.md#for), [reversed](#reversed).

### enumerate

```
enumerate(iterable, *, start: Int = 0)
```

Returns pairs of an index and an element, for use in a `for` loop with two names. The index counts from `start`.

```mojo
def main():
    var names: List[String] = ["Edit", "Draw", "Paint"]
    for i, name in enumerate(names, start=1):
        print(i, name)
```

See also: [zip](#zip).

### zip

```
zip(iterable1, iterable2, ...)
```

Returns tuples that take one element from each iterable in turn, stopping at the end of the shortest.

```mojo
def main():
    var names: List[String] = ["Text", "Obey", "Mojo"]
    var types: List[Int] = [0xFFF, 0xFEB, 0xA6E]
    for name, t in zip(names, types):
        print(name, hex(t))
```

See also: [enumerate](#enumerate).

### map

```
map[function](iterable)
```

Returns the result of applying a function to each element. The function is a compile-time parameter, which is a top-level `def` that takes one element and returns a value.

```mojo
def square(x: Int) -> Int:
    return x * x


def main():
    var xs: List[Int] = [1, 2, 3]
    for y in map[square](xs):
        print(y)
```

See also: [zip](#zip), [reversed](#reversed).

### reversed

```
reversed(value)
```

Returns the elements of a range, a `List`, a `Dict` or a `Deque` in reverse order.

```mojo
def main():
    var xs: List[Int] = [1, 2, 3]
    for x in reversed(xs):
        print(x, end=" ")        # 3 2 1
    print()
```

See also: [map](#map), [iter](#iter).

### iter

```
iter(iterable)
```

Returns an iterator over an iterable, which is the object that a `for` loop uses. A program calls it to step through elements by hand with [`next`](#next).

See also: [reversed](#reversed), [next](#next).

### next

```
next(mut iterator) raises StopIteration -> Element
```

Returns the iterator's next element, or raises `StopIteration` when there are no more.

```mojo
def main():
    var xs: List[Int] = [10, 20]
    var it = iter(xs)
    try:
        print(next(it))
        print(next(it))
        print(next(it))
    except:
        print("no more")
```

See also: [Iterator](07-traits.md#iterator).

### all

```
all(iterable) -> Bool
```

True when every element is true, or the iterable is empty. For a `SIMD` vector, true when every lane is true.

See also: [next](#next), [any](#any).

### any

```
any(iterable) -> Bool
```

True when at least one element is true. For a `SIMD` vector, true when any lane is true.

```mojo
def main():
    var flags: List[Bool] = [True, False, True]
    print(all(flags), any(flags))      # False True
```

See also: [all](#all).

## Arithmetic

### abs

```
abs(x) -> type of x
```

The absolute value of a number: `abs(-3)` is 3.

See also: [min](#min).

### min

```
min(x, *others) -> type of x
```

The smallest of its arguments. They must be of one type that conforms to `Comparable`, or be SIMD vectors of one type, for which the minimum is taken lane by lane.

See also: [abs](#abs), [max](#max).

### max

```
max(x, *others) -> type of x
```

The largest of its arguments, under the same conditions as `min`.

```mojo
def main():
    print(abs(-7), min(3, 1, 2), max(2.5, 1.5))
```

See also: [min](#min), [pow](#pow).

### pow

```
pow(base, exp) -> type of base
```

`base` to the power `exp`, the same as `base ** exp`.

See also: [max](#max), [round](#round).

### round

```
round(x) -> type of x
round(x, ndigits: Int) -> type of x
```

Rounds to the nearest whole number, or to `ndigits` decimal places. A value exactly half way rounds to the even neighbour: `round(2.5)` is 2.0 and `round(3.5)` is 4.0.

See also: [pow](#pow), [divmod](#divmod).

### divmod

```
divmod(a, b) -> Tuple[type of a, type of a]
```

Both `a // b` and `a % b`, as a tuple.

```mojo
def main():
    var q, r = divmod(17, 5)
    print(q, r, pow(2, 10), round(2.675, 2))
```

See also: [numbers and mathematics](02-numbers-and-mathematics.md).

## Sorting and order

### sort

```
sort(mut list)
sort(mut list, cmp_fn)
sort[stable=True](mut list)
```

Sorts a `List` (or any `Span`) in place, in increasing order. Its elements must conform to `Comparable`. With a comparison function `cmp_fn(a, b) -> Bool` that returns true when `a` should come before `b`, any order can be obtained. With `stable=True`, equal elements keep their order.

```mojo
def longer_first(a: String, b: String) -> Bool:
    return a.byte_length() > b.byte_length()


def main():
    var xs: List[Int] = [5, 2, 9, 1]
    sort(xs)
    print(xs)                         # [1, 2, 5, 9]
    var words: List[String] = ["ab", "abcd", "abc"]
    sort(words, longer_first)
    print(words)
```

See also: [partition](#partition).

### partition

```
partition(span, k: Int, cmp_fn)
```

Rearranges a span in place so that its first `k` elements are the `k` that come first by `cmp_fn`. These are the smallest when `cmp_fn` is "less than", and the largest when it is "greater than". Their order among themselves is not defined. It is quicker than a full sort when only the first few elements are wanted.

See also: [sort](#sort), [swap](#swap).

### swap

```
swap(mut a, mut b)
```

Exchanges two values of the same type.

```mojo
def main():
    var a = String("left")
    var b = String("right")
    swap(a, b)
    print(a, b)            # right left
```

See also: [partition](#partition).

## Text and characters

### chr

```
chr(code: Int) -> String
```

The one-character string of a Unicode code point: `chr(65)` is `"A"`.

See also: [ord](#ord).

### ord

```
ord(s: StringSlice) -> Int
```

The code point of a one-character string: `ord("A")` is 65.

See also: [chr](#chr), [ascii](#ascii).

### ascii

```
ascii(s: StringSlice) -> String
```

The string with every character outside ASCII written as an escape.

See also: [ord](#ord), [repr](#repr).

### repr

```
repr(value) -> String
```

The debugging form of a value, which for a string includes its quotes: `repr("hi")` is `'hi'`. A struct provides it with `write_repr_to`, or with `Writable`'s default, which writes each field.

See also: [ascii](#ascii), [hex](#hex).

### hex

```
hex(value, *, prefix="0x") -> String
```

A number in hexadecimal: `hex(255)` is `"0xff"`. For the RISC OS form, `&FF`, use [`riscos.text.hex`](../riscos/10-workers-text-and-maths.md#hex).

See also: [repr](#repr), [bin](#bin).

### bin

```
bin(value, *, prefix="0b") -> String
```

A number in binary: `bin(5)` is `"0b101"`.

See also: [hex](#hex), [oct](#oct).

### oct

```
oct(value, *, prefix="0o") -> String
```

A number in octal: `oct(8)` is `"0o10"`.

See also: [bin](#bin), [atol](#atol).

### atol

```
atol(s: StringSlice, base: Int = 10) raises -> Int
```

Reads an integer from a string, in the given base from 2 to 36. Base 0 takes the base from a prefix, `0x`, `0o` or `0b`. Spaces around the number are allowed. It raises an error if the string is not a number.

See also: [oct](#oct), [atof](#atof).

### atof

```
atof(s: StringSlice) raises -> Float64
```

Reads a floating-point number from a string. It raises an error if the string is not a number.

```mojo
def main() raises:
    print(chr(65), ord("A"), hex(255), bin(5), oct(8), repr("hi"))
    print(atol("ff", 16), atol("-42"), atof("2.5e3"))
```

See also: [String conversions](03-strings.md#conversions).

## Hashing and identity

### hash

```
hash(value) -> UInt64
```

A hash of a value whose type conforms to `Hashable`. `Dict` and `Set` use it. Two equal values have the same hash.

See also: [index](#index).

### index

```
index(value) -> Int
```

Converts a value whose type conforms to `Indexer`, such as any integer type, to an `Int` for use as an index.

See also: [hash](#hash), [rebind](#rebind).

### rebind

```
rebind[TargetType](value) -> TargetType
```

Tells the compiler that a value of one type is of another type that it is known to equal. It is needed in generic code, where the compiler cannot always see that two types are the same. An incorrect use is a compile-time error.

See also: [index](#index).

## Memory

### alloc

```
alloc(layout: Layout[T]) -> Allocation[T]
alloc[T](count: Int) -> Pointer[T, MutUntrackedOrigin]
```

Allocates memory for values of type `T`. Most programs do not need this, because `List` and `String` manage their own memory. The form with a `Layout` returns an `Allocation` that must be released with `dealloc`, and the form with a count is deprecated. See [alloc](05-memory-and-pointers.md#alloc). The riscos package has its own [`alloc`](../riscos/02-swi.md#alloc), which zeroes the memory and should be used for blocks passed to SWIs.

## Debugging

### debug_assert

```
debug_assert(condition, message...)
debug_assert[assert_mode="safe"](condition, message...)
```

Checks a condition, and stops the program with the message if it is false. The message may be several values, which are written only if the check fails. Which checks are made depends on the program's assertion mode, set when it is compiled with `-D ASSERT=<mode>`:

| Mode | Checks made |
|---|---|
| `safe`, the default | Those with `assert_mode="safe"`, and every check in a debug build |
| `all` | Every check |
| `warn` | Every check, but a failure is printed and the program continues |
| `none` | None |

The [`assert`](../language/05-statements.md#assert) statement is a `safe` check, so it is made by default. A plain `debug_assert` is made only in a debug build or with `-D ASSERT=all`.

See also: [breakpoint](#breakpoint).

### breakpoint

```
breakpoint()
```

Stops the program in the debugger, if one is attached. In !Code this is the same as a breakpoint set in the margin.

```mojo
def main():
    var n = 5
    debug_assert(n > 0, "n must be positive")
    print(n)
```

See also: [debug_assert](#debug_assert).

## See also

- [Numbers and mathematics](02-numbers-and-mathematics.md)
- [Strings](03-strings.md)
- [Collections](04-collections.md)
- [System, time and files](06-system-and-files.md)
- [The prelude](../language/10-modules-and-packages.md#the-prelude)
