# Vectors and memory

A vector is a row of words in memory, reached through its address. BCPL has no array type. A vector is only an address, and the subscript operators reach the words, bytes and floats that follow it. This chapter describes how vectors are made, how memory is read and written through addresses, and where the memory comes from.

## The layout of a vector

A vector's address points at its first element. The word just before it holds the vector's length, which `LEN` reads. The elements follow one another, eight bytes apart.

```mermaid
flowchart LR
    len["Length word, at v - 8"] --> e0["v!0, at v"] --> e1["v!1, at v + 8"] --> en["... v!n"]
```

Because a vector is an ordinary address, it can be stored in a variable, passed to a procedure, kept in another vector, or passed to a SWI as a buffer.

## Making vectors

### VEC

```bcpl
VEC n
VEC [e0, e1, ...]
VEC(e0, e1, ...)
```

`VEC n` makes a vector of `n + 1` words, `v!0` to `v!n`. `n` must be a number or a `MANIFEST` constant. For a size known only at run time, use [`GETVEC`](../library/04-allocation.md#getvec). `LEN` of the vector is `n`.

`VEC [e0, e1, ...]` and `VEC(e0, e1, ...)` make a vector that holds the given values, one word each. Its length is the number of values. A trailing comma is allowed, and `VEC()` is an empty vector.

```bcpl
LET r = VEC 9                     // r!0 to r!9: ten words, as a SWI needs
LET primes = VEC [2, 3, 5, 7, 11]
WRITEF("%d*N", primes!3)          // 7
```

`VEC` followed by a single expression that is not a constant makes a one-element vector that holds the value. So `VEC size`, where `size` is a variable, does not do what it appears to. Use `GETVEC(size)` instead.

The contents of a vector made by `VEC n` are not guaranteed to be zero. Set the elements before you read them.

#### See also

[FVEC](#fvec), [TABLE](#table), [GETVEC](../library/04-allocation.md#getvec), [LEN](#len)

### FVEC

```bcpl
FVEC n
FVEC [f0, f1, ...]
FVEC(f0, f1, ...)
```

`FVEC` makes a vector of floats, in the same forms as `VEC`. Integer values in the list are converted to floats. Read and write its elements with `.%`.

```bcpl
LET v = FVEC [1.5, 2.5, 4]
FWRITE(v.%2); NEWLINE()           // 4
```

### TABLE

```bcpl
TABLE(e0, e1, ...)
```

`TABLE` makes a vector that holds the given values, exactly as `VEC(e0, e1, ...)` does.

```bcpl
LET days = TABLE(31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
```

### FTABLE

```bcpl
FTABLE(f0, f1, ...)
```

`FTABLE` makes a vector of floats, exactly as `FVEC(f0, f1, ...)` does.

## Reading and writing memory

### Indirection

```bcpl
!p
!p := value
```

Prefix `!` reads the word at address `p`. As a target of assignment, it writes the word there. `!p` is the same as `p!0`.

### Subscript

```bcpl
v!i
v!i := value
```

Infix `!` reads word `i` of the vector `v`, which is the word at address `v + 8 * i`. As a target of assignment, it writes that word. The subscript may be negative, and `v!-1` is the vector's length word.

### Byte indirection

```bcpl
%p
%p := value
```

Prefix `%` reads the byte at address `p`, giving 0 to 255. As a target of assignment, it writes the low 8 bits of the value there.

### Byte subscript

```bcpl
v%i
v%i := value
```

Infix `%` reads byte `i` after address `v`, which is the byte at `v + i`, giving 0 to 255. As a target of assignment, it writes the low 8 bits of the value. A vector of words can therefore be used as a buffer of bytes, and a vector of `n + 1` words holds `8 * (n + 1)` bytes.

When `v` is known to be a string, `v%i` returns the string's character `i`, or 0 when `i` is outside the string, and `v%i := c` is rejected. See [strings and characters](08-strings-and-characters.md#characters-of-a-string).

```bcpl
LET buf = GETVEC(32)              // 264 bytes
FOR i = 0 TO 25 DO buf%i := 'A' + i
buf%26 := 0
WRITES(buf)                       // ABCDEFGHIJKLMNOPQRSTUVWXYZ
FREEVEC(buf)
```

### Float subscript

```bcpl
v.%i
v.%i := value
```

`.%` reads float `i` of a float vector, the eight bytes at `v + 8 * i`, as a float. As a target of assignment, it writes a float there.

### Bit field

```bcpl
w %% (start, width)
w %% (start)
w %% (start, width) := value
```

`%%` reads `width` bits of the word `w`, starting at bit `start`, where bit 0 is the lowest. The result is `(w >> start) & ((1 << width) - 1)`. With no width, it reads one bit. As a target of assignment, it replaces those bits of `w` with the low `width` bits of the value and leaves the other bits unchanged. `w` may be a variable or a subscript such as `v!i`.

```bcpl
LET flags = 0
flags %% (4, 3) := 5              // bits 4 to 6 hold 5
WRITEF("%d %d*N", flags, flags %% (4, 3))   // 80 5
```

### Address

```bcpl
@x
```

`@x` is the address of the local variable or parameter `x`, so that `!@x` reads `x`. It works only for a local variable or parameter named directly. `@` of anything else, such as a global, `@v!i` or an expression, returns 0. A variable whose address is taken lives on the procedure's stack, so the address is valid only until the procedure returns.

```bcpl
LET swap(p, q) BE $( LET t = !p; !p := !q; !q := t $)

LET START() BE $(
    LET a, b = 1, 2
    swap(@a, @b)
    WRITEF("%d %d*N", a, b)       // 2 1
$)
```

## LEN

### LEN

```bcpl
LEN x
LEN(x)
```

`LEN` returns the length of a vector, a string or a list.

| Operand | Result |
|---|---|
| A vector made by `VEC n`, `FVEC n` or `GETVEC(n)` | `n` |
| A vector made from a list of values | The number of values |
| A string | The number of bytes, not counting the zero at the end |
| A list | The number of cells, counted by walking the list |
| 0 | 0 |

The compiler chooses the kind of length from what it knows about the operand. For a word it knows nothing about, it reads the vector length, except that a string is recognised from its header. `LEN` of a list held in such a word reads memory before the first cell and returns a wrong answer, so keep lists in variables that the compiler can see are lists, or use the list routines.

`LEN` is an operator, so `LEN(x)` is `LEN` applied to `(x)`.

### FREEVEC

```bcpl
FREEVEC v
FREEVEC(v)
```

`FREEVEC` returns a vector made by `GETVEC`, or a `VEC` that the compiler placed on the heap, to the heap. It does nothing for 0, or for a `VEC` in the scope's own memory, which is freed at the end of its scope. The lower-case call `freevec(v)` does the same. `FREEVEC` is an operator, and it has no useful value. See [GETVEC](../library/04-allocation.md#getvec).

The heap keeps a list of the vectors it has allocated, and `FREEVEC` frees only a vector on that list. Anything else stops the program with an error that names `FREEVEC` and the address, rather than damaging the heap:

| Mistake | What happens |
|---|---|
| The vector was freed already | `BCPL: the program stopped: FREEVEC: the vector at &... was freed already` |
| The address is not a vector that `GETVEC` returned, such as a string, a list or `v + 8` | `BCPL: the program stopped: FREEVEC: &... is not a vector that GETVEC gave` |

After `FREEVEC`, do not use the vector again, because its memory will be reused for something else. The heap keeps the last 64 vectors freed for a while before it reuses their memory, so that a second `FREEVEC` is detected. Once the memory has been allocated again, a second `FREEVEC` of the old vector cannot be distinguished from a `FREEVEC` of the new one, and frees it.

## Where memory comes from

A program's data lives in one of four places.

| Place | What lives there | When it is freed |
|---|---|---|
| The stack | Local variables and parameters | When the procedure returns |
| The scope's own memory | A `VEC`, `FVEC` or `TABLE` that the compiler can prove stays inside its procedure | When the procedure returns, or at the closing `}` of a brace block |
| The heap | `GETVEC`, strings made at run time, and any `VEC` that may outlive its procedure | When the program calls `FREEVEC`, when a string made by `JOIN` goes out of use, or when the program ends |
| The list pool | List cells | `FREELIST` returns cells to the pool, and blocks of free cells are returned to the system |

The compiler decides between the second and third places for each `VEC`. A vector stays in the scope's own memory only when it is used only through subscripts and `LEN` inside its procedure. It moves to the heap when it is returned, stored in another variable or vector, passed to a procedure (including SWI calls such as `SYS`), or has its address taken. A vector on the heap stays there until `FREEVEC`, so a `VEC` passed to `SYS` in a loop allocates new heap memory on each pass. For a buffer used many times, make it once, outside the loop:

```bcpl
LET START() BE $(
    LET r = VEC 9                 // one block of registers, reused
    FOR i = 1 TO 1000 DO $(
        SYS(#X42, r)              // OS_ReadMonotonicTime
    $)
$)
```

All memory is released when the program ends.

List cells are not yet collected, so a list that the program drops without `FREELIST` keeps its cells until the program ends. A later release will collect them, so that a cell is freed once nothing points at it and a program need not call `FREELIST`. You will still free vectors yourself with `FREEVEC`. Strings that only a list holds will be collected too. Two new builtins, `KEEP xs` and `UNKEEP xs`, will accompany this change. A list whose address you pass to the system, such as a window's user data, must be kept with `KEEP` while the system holds it, because the collector cannot see it there, and released with `UNKEEP`.

When there is no memory left, `GETVEC` returns 0, as in classic BCPL, so a program that may request a large amount should check the result. Where the program cannot be told, as with a `VEC`, a list cell or a string, it stops with `BCPL: the program stopped: out of memory (...)`.

### Brace blocks

A block in braces `{ }` frees the scope memory of the vectors declared in it at its closing brace. A block in section brackets `$( $)` keeps it until the procedure returns. In a long-running loop, a brace block keeps memory use flat:

```bcpl
WHILE more() DO {
    LET line = VEC 31
    process(line)                 // passed on, so line is on the heap
}
```

Here `line` is passed to `process`, so it is on the heap and is not freed by the brace. Free it with `FREEVEC(line)` when `process` has finished with it, or let `process` keep it.

## Vectors as SWI buffers

On ROSLIN an address is a full 64-bit Linux address, and SWIs take whole 64-bit registers. Any vector, string or `GETVEC` block can be passed to a SWI as a buffer, unchanged. See [SWI calls](../riscos/01-swi-calls.md).

## See also

- [Allocation](../library/04-allocation.md)
- [Strings and characters](08-strings-and-characters.md)
- [Lists](09-lists.md)
