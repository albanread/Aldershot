# Statements

A statement is one step of a program. Simple statements fit on one line. Compound statements, such as `if` and `for`, contain a block of further statements, indented under a line that ends with a colon. This chapter describes every statement of the language except those for errors, which are in [errors and error handling](09-errors.md), and the compile-time forms, which are in [compile-time programming](11-compile-time-programming.md).

## Expression statements

A call on its own is a statement, for example `print("Hello")`. Its result, if any, must be used or discarded. A function whose result is not wanted is called with its result assigned to `_`:

```mojo
from riscos.swi import Regs, swi_x


def main():
    var r = Regs()
    _ = swi_x(0x42, r)       # the error block's address is not wanted
    print(r[0])
```

The riscos package does this throughout, for SWIs whose errors are not of interest.

## Assignment

### Assignment

```
target = expression
target1, target2 = tuple-expression
```

Assigns a new value to a variable, a field or an element. The target must be mutable: a `var` variable, a field of a value the function may change, or an element of such a value.

```mojo
def main():
    var xs: List[Int] = [0, 0, 0]
    xs[1] = 5
    var a = 1
    var b = 2
    a, b = b, a
    print(xs[1], a, b)
```

Assigning to a `let` name, a constant or an argument that is not `mut` or `var` causes the error `expression must be mutable in assignment`.

See also: [var](03-variables-and-constants.md#var), [augmented assignment](#augmented-assignment).

### Augmented assignment

```
target op= expression
```

Combines an operator with assignment: `x += 1` is `x = x + 1`, with `x` evaluated once. The forms are `+=`, `-=`, `*=`, `/=`, `//=`, `%=`, `**=`, `&=`, `|=`, `^=`, `<<=` and `>>=`. Each is defined by a special method such as `__iadd__`, which may change the value in place. For example, a `String` or `List` grows in place with `+=`.

## if

### if

```
if condition:
    block
elif condition:
    block
else:
    block
```

Runs the first block whose condition is true. There may be any number of `elif` parts, and the `else` part may be omitted. A condition is a `Bool`, or a value of a type that conforms to `Boolable`.

```mojo
def describe(event: Int) -> String:
    if event == 0:
        return "null"
    elif event == 1:
        return "redraw"
    elif event == 6:
        return "click"
    else:
        return "other"


def main():
    print(describe(6))
```

Mojo has no `match` or `switch` statement. A chain of `elif` parts does the same work, as the poll loop in [`riscos.desktop`](../riscos/07-desktop-applications.md#the-poll-loop) does.

See also: [conditional expression](04-expressions-and-operators.md#conditional-expression), [comptime if](11-compile-time-programming.md#comptime-if).

## while

### while

```
while condition:
    block
else:
    block
```

Runs the block repeatedly while the condition is true. The condition is tested before each run, so the block may not run at all. The optional `else` block runs when the condition becomes false, but not when the loop is left with `break`.

```mojo
def main():
    var n = 27
    var steps = 0
    while n != 1:
        n = n // 2 if n % 2 == 0 else 3 * n + 1
        steps += 1
    print(steps)
```

A Wimp program's poll loop is a `while` loop that runs until the program is told to quit. See [the poll loop](../riscos/07-desktop-applications.md#the-poll-loop).

See also: [for](#for), [break](#break), [continue](#continue).

## for

### for

```
for name in iterable:
    block
else:
    block
```

Runs the block once for each value that the iterable produces, with the name bound to the value. An iterable is a type that conforms to `Iterable`: a `range`, a `List`, a `Dict` (its keys), a `Set`, a `String`'s `codepoints()`, and many more. The optional `else` block runs after the last value, but not when the loop is left with `break`.

```mojo
def main():
    for i in range(1, 11):
        print(i * i, end=" ")
    print()
    var names: List[String] = ["Edit", "Draw", "Paint"]
    for name in names:
        print(name)
    for i, name in enumerate(names):
        print(i, name)
```

These rules apply to `for` loops:

- The loop variable is a reference to each element, which the block may read but not change, so `x += 1` on it causes the error `expression must be mutable for in-place operator destination`. To change elements, loop over indexes: `for i in range(len(xs)): xs[i] += 1`.
- Several names unpack each value when it is a tuple, as with `enumerate` and `zip`.
- A tuple cannot be iterated, so `for x in (a, b, c)` is an error. Use a list.
- `range(stop)`, `range(start, stop)` and `range(start, stop, step)` produce integers. See [`range`](../library/01-built-in-functions.md#range).

See also: [comptime for](11-compile-time-programming.md#comptime-for), [iterators](../library/01-built-in-functions.md#iter).

## break

### break

```
break
```

Leaves the innermost `while` or `for` loop immediately. The loop's `else` block, if it has one, does not run.

See also: [continue](#continue), [while](#while), [for](#for).

## continue

### continue

```
continue
```

Ends this run of the innermost loop's block and continues with the next, which is the next test of a `while` condition or the next value of a `for`.

```mojo
def main():
    for n in range(2, 30):
        var prime = True
        var d = 2
        while d * d <= n:
            if n % d == 0:
                prime = False
                break
            d += 1
        if not prime:
            continue
        print(n, end=" ")
    print()
```

See also: [break](#break), [while](#while), [for](#for).

## pass

### pass

```
pass
```

Does nothing. It is used where a block is needed but there is nothing to do, such as a method that a trait's default leaves empty.

See also: [if](#if), [def](06-functions.md#def).

## return

### return

```
return
return expression
```

Ends the function and returns its result to the caller. A function declared with a result type must return a value of that type on every path. A function with no result type returns `None`, and `return` on its own may end it early.

In a constructor or a function with an `out` argument, there is no `return` value, because the function fills in the `out` argument instead. See [out arguments](06-functions.md#out).

See also: [def](06-functions.md#def), [raise](09-errors.md#raise).

## with

### with

```
with expression as name:
    block
```

Runs a block with a context, which is a value whose type defines `__enter__` and `__exit__`. `__enter__` returns the value bound to `name`, and `__exit__` is called after the block. The standard library's [`open`](../library/01-built-in-functions.md#open) returns a file handle that works this way.

```mojo
def main() raises:
    with open("/tmp/notes.txt", "w") as f:
        f.write("first line\n")
```

The file handle is not closed when the block ends, but when the handle's life ends, which may be later in the function. A program that renames or deletes the file afterwards closes it explicitly with `f.close()` inside the block.

See also: [try](09-errors.md#try), [Ownership and lifetimes](08-ownership-and-lifetimes.md).

## assert

### assert

```
assert condition
assert condition, message
```

Checks that a condition holds. If it does not, the program stops with the message. Use it for conditions that would be a mistake in the program itself, not for checking input. `assert` must be inside a function.

The compiler turns `assert c, m` into a call of [`debug_assert`](../library/01-built-in-functions.md#debug_assert) with `assert_mode="safe"`, so the check is made in every build unless the program is compiled with `-D ASSERT=none`. The compile-time form is [`comptime assert`](11-compile-time-programming.md#comptime-assert).

See also: [Abort](../glossary.md#a), [std.testing](../library/06-system-and-files.md#stdtesting).

## Statements that are not in this language

Several Python statements are not part of Mojo. The compiler reports each as `unexpected token in expression` or a similar parse error:

| Python statement | In Mojo |
|---|---|
| `match` and `case` | A chain of `if` and `elif` |
| `del x` | A value is destroyed after its last use. Move it away with `_ = x^` to end its life early |
| `yield` | No generators. Return a `List`, or write a struct that conforms to `Iterator` |
| `global`, `nonlocal` | No global variables. A nested function captures variables of its enclosing function: see [closures](06-functions.md#nested-functions-and-closures) |
| `class` | `struct`: see [structs and traits](07-structs-and-traits.md) |

The compiler accepts `async def`, which declares a coroutine, and reserves `await`. ROSLIN's runtime for Mojo programs, `mojo_rt.c`, provides only a stand-in for the compiler's asynchronous runtime, which runs nothing, so a ROSLIN program does not use coroutines. Use the [riscos.workers](../riscos/10-workers-text-and-maths.md#workers) module, or the poll loop, for work that runs alongside other work.

## See also

- [Expressions and operators](04-expressions-and-operators.md)
- [Functions](06-functions.md)
- [Errors and error handling](09-errors.md)
- [Compile-time programming](11-compile-time-programming.md)
