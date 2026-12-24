# Packs

A pack holds several small numbers, called lanes, in one value. Packs come from a dialect designed for the vector registers of modern processors. In this compiler they are a compact way to store pairs of coordinates, small colour values and the like, with operators to read and replace each lane.

## The kinds of pack

| Constructor | Lanes | Each lane | Stored as |
|---|---|---|---|
| `PAIR(a, b)` | 2 | Signed 32-bit integer | One word |
| `QUAD(a, b, c, d)` | 4 | Signed 16-bit integer | One word |
| `OCT(a, ..., h)` | 8 | Signed 8-bit integer | One word |
| `FPAIR(a, b)` | 2 | 32-bit float | One word |
| `FQUAD(a, b, c, d)` | 4 | 32-bit float | A 128-bit vector value |
| `FOCT(a, ..., h)` | 8 | 32-bit float | A 256-bit vector value |

Lane 0 is in the lowest bits of the word. A lane value that does not fit is truncated to the lane's width, so `PAIR(1, #X100000001)` holds 1 and 1. Float lanes hold 32-bit floats, so they keep about seven significant digits.

### PAIR

```bcpl
PAIR(a, b)
```

`PAIR` packs two integers into one word, each as a signed 32-bit number.

### QUAD

```bcpl
QUAD(a, b, c, d)
```

`QUAD` packs four integers into one word, each as a signed 16-bit number.

### OCT

```bcpl
OCT(a, b, c, d, e, f, g, h)
```

`OCT` packs eight integers into one word, each as a signed 8-bit number, from -128 to 127.

### FPAIR

```bcpl
FPAIR(x, y)
```

`FPAIR` packs two floats into one word, each as a 32-bit float. The arguments must be floats.

### FQUAD

```bcpl
FQUAD(a, b, c, d)
```

`FQUAD` makes a vector value of four 32-bit floats. It is not a single word, so store it only in a variable or an object's field annotated `AS FQUAD`, and read its lanes with lane access.

### FOCT

```bcpl
FOCT(a, b, c, d, e, f, g, h)
```

`FOCT` makes a vector value of eight 32-bit floats, as `FQUAD` does for four.

## Lanes

### Lane access

```bcpl
p.|k|
p.|k| := value
```

`p.|k|` reads lane `k` of the pack `p`. An integer lane is sign-extended to a full word, and a float lane is widened to a 64-bit float. The lane number may be an expression. As a target of assignment, `p.|k| := value` replaces lane `k` and leaves the others unchanged. In that case `p` must be a variable or a field of an object.

The compiler reads the lanes according to the kind of pack it knows `p` to be. For a word whose kind it does not know, it reads `PAIR` lanes. Declare pack variables with a pack as their first value, or with an [`AS` annotation](02-values-and-types.md#as-annotations) such as `AS QUAD`.

```bcpl
LET START() BE $(
    LET p = PAIR(3, -4)
    LET q AS QUAD = QUAD(1, 2, 3, 4)
    WRITEF("%d %d*N", p.|0|, p.|1|)            // 3 -4
    q.|2| := 30
    WRITEF("%d %d %d %d*N", q.|0|, q.|1|, q.|2|, q.|3|)   // 1 2 30 4
$)
```

## Unpacking

A pack can be unpacked into variables in one step.

```bcpl
LET x, y = PAIR(10, 20)                  // x is 10, y is 20
FOREACH (x, y) IN points DO plot(x, y)  // each element of points is a PAIR
```

With several names and one value, `LET` assigns each name one lane, in order. `FOREACH` with names in brackets does the same for each element of a list or vector. See [LET](03-declarations.md#let) and [FOREACH](09-lists.md#foreach).

## Arithmetic on packs

The arithmetic operators treat a `PAIR`, `QUAD` or `OCT` as a single integer. On an `FPAIR`, `FQUAD` or `FOCT` they produce no useful result, because the compiler treats such a pack as a float, or converts its bits as if they were an integer. Adding two `PAIR`s with `+` adds the words, and a carry from lane 0 runs into lane 1. Work on the lanes one at a time, or use the routines [`PAIRWISE_ADD`](../library/03-arithmetic.md#pairwise_add), [`PAIRWISE_MIN`](../library/03-arithmetic.md#pairwise_min) and [`PAIRWISE_MAX`](../library/03-arithmetic.md#pairwise_max), which combine the two lanes of one `PAIR`.

## Vectors of packs

`PAIRS(n)`, `FPAIRS(n)`, `QUADS(n)`, `FQUADS(n)`, `OCTS(n)` and `FOCTS(n)` allocate vectors meant to hold packs. Each is the same as `GETVEC(n)`, with one word for each element. See [allocation](../library/04-allocation.md#pairs).

## See also

- [Values and types](02-values-and-types.md#packs)
- [Arithmetic](../library/03-arithmetic.md)
