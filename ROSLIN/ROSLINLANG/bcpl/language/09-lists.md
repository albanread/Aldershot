# Lists

A list is a chain of cells. Each cell holds one value, the head, and the address of the next cell, the tail. The last cell's tail is 0, and the empty list is 0 itself. Lists suit collections that grow, and collections of strings that `JOIN` combines.

## The layout of a list

Each cell is 16 bytes, with the value in its first word and the next cell's address in its second.

```mermaid
flowchart LR
    xs["xs"] --> c1["10 | next"]
    c1 --> c2["20 | next"]
    c2 --> c3["30 | 0"]
```

A list value is the address of its first cell. Cells come from their own pool, in blocks of 16 KB that hold 1013 cells each, and a freed cell is returned to its block. A block whose cells are all free is returned to the system, except for one, which is kept for the next list.

## Making lists

### LIST

```bcpl
LIST(e1, e2, ...)
LIST()
```

`LIST` makes a new list of the given values, in order. A trailing comma is allowed. `LIST()` is the empty list, 0. The values may be of any kind: integers, floats, strings, vectors or other lists.

```bcpl
LET xs = LIST(10, 20, 30)
LET words = LIST("one", "two", "three")
```

### MANIFESTLIST

```bcpl
MANIFESTLIST(e1, e2, ...)
```

`MANIFESTLIST` makes a list exactly as `LIST` does. It marks a list that the program does not intend to change.

## Taking lists apart

### HD

```bcpl
HD xs
HD(xs)
```

`HD` returns the value in the first cell of `xs`. `HD` reads memory directly, so `HD` of the empty list reads address 0 and the program stops with a fault. The routine [`hd(xs)`](../library/05-lists-and-strings.md#hd), written in lower case, returns 0 for the empty list instead.

### TL

```bcpl
TL xs
TL(xs)
```

`TL` returns the rest of the list after its first cell, which is the address of the second cell, or 0. It does not copy anything, and the result shares the cells of `xs`. Like `HD`, it faults on the empty list. The routines `tl(xs)` and [`TAIL(xs)`](../library/05-lists-and-strings.md#tail) return 0 for the empty list.

### REST

```bcpl
REST xs
```

`REST` is the same as `TL`.

### LEN of a list

`LEN xs` counts the cells of a list by walking it, so it takes longer for a longer list. See [LEN](07-vectors-and-memory.md#len).

```bcpl
LET START() BE $(
    LET xs = LIST(3, 1, 4, 1, 5)
    WRITEF("first %d, second %d, length %d*N", HD xs, HD TL xs, LEN xs)
$)
```

## Walking a list

### FOREACH

```bcpl
FOREACH name IN list DO statement
FOREACH (name1, name2, ...) IN list DO statement
```

`FOREACH` runs its statement once for each cell of the list, with `name` set to the cell's value, from the first cell to the last. It also walks a vector, from `v!0` to `v!(LEN(v) - 1)`. The compiler decides between the two from what it knows about the collection. A collection made by `LIST`, `TAIL` or `CONCAT` is known to be a list. The operators `TL` and `REST` do not pass the hint on, so `FOREACH x IN TL xs` and `LEN TL xs` treat the rest of the list as a vector and go wrong. Store the rest in a variable annotated `AS LIST` first, or use `TAIL(xs)`. A variable is known to hold a list when its first value is one, so declare a list variable with `LET xs = LIST()` or annotate it `AS LIST`. A variable whose first value is 0 is taken to be a vector, and `FOREACH` then walks it wrongly.

The bracketed form is for a list of [packs](10-packs.md). Each value is split into its lanes, one name for each lane.

```bcpl
LET START() BE $(
    LET total = 0
    FOREACH x IN LIST(1, 2, 3, 4) DO total := total + x
    WRITEF("total %d*N", total)

    FOREACH (x, y) IN LIST(PAIR(1, 2), PAIR(3, 4)) DO
        WRITEF("(%d, %d)*N", x, y)
$)
```

The same walk can be written by hand:

```bcpl
LET p = xs
UNTIL p = 0 DO $( WRITEF("%d*N", HD p); p := TL p $)
```

## Changing lists

These built-in routines build and join lists. [Lists and strings](../library/05-lists-and-strings.md) describes them fully.

| Routine | Result |
|---|---|
| `APND(xs, v)` | `xs` with a new cell holding `v` added at its end |
| `CONCAT(xs, ys)` | A copy of the cells of `xs` followed by the cells of `ys` |
| `JOIN(xs, sep)` | One string: the strings of `xs` with `sep` between them |

`APND` walks to the end of the list each time, so building a long list with `APND` takes time in proportion to the square of its length. When order permits, build the list with `LIST`, or add new cells at the front by hand.

```bcpl
LET START() BE $(
    LET xs = LIST()                   // known to be a list
    FOR i = 1 TO 5 DO xs := APND(xs, i * i)
    FOREACH x IN xs DO WRITEF("%d ", x)
    NEWLINE()
    FREELIST xs
$)
```

## Freeing lists

### FREELIST

```bcpl
FREELIST xs
FREELIST(xs)
```

`FREELIST` returns every cell of the list to the pool of cells. It does not free the values in the cells. After `FREELIST`, do not use the list.

Lists share cells. `TL xs` is part of `xs`, and the result of `CONCAT(xs, ys)` ends with the cells of `ys`. Free a list only when no other list still uses its cells, and free each cell only once.

The pool knows which cells are free. A `FREELIST` that finds a cell that is already free, because the list was freed before or shares cells with a list freed before, stops the program before it changes that cell:

| Message | Cause |
|---|---|
| `BCPL: the program stopped: FREELIST: the list cell at &... was freed already (...)` | A list freed twice, or one that shares cells with a list freed before |
| `BCPL: the program stopped: FREELIST: &... is not a list cell` | Something that is not a list, such as a vector |

The pool cannot detect a list that is freed while another list that shares its cells is still in use, or a freed cell that has already been given to a new list. In those cases the other list's cells are reused, and its contents change unexpectedly.

## See also

- [Lists and strings](../library/05-lists-and-strings.md)
- [Packs](10-packs.md)
- [Statements](05-statements.md#foreach)
