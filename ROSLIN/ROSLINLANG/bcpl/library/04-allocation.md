# Allocation

These routines allocate memory from the heap and free it. A vector from the heap lives until the program frees it or ends, so it can be returned from a procedure, stored in a global or kept in a list. [Vectors and memory](../language/07-vectors-and-memory.md) describes the layout of a vector and the other places that memory comes from.

## Vectors

### GETVEC

```bcpl
v := GETVEC(n)
```

`GETVEC` allocates a vector of `n + 1` words, `v!0` to `v!n`, on the heap, and returns its address. Every word starts as 0. `LEN(v)` is `n`. `n` may be any expression, so `GETVEC` is the way to create a vector whose size is known only at run time. `n` should be 0 or more.

| Parameter | Meaning |
|---|---|
| `n` | The highest subscript, so the vector has `n + 1` words |

A vector of `n + 1` words also holds `8 * (n + 1)` bytes, reached with `%`:

```bcpl
LET buf = GETVEC(127)             // 1024 bytes
buf%0 := 'x'
FREEVEC(buf)
```

#### Errors

If the system has no memory for the vector, `GETVEC` returns 0, as in classic BCPL. A program that asks for a large or unknown size should check:

```bcpl
LET v = GETVEC(n)
IF v = 0 DO $( WRITES("no room*N"); RESULTIS 0 $)
```

On Linux memory is promised before it is used, so a program that uses more than the machine has may instead be stopped by the system, with no message.

See also: [FREEVEC](#freevec), [VEC](../language/07-vectors-and-memory.md#vec).

### FREEVEC

```bcpl
FREEVEC(v)
```

`FREEVEC` returns a vector allocated by `GETVEC` to the heap. In a program, `FREEVEC` is a keyword and works as the operator described in [vectors and memory](../language/07-vectors-and-memory.md#freevec). It does nothing for 0 and for a `VEC` in its scope's own memory. The lower-case call `freevec(v)` does the same. Do not use the vector afterwards.

#### Errors

| Message | Cause |
|---|---|
| `BCPL: the program stopped: FREEVEC: the vector at &... was freed already` | A second `FREEVEC` of a vector |
| `BCPL: the program stopped: FREEVEC: &... is not a vector that GETVEC gave` | An address the heap did not allocate, such as a string, a list cell or an address inside a vector |

A second `FREEVEC` is caught while the heap still holds the memory back (it holds the last 64 vectors freed). After that the memory may belong to a new vector, and the second `FREEVEC` frees it.

### FGETVEC

```bcpl
v := FGETVEC(n)
```

`FGETVEC` is `GETVEC` for a vector that will hold floats. It allocates the same `n + 1` words, all zero, which as floats are 0.0. Read and write the elements with `.%`.

### IGETVEC

### SGETVEC

### PGETVEC

### QGETVEC

```bcpl
v := IGETVEC(n)
v := SGETVEC(n)
v := PGETVEC(n)
v := QGETVEC(n)
```

These are `GETVEC` under names that show what the vector will hold: integers, strings, `PAIR`s or `QUAD`s. Each allocates `n + 1` zero words. The name is for the reader only.

## Vectors of packs

### PAIRS

### FPAIRS

### QUADS

### FQUADS

### OCTS

### FOCTS

```bcpl
v := PAIRS(n)
```

`PAIRS`, `FPAIRS`, `QUADS`, `FQUADS`, `OCTS` and `FOCTS` allocate a vector meant to hold [packs](../language/10-packs.md) of the kind they name. Each is the same as `GETVEC(n)` and allocates `n + 1` zero words, one for each pack. A `PAIR`, `FPAIR`, `QUAD` or `OCT` fits in one word. An `FQUAD` or `FOCT` does not, so store only one-word packs in these vectors.

```bcpl
LET pts = PAIRS(2)
pts!0 := PAIR(0, 0); pts!1 := PAIR(10, 5); pts!2 := PAIR(20, 0)
FOR i = 0 TO 2 DO $(
    LET p AS PAIR = pts!i
    WRITEF("(%d, %d) ", p.|0|, p.|1|)
$)
```

## Length

### LENGTH

```bcpl
n := LENGTH(v)
```

`LENGTH` returns the length of a vector or string, as `LEN` does for those. It reads the length word of a vector, and recognises a string from its header. Unlike `LEN`, it does not count the cells of a list, so for a list use `LEN`.

## The heap

### HEAP_INFO

```bcpl
HEAP_INFO()
```

`HEAP_INFO` writes a summary of the heap to the selected output stream: how many blocks and bytes have been allocated and freed, how many are live, the peak of live bytes, and counts of strings made and of reference-count changes. The figures help to find a program that allocates without freeing. It changes nothing.

### GC

```bcpl
GC()
```

`GC` comes from NewBCPL, whose memory is managed by a garbage collector. This compiler has no collector, and memory is freed by `FREEVEC`, `FREELIST` and the end of a scope. `GC` does nothing and returns 0, and is kept so that programs that call it still compile. A program has no need to call it.

## See also

- [Vectors and memory](../language/07-vectors-and-memory.md)
- [Lists and strings](05-lists-and-strings.md)
