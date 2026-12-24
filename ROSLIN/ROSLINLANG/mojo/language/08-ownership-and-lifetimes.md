# Ownership and lifetimes

Mojo manages memory without a garbage collector. Each value has one owner, a variable or a field, and the compiler knows when each value is created, copied, moved and destroyed. This chapter describes those rules. They matter most where a Mojo program passes memory to RISC OS, because a SWI may keep an address that the compiler does not know about.

## Owners

A value is owned by the variable, field or element that holds it. When the owner's life ends, the value is destroyed. Its destructor `__deinit__` runs, if it has one, and its memory is freed.

A reference lets code use a value without owning it. An argument passed with the default convention, `mut` or `ref` is a reference, and so are a `let` name, a loop variable and a slice. A reference never outlives the value it refers to, because the compiler rejects any use of a value that would leave a reference pointing at nothing.

## Copy

A copy makes a second, independent value.

- A type that conforms to `ImplicitlyCopyable` is copied whenever it is assigned to another variable or passed as an owned argument. `Int`, `Float64`, `Bool`, `String` and the SIMD types are copied this way.
- Any other `Copyable` type is copied only on request, with `value.copy()`. `List`, `Dict`, `Set` and most structs that own memory are copied this way. An implicit copy causes the error `value of type 'List[Int]' cannot be implicitly copied, it does not conform to 'ImplicitlyCopyable'`, with the notes `consider transferring the value with '^'` and `you can copy it explicitly with '.copy()'`.

```mojo
def main():
    var a: List[Int] = [1, 2, 3]
    var b = a.copy()
    b.append(4)
    print(len(a), len(b))      # 3 4
```

## Transfer

### The transfer operator

```
name^
```

The transfer operator moves a value out of a variable to its destination: another variable, an owned (`var`) argument, a returned value, or `_`. Nothing is copied. Afterwards the variable holds no value, and using it causes the error `use of uninitialized value` until it is assigned again.

```mojo
def keep(var xs: List[Int]) -> Int:
    return len(xs)


def main():
    var a: List[Int] = [1, 2, 3]
    var n = keep(a^)          # a is moved into keep
    a = [9]                   # a may be given a new value
    print(n, len(a))
```

Returning a local value moves it out automatically. The riscos package writes `return out^` when it returns a list it has built, which makes the move explicit.

`_ = name^` ends a value's life immediately. A program uses it to close a `File` or free a `Buffer` at a particular point, if it does not call the type's own method for that.

## The life of a value

A variable's value passes through a few states. The compiler tracks them and rejects any use of a variable that holds no value.

```mermaid
stateDiagram-v2
    [*] --> Uninitialised
    Uninitialised --> Holding : assigned or initialised
    Holding --> Holding : read, borrowed or copied
    Holding --> Uninitialised : moved out with the transfer operator
    Holding --> Destroyed : after its last use
    Destroyed --> [*]
```

## ASAP destruction

A value is destroyed immediately after its last use, not at the end of the block or the function. The compiler works out where that is. This is called ASAP (as soon as possible) destruction.

```mojo
struct Noisy(Movable):
    var n: Int

    def __init__(out self, n: Int):
        self.n = n

    def __deinit__(deinit self):
        print("gone", self.n)


def main():
    var a = Noisy(1)
    var b = Noisy(2)
    print("a is", a.n)        # a's last use: "gone 1" follows
    print("b is", b.n)        # b's last use: "gone 2" follows
    print("end")
```

ASAP destruction has one consequence that a RISC OS program must keep in mind. When a value's address is passed to RISC OS, the compiler does not count the SWI's use of that address as a use of the value. If the program's last use of a buffer is taking its address, the buffer may be freed before the SWI that writes into it is called.

The riscos package guards against this in two ways:

- [`Regs.set_string`](../riscos/02-swi.md#regsset_string) keeps the copies of strings it makes until the `Regs` itself is destroyed, and a `Regs` is always used by the SWI call, after the strings are set.
- A [`Buffer`](../riscos/02-swi.md#buffer) is not freed when its life ends. Its memory is placed in a ring of 32, and is freed when 32 more Buffers have followed it. A Buffer whose last use was `addr()` therefore still exists when the SWI runs.

A program that allocates memory itself with [`alloc`](../riscos/02-swi.md#alloc) frees it with `free` after the SWI, which keeps the pointer in use until then. Writing `_ = value` after the call is another way to keep a value alive to that point, as `riscos.declaritive.report` does with its name string.

## Origins

An origin is the compiler's record of where a reference points, that is, which variable, or which part of it, the reference borrows from. Every reference has one. The compiler uses origins to check that a reference is still valid and that two references do not change one value at the same time.

A program rarely writes origins, but they appear in two places:

- In the result type of a function that returns a reference, as `-> ref[xs[0]] Int`, which states that the reference points into the argument `xs`. See [ref](06-functions.md#ref).
- In pointer types, such as `UnsafePointer[UInt8, MutUntrackedOrigin]`. The riscos package uses `MutUntrackedOrigin` for every address it gets from `alloc` or from RISC OS, which is memory the compiler does not track. See [pointers](../library/05-memory-and-pointers.md#pointers).

These origins are named in the standard library:

| Origin | Meaning |
|---|---|
| `MutAnyOrigin`, `ImmutAnyOrigin` | Might point at any value, so the compiler assumes the worst |
| `MutUntrackedOrigin`, `ImmUntrackedOrigin` | Memory the compiler does not track: from `alloc`, or given by the operating system |
| `MutOrigin`, `ImmOrigin` | The generic mutable and immutable origins |

## Aliasing

The compiler does not allow one value to be changed through one reference while another reference to it is in use in the same call. Such code causes the error `aliasing values passed mutably`. The usual cause is passing a slice of a value and the value itself to one call:

```mojo
def main():
    var xs: List[Int] = [1, 2, 3, 4]
    var part = xs[1:3]           # a view of xs
    print(len(part))             # used on its own: allowed
    print(xs[0])
```

The same rule prevents a string from being assigned a slice of itself, `s = String(s[byte=0:n])`. Create the new value first, and then move it in:

```mojo
def main():
    var s = String("Hello, World")
    var cut = String(s[byte=0:5])
    s = cut^
    print(s)
```

## Lifetimes and RISC OS memory

RISC OS keeps some addresses for longer than one call. A window's title buffer, an icon's indirected text and a menu's block must stay where they are for as long as the window, icon or menu exists. Memory that Mojo frees when a value's life ends is not suitable for them.

The riscos package keeps such memory for the life of the program. [`desktop.Window.create`](../riscos/07-desktop-applications.md#windowcreate), the icon functions and [`desktop.Menu`](../riscos/07-desktop-applications.md#menu) allocate their blocks with `alloc` and never free them, so the blocks last as long as the program does. A program that builds its own Wimp blocks does the same, allocating with [`riscos.swi.alloc`](../riscos/02-swi.md#alloc) and keeping the memory.

## See also

- [Variables and constants](03-variables-and-constants.md)
- [Lifecycle methods](07-structs-and-traits.md#lifecycle-methods)
- [Memory and pointers](../library/05-memory-and-pointers.md)
- [riscos.swi](../riscos/02-swi.md)
