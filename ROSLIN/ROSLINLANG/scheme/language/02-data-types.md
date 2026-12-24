# Data types

Scheme is dynamically typed, which means that values carry their types and variables do not. Any variable can hold any value, and a procedure checks the types of its arguments when it is called. In Chez Scheme's safe code, the default, a wrong type raises a condition of type `&assertion` rather than causing damage.

This chapter lists the types, the predicates that test for them, and the three equivalence procedures. The operations on each type are described in the library chapters.

## The types

| Type | Predicate | Written as | Operations |
|---|---|---|---|
| Boolean | [`boolean?`](#boolean) | `#t`, `#f` | [this chapter](#booleans) |
| Number | [`number?`](../library/01-numbers.md#number) | `42`, `1/3`, `2.5`, `1+2i` | [Numbers](../library/01-numbers.md) |
| Fixnum, flonum | [`fixnum?`](../library/02-fixnums-and-flonums.md#fixnum), [`flonum?`](../library/02-fixnums-and-flonums.md#flonum) | `42`, `2.5` | [Fixnums and flonums](../library/02-fixnums-and-flonums.md) |
| Character | [`char?`](../library/05-characters-and-strings.md#char) | `#\a` | [Characters and strings](../library/05-characters-and-strings.md) |
| String | [`string?`](../library/05-characters-and-strings.md#string) | `"text"` | [Characters and strings](../library/05-characters-and-strings.md) |
| Symbol | [`symbol?`](../library/04-symbols.md#symbol) | `'name` | [Symbols](../library/04-symbols.md) |
| Pair, list | [`pair?`](../library/03-pairs-and-lists.md#pair), [`list?`](../library/03-pairs-and-lists.md#list), [`null?`](../library/03-pairs-and-lists.md#null) | `(1 . 2)`, `(1 2)`, `()` | [Pairs and lists](../library/03-pairs-and-lists.md) |
| Vector | [`vector?`](../library/06-vectors.md#vector) | `#(1 2)` | [Vectors](../library/06-vectors.md) |
| Bytevector | [`bytevector?`](../library/07-bytevectors.md#bytevector) | `#vu8(1 2)` | [Bytevectors](../library/07-bytevectors.md) |
| fxvector, flvector, stencil vector | [`fxvector?`](../library/06-vectors.md#fxvector), [`flvector?`](../library/06-vectors.md#flvector), [`stencil-vector?`](../library/06-vectors.md#stencil-vector-1) | `#vfx(1)`, `#vfl(1.0)` | [Vectors](../library/06-vectors.md) |
| Box | [`box?`](../library/08-boxes-hashtables-and-enumerations.md#box-1) | `#&x` | [Boxes, hashtables and enumerations](../library/08-boxes-hashtables-and-enumerations.md) |
| Hashtable | [`hashtable?`](../library/08-boxes-hashtables-and-enumerations.md#hashtable) | none | [Boxes, hashtables and enumerations](../library/08-boxes-hashtables-and-enumerations.md) |
| Enumeration set | [`enum-set?`](../library/08-boxes-hashtables-and-enumerations.md#enum-set) | none | [Boxes, hashtables and enumerations](../library/08-boxes-hashtables-and-enumerations.md) |
| Procedure | [`procedure?`](05-procedures-and-continuations.md#procedure) | none | [Procedures and continuations](05-procedures-and-continuations.md) |
| Record | [`record?`](07-records.md#record) | `#[name ...]` | [Records](07-records.md) |
| Condition | [`condition?`](09-errors-and-conditions.md#condition-1) | none | [Errors and conditions](09-errors-and-conditions.md) |
| Port | [`port?`](../library/09-ports-and-transcoders.md#port) | none | [Ports and transcoders](../library/09-ports-and-transcoders.md) |
| Environment | [`environment?`](11-evaluation-and-environments.md#environment-1) | none | [Evaluation and environments](11-evaluation-and-environments.md) |
| Time, date | [`time?`](../library/13-time-and-dates.md#time), [`date?`](../library/13-time-and-dates.md#date) | none | [Time and dates](../library/13-time-and-dates.md) |
| End of file | [`eof-object?`](../library/09-ports-and-transcoders.md#eof-object-1) | `#!eof` | [Ports and transcoders](../library/09-ports-and-transcoders.md) |
| The unspecified value | none | none | [`void`](05-procedures-and-continuations.md#void) |

Every value has exactly one of these types, except that a fixnum is also a number, a list is made of pairs, and a condition is a record.

## Truth

Only `#f` is false. Every other value, including `0`, `""` and the empty list `()`, is true in `if`, `cond`, `and`, `or` and the rest.

## Numbers

Numbers form a tower. Integers are exact and of any size. Small ones are fixnums, which fit in a machine word, and larger ones are bignums. Exact ratios such as `1/3` represent fractions without rounding. Inexact reals are flonums, IEEE 754 double-precision numbers. Complex numbers have real and imaginary parts, both exact or both inexact. Arithmetic on exact numbers gives exact results. Inexact results come only from inexact arguments or from functions such as [`sqrt`](../library/01-numbers.md#sqrt) of a non-square.

## The unspecified value

Procedures called for their effect, such as [`display`](../library/10-reading-and-writing.md#display) and [`vector-set!`](../library/06-vectors.md#vector-set), return the unspecified value, which [`void`](05-procedures-and-continuations.md#void) also returns. The REPL does not show it.

## Mutability

Pairs, strings, vectors, bytevectors, boxes and hashtables are mutable unless made immutable. Literal constants in a program, such as a quoted list or a string in double quotes, must not be changed. Chez Scheme has immutable forms of vectors, strings, bytevectors and boxes, which raise a condition when changed.

## Equivalence

Scheme has three ways of testing whether two values are the same.

### `eq?`

```scheme
(eq? obj1 obj2)
```

`eq?` returns `#t` when its two arguments are the same object. It compares pointers, so it is the fastest test. Symbols with the same name, the empty list, booleans, characters and fixnums of equal value are always `eq?`. Whether two equal flonums, bignums or strings are `eq?` is unspecified.

Returns `#t` or `#f`.

```scheme
(eq? 'a 'a)                          ; => #t
(eq? (list 1) (list 1))              ; => #f
(eq? 100 100)                        ; => #t
```

See also: [`eqv?`](#eqv), [`equal?`](#equal).

### `eqv?`

```scheme
(eqv? obj1 obj2)
```

`eqv?` returns `#t` when its arguments are `eq?`, or are numbers of the same exactness that are numerically equal, or characters that are the same. It is the test used by `memv`, `assv` and `case` in R6RS.

Returns `#t` or `#f`.

```scheme
(eqv? 1.0 1.0)                       ; => #t
(eqv? 1 1.0)                         ; => #f
(eqv? "ab" "ab")                     ; => #f
```

See also: [`eq?`](#eq), [`equal?`](#equal).

### `equal?`

```scheme
(equal? obj1 obj2)
```

`equal?` returns `#t` when its arguments have the same structure and contents. Pairs and vectors are compared element by element, strings and bytevectors by their contents, and anything else with `eqv?`. It works on cyclic structures. Records are compared with `eq?` unless their type has an equality procedure.

Returns `#t` or `#f`.

```scheme
(equal? '(1 (2 #(3))) (list 1 (list 2 (vector 3))))   ; => #t
(equal? "ab" "ab")                   ; => #t
```

See also: [`eqv?`](#eqv), [`record-type-equal-procedure`](07-records.md#record-type-equal-procedure), [`equal-hash`](../library/08-boxes-hashtables-and-enumerations.md#equal-hash).

## Booleans

### `boolean?`

```scheme
(boolean? obj)
```

`boolean?` returns `#t` when `obj` is `#t` or `#f`.

Returns `#t` or `#f`.

```scheme
(boolean? '())                       ; => #f
```

See also: [`boolean=?`](#boolean-1), [`not`](#not).

### `not`

```scheme
(not obj)
```

`not` returns `#t` when `obj` is `#f`, and `#f` for anything else.

Returns `#t` or `#f`.

```scheme
(not 3)                              ; => #f
(not '())                            ; => #f
```

See also: [`boolean?`](#boolean).

### `boolean=?`

```scheme
(boolean=? bool1 bool2 bool3 ...)
```

`boolean=?` returns `#t` when all its arguments are booleans and are the same.

Returns `#t` or `#f`.

```scheme
(boolean=? #t #t #t)                 ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`boolean?`](#boolean).
