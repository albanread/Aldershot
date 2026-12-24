# Bytevectors

A bytevector is a block of bytes. Bytevectors hold binary data: file contents, network packets, image pixels, and the buffers that RISC OS SWIs fill. Multi-byte integers and floating-point numbers can be read and written at any byte offset, in big-endian or little-endian order. ROSLIN's `aarch64` and `x86_64` machines are little-endian.

## Bytevectors

### `bytevector?`

```scheme
(bytevector? obj)
```

`bytevector?` returns `#t` when `obj` is a bytevector, which is a block of bytes, each from 0 to 255.

Returns `#t` or `#f`.

```scheme
(bytevector? #vu8(1 2))              ; => #t
```

See also: [`make-bytevector`](#make-bytevector).

### `mutable-bytevector?`

```scheme
(mutable-bytevector? obj)
```

`mutable-bytevector?` returns `#t` when `obj` is a bytevector that can be changed.

Returns `#t` or `#f`.

```scheme
(mutable-bytevector? (make-bytevector 1))   ; => #t
```

See also: [`immutable-bytevector?`](#immutable-bytevector).

### `immutable-bytevector?`

```scheme
(immutable-bytevector? obj)
```

`immutable-bytevector?` returns `#t` when `obj` is an immutable bytevector.

Returns `#t` or `#f`.

```scheme
(immutable-bytevector? (bytevector->immutable-bytevector #vu8(1)))   ; => #t
```

See also: [`bytevector->immutable-bytevector`](#bytevector-immutable-bytevector).

### `make-bytevector`

```scheme
(make-bytevector n)
(make-bytevector n fill)
```

`make-bytevector` returns a new bytevector of `n` bytes, each `fill`, which may be from -128 to 255. Without `fill` the contents are unspecified.

Returns a bytevector.

```scheme
(make-bytevector 4 0)                ; => #vu8(0 0 0 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bytevector`](#bytevector-1), [`bytevector-fill!`](#bytevector-fill).

### `make-immobile-bytevector`

```scheme
(make-immobile-bytevector n)
(make-immobile-bytevector n fill)
```

`make-immobile-bytevector` is like `make-bytevector`, but the collector never moves the bytevector, so its address may be passed to foreign code.

Returns a bytevector.

```scheme
(make-immobile-bytevector 256 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-bytevector`](#make-bytevector), [`object->reference-address`](#object-reference-address).

### `bytevector`

```scheme
(bytevector fill ...)
```

`bytevector` returns a new bytevector of its arguments, each from -128 to 255.

Returns a bytevector.

```scheme
(bytevector 1 2 255)                 ; => #vu8(1 2 255)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-bytevector`](#make-bytevector), [`u8-list->bytevector`](#u8-list-bytevector).

### `bytevector-length`

```scheme
(bytevector-length bytevector)
```

`bytevector-length` returns the number of bytes in a bytevector.

Returns a non-negative exact integer.

```scheme
(bytevector-length #vu8(1 2 3))      ; => 3
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-bytevector`](#make-bytevector).

### `bytevector=?`

```scheme
(bytevector=? bytevector1 bytevector2)
```

`bytevector=?` returns `#t` when two bytevectors have the same length and contents.

Returns `#t` or `#f`.

```scheme
(bytevector=? #vu8(1 2) (bytevector 1 2))   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`equal?`](../language/02-data-types.md#equal).

### `bytevector-fill!`

```scheme
(bytevector-fill! bytevector fill)
```

`bytevector-fill!` stores `fill` in every byte of a mutable bytevector.

Returns an unspecified value.

```scheme
(define b (make-bytevector 3))
(bytevector-fill! b 255)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-bytevector`](#make-bytevector).

### `bytevector-copy`

```scheme
(bytevector-copy bytevector)
```

`bytevector-copy` returns a new bytevector with the same contents.

Returns a bytevector.

```scheme
(bytevector-copy #vu8(1 2))          ; => #vu8(1 2)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bytevector-copy!`](#bytevector-copy-1).

### `bytevector-copy!`

```scheme
(bytevector-copy! src src-start dst dst-start n)
```

`bytevector-copy!` copies `n` bytes of `src`, from `src-start`, into `dst` from `dst-start`. The ranges may overlap.

Returns an unspecified value.

```scheme
(define d (make-bytevector 4 0))
(bytevector-copy! #vu8(9 8) 0 d 1 2)
d                                    ; => #vu8(0 9 8 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bytevector-copy`](#bytevector-copy).

### `bytevector-truncate!`

```scheme
(bytevector-truncate! bytevector n)
```

`bytevector-truncate!` shortens a mutable bytevector to its first `n` bytes, in place, and returns it. The `riscos` library uses it to shorten a SWI's buffer to the length the SWI reported.

Returns a bytevector.

```scheme
(define b (bytevector 1 2 3 4))
(bytevector-truncate! b 2)           ; => #vu8(1 2)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string-truncate!`](05-characters-and-strings.md#string-truncate).

### `bytevector->immutable-bytevector`

```scheme
(bytevector->immutable-bytevector bytevector)
```

`bytevector->immutable-bytevector` returns an immutable bytevector with the same contents, or the bytevector itself when it is already immutable.

Returns an immutable bytevector.

```scheme
(bytevector->immutable-bytevector (bytevector 1 2))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`immutable-bytevector?`](#immutable-bytevector).

## Bytes

### `bytevector-u8-ref`

```scheme
(bytevector-u8-ref bytevector index)
```

`bytevector-u8-ref` returns the byte at `index`, as an unsigned integer from 0 to 255.

Returns an octet, 0 to 255.

```scheme
(bytevector-u8-ref #vu8(10 255) 1)   ; => 255
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bytevector-u8-set!`](#bytevector-u8-set), [`bytevector-s8-ref`](#bytevector-s8-ref).

### `bytevector-s8-ref`

```scheme
(bytevector-s8-ref bytevector index)
```

`bytevector-s8-ref` returns the byte at `index`, as a signed integer from -128 to 127.

Returns an integer from -128 to 127.

```scheme
(bytevector-s8-ref #vu8(255) 0)      ; => -1
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bytevector-u8-ref`](#bytevector-u8-ref).

### `bytevector-u8-set!`

```scheme
(bytevector-u8-set! bytevector index octet)
```

`bytevector-u8-set!` stores an unsigned byte, 0 to 255, at `index`.

Returns an unspecified value.

```scheme
(define b (make-bytevector 2 0))
(bytevector-u8-set! b 0 200)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bytevector-u8-ref`](#bytevector-u8-ref).

### `bytevector-s8-set!`

```scheme
(bytevector-s8-set! bytevector index byte)
```

`bytevector-s8-set!` stores a signed byte, -128 to 127, at `index`.

Returns an unspecified value.

```scheme
(define b (make-bytevector 1))
(bytevector-s8-set! b 0 -1)
(bytevector-u8-ref b 0)              ; => 255
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bytevector-s8-ref`](#bytevector-s8-ref).

### `bytevector->u8-list`

```scheme
(bytevector->u8-list bytevector)
```

`bytevector->u8-list` returns a list of the bytes of a bytevector, as unsigned integers.

Returns a list.

```scheme
(bytevector->u8-list #vu8(1 2))      ; => (1 2)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`u8-list->bytevector`](#u8-list-bytevector).

### `bytevector->s8-list`

```scheme
(bytevector->s8-list bytevector)
```

`bytevector->s8-list` returns a list of the bytes of a bytevector, as signed integers.

Returns a list.

```scheme
(bytevector->s8-list #vu8(255 1))    ; => (-1 1)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`s8-list->bytevector`](#s8-list-bytevector).

### `u8-list->bytevector`

```scheme
(u8-list->bytevector list)
```

`u8-list->bytevector` returns a new bytevector of the unsigned bytes in `list`.

Returns a bytevector.

```scheme
(u8-list->bytevector '(72 105))      ; => #vu8(72 105)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bytevector->u8-list`](#bytevector-u8-list).

### `s8-list->bytevector`

```scheme
(s8-list->bytevector list)
```

`s8-list->bytevector` returns a new bytevector of the signed bytes in `list`.

Returns a bytevector.

```scheme
(s8-list->bytevector '(-1 0))        ; => #vu8(255 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bytevector->s8-list`](#bytevector-s8-list).

## Byte order

### `endianness`

```scheme
(endianness symbol)
```

`endianness` checks at expansion time that `symbol` is `big` or `little`, and returns that symbol. It names the byte order of the bytevector procedures that take one.

Returns the symbol.

```scheme
(endianness little)                  ; => little
```

Errors: Any other symbol is a syntax violation.

See also: [`native-endianness`](#native-endianness), [`bytevector-u16-ref`](#bytevector-u16-ref).

### `native-endianness`

```scheme
(native-endianness)
```

`native-endianness` returns the machine's byte order, which is `little` on ROSLIN's `aarch64` and `x86_64` machines.

Returns a symbol.

```scheme
(native-endianness)                  ; => little
```

See also: [`endianness`](#endianness).

## Integers of any size

### `bytevector-uint-ref`

```scheme
(bytevector-uint-ref bytevector index endianness size)
```

`bytevector-uint-ref` reads the unsigned integer of `size` bytes that starts at `index`, in the given byte order.

Returns a non-negative exact integer.

```scheme
(bytevector-uint-ref #vu8(1 0 0) 0 (endianness little) 3)   ; => 1
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bytevector-sint-ref`](#bytevector-sint-ref), [`bytevector-uint-set!`](#bytevector-uint-set).

### `bytevector-sint-ref`

```scheme
(bytevector-sint-ref bytevector index endianness size)
```

`bytevector-sint-ref` reads the two's-complement signed integer of `size` bytes that starts at `index`.

Returns an exact integer.

```scheme
(bytevector-sint-ref #vu8(255 255) 0 (endianness big) 2)   ; => -1
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bytevector-uint-ref`](#bytevector-uint-ref).

### `bytevector-uint-set!`

```scheme
(bytevector-uint-set! bytevector index n endianness size)
```

`bytevector-uint-set!` stores the unsigned integer `n` in `size` bytes starting at `index`.

Returns an unspecified value.

```scheme
(define b (make-bytevector 3 0))
(bytevector-uint-set! b 0 65536 (endianness big) 3)
b                                    ; => #vu8(1 0 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bytevector-uint-ref`](#bytevector-uint-ref).

### `bytevector-sint-set!`

```scheme
(bytevector-sint-set! bytevector index n endianness size)
```

`bytevector-sint-set!` stores the signed integer `n` in `size` bytes starting at `index`.

Returns an unspecified value.

```scheme
(define b (make-bytevector 2 0))
(bytevector-sint-set! b 0 -2 (endianness little) 2)
b                                    ; => #vu8(254 255)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bytevector-sint-ref`](#bytevector-sint-ref).

### `bytevector->uint-list`

```scheme
(bytevector->uint-list bytevector endianness size)
```

`bytevector->uint-list` reads the bytevector as a sequence of unsigned integers of `size` bytes each, and returns them as a list. The length must be a multiple of `size`.

Returns a list.

```scheme
(bytevector->uint-list #vu8(1 0 2 0) (endianness little) 2)   ; => (1 2)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`uint-list->bytevector`](#uint-list-bytevector).

### `bytevector->sint-list`

```scheme
(bytevector->sint-list bytevector endianness size)
```

`bytevector->sint-list` reads the bytevector as a sequence of signed integers of `size` bytes each.

Returns a list.

```scheme
(bytevector->sint-list #vu8(255 255) (endianness big) 2)   ; => (-1)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`sint-list->bytevector`](#sint-list-bytevector).

### `uint-list->bytevector`

```scheme
(uint-list->bytevector list endianness size)
```

`uint-list->bytevector` returns a new bytevector holding the unsigned integers of `list`, each in `size` bytes.

Returns a bytevector.

```scheme
(uint-list->bytevector '(1 2) (endianness big) 2)   ; => #vu8(0 1 0 2)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bytevector->uint-list`](#bytevector-uint-list).

### `sint-list->bytevector`

```scheme
(sint-list->bytevector list endianness size)
```

`sint-list->bytevector` returns a new bytevector holding the signed integers of `list`, each in `size` bytes.

Returns a bytevector.

```scheme
(sint-list->bytevector '(-1) (endianness big) 2)   ; => #vu8(255 255)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bytevector->sint-list`](#bytevector-sint-list).

## Integers of fixed size

#### `bytevector-u16-ref`

```scheme
(bytevector-u16-ref bytevector index endianness)
```

`bytevector-u16-ref` reads the unsigned 16-bit integer held in the 2 bytes of `bytevector` that start at `index`.

`endianness` is the symbol `big` or `little`, as `(endianness big)` returns.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |
| `endianness` | the byte order, `big` or `little` |

Returns an exact integer in the range 0 to 2^16-1.

```scheme
(define b (make-bytevector 8 0))
(bytevector-u8-set! b 0 1)
(bytevector-u16-ref b 0 (endianness little))   ; => 1
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-u16-set!`](#bytevector-u16-set), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-s16-ref`

```scheme
(bytevector-s16-ref bytevector index endianness)
```

`bytevector-s16-ref` reads the two's-complement signed 16-bit integer held in the 2 bytes of `bytevector` that start at `index`.

`endianness` is the symbol `big` or `little`, as `(endianness big)` returns.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |
| `endianness` | the byte order, `big` or `little` |

Returns an exact integer in the range -2^15 to 2^15-1.

```scheme
(define b (make-bytevector 8 0))
(bytevector-u8-set! b 0 1)
(bytevector-s16-ref b 0 (endianness little))   ; => 1
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-s16-set!`](#bytevector-s16-set), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-u16-set!`

```scheme
(bytevector-u16-set! bytevector index n endianness)
```

`bytevector-u16-set!` stores `n`, an unsigned 16-bit integer, in the 2 bytes of `bytevector` that start at `index`.

`endianness` is the symbol `big` or `little`, as `(endianness big)` returns.

`n` must lie in the range 0 to 2^16-1.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |
| `n` | the integer to store |
| `endianness` | the byte order, `big` or `little` |

Returns an unspecified value.

```scheme
(define b (make-bytevector 8 0))
(bytevector-u16-set! b 0 258 (endianness big))
(bytevector-u8-ref b 1)   ; => 2
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-u16-ref`](#bytevector-u16-ref), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-s16-set!`

```scheme
(bytevector-s16-set! bytevector index n endianness)
```

`bytevector-s16-set!` stores `n`, a two's-complement signed 16-bit integer, in the 2 bytes of `bytevector` that start at `index`.

`endianness` is the symbol `big` or `little`, as `(endianness big)` returns.

`n` must lie in the range -2^15 to 2^15-1.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |
| `n` | the integer to store |
| `endianness` | the byte order, `big` or `little` |

Returns an unspecified value.

```scheme
(define b (make-bytevector 8 0))
(bytevector-s16-set! b 0 258 (endianness big))
(bytevector-u8-ref b 1)   ; => 2
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-s16-ref`](#bytevector-s16-ref), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-u16-native-ref`

```scheme
(bytevector-u16-native-ref bytevector index)
```

`bytevector-u16-native-ref` reads the unsigned 16-bit integer held in the 2 bytes of `bytevector` that start at `index`.

The bytes are taken in the machine's native order, which is little-endian on ROSLIN's `aarch64` and `x86_64` machines. `index` must be a multiple of 2.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |

Returns an exact integer in the range 0 to 2^16-1.

```scheme
(define b (make-bytevector 8 0))
(bytevector-u8-set! b 0 1)
(bytevector-u16-native-ref b 0)   ; => 1
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-u16-native-set!`](#bytevector-u16-native-set), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-s16-native-ref`

```scheme
(bytevector-s16-native-ref bytevector index)
```

`bytevector-s16-native-ref` reads the two's-complement signed 16-bit integer held in the 2 bytes of `bytevector` that start at `index`.

The bytes are taken in the machine's native order, which is little-endian on ROSLIN's `aarch64` and `x86_64` machines. `index` must be a multiple of 2.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |

Returns an exact integer in the range -2^15 to 2^15-1.

```scheme
(define b (make-bytevector 8 0))
(bytevector-u8-set! b 0 1)
(bytevector-s16-native-ref b 0)   ; => 1
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-s16-native-set!`](#bytevector-s16-native-set), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-u16-native-set!`

```scheme
(bytevector-u16-native-set! bytevector index n)
```

`bytevector-u16-native-set!` stores `n`, an unsigned 16-bit integer, in the 2 bytes of `bytevector` that start at `index`.

The bytes are taken in the machine's native order, which is little-endian on ROSLIN's `aarch64` and `x86_64` machines. `index` must be a multiple of 2.

`n` must lie in the range 0 to 2^16-1.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |
| `n` | the integer to store |

Returns an unspecified value.

```scheme
(define b (make-bytevector 8 0))
(bytevector-u16-native-set! b 0 258)
(bytevector-u8-ref b 0)   ; => 2
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-u16-native-ref`](#bytevector-u16-native-ref), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-s16-native-set!`

```scheme
(bytevector-s16-native-set! bytevector index n)
```

`bytevector-s16-native-set!` stores `n`, a two's-complement signed 16-bit integer, in the 2 bytes of `bytevector` that start at `index`.

The bytes are taken in the machine's native order, which is little-endian on ROSLIN's `aarch64` and `x86_64` machines. `index` must be a multiple of 2.

`n` must lie in the range -2^15 to 2^15-1.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |
| `n` | the integer to store |

Returns an unspecified value.

```scheme
(define b (make-bytevector 8 0))
(bytevector-s16-native-set! b 0 258)
(bytevector-u8-ref b 0)   ; => 2
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-s16-native-ref`](#bytevector-s16-native-ref), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-u24-ref`

```scheme
(bytevector-u24-ref bytevector index endianness)
```

`bytevector-u24-ref` reads the unsigned 24-bit integer held in the 3 bytes of `bytevector` that start at `index`.

`endianness` is the symbol `big` or `little`. This width is a Chez Scheme extension to the R6RS set.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |
| `endianness` | the byte order, `big` or `little` |

Returns an exact integer in the range 0 to 2^24-1.

```scheme
(define b (make-bytevector 8 0))
(bytevector-u8-set! b 0 1)
(bytevector-u24-ref b 0 (endianness little))   ; => 1
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-u24-set!`](#bytevector-u24-set), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-s24-ref`

```scheme
(bytevector-s24-ref bytevector index endianness)
```

`bytevector-s24-ref` reads the two's-complement signed 24-bit integer held in the 3 bytes of `bytevector` that start at `index`.

`endianness` is the symbol `big` or `little`. This width is a Chez Scheme extension to the R6RS set.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |
| `endianness` | the byte order, `big` or `little` |

Returns an exact integer in the range -2^23 to 2^23-1.

```scheme
(define b (make-bytevector 8 0))
(bytevector-u8-set! b 0 1)
(bytevector-s24-ref b 0 (endianness little))   ; => 1
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-s24-set!`](#bytevector-s24-set), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-u24-set!`

```scheme
(bytevector-u24-set! bytevector index n endianness)
```

`bytevector-u24-set!` stores `n`, an unsigned 24-bit integer, in the 3 bytes of `bytevector` that start at `index`.

`endianness` is the symbol `big` or `little`. This width is a Chez Scheme extension to the R6RS set.

`n` must lie in the range 0 to 2^24-1.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |
| `n` | the integer to store |
| `endianness` | the byte order, `big` or `little` |

Returns an unspecified value.

```scheme
(define b (make-bytevector 8 0))
(bytevector-u24-set! b 0 258 (endianness big))
(bytevector-u8-ref b 2)   ; => 2
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-u24-ref`](#bytevector-u24-ref), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-s24-set!`

```scheme
(bytevector-s24-set! bytevector index n endianness)
```

`bytevector-s24-set!` stores `n`, a two's-complement signed 24-bit integer, in the 3 bytes of `bytevector` that start at `index`.

`endianness` is the symbol `big` or `little`. This width is a Chez Scheme extension to the R6RS set.

`n` must lie in the range -2^23 to 2^23-1.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |
| `n` | the integer to store |
| `endianness` | the byte order, `big` or `little` |

Returns an unspecified value.

```scheme
(define b (make-bytevector 8 0))
(bytevector-s24-set! b 0 258 (endianness big))
(bytevector-u8-ref b 2)   ; => 2
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-s24-ref`](#bytevector-s24-ref), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-u32-ref`

```scheme
(bytevector-u32-ref bytevector index endianness)
```

`bytevector-u32-ref` reads the unsigned 32-bit integer held in the 4 bytes of `bytevector` that start at `index`.

`endianness` is the symbol `big` or `little`, as `(endianness big)` returns.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |
| `endianness` | the byte order, `big` or `little` |

Returns an exact integer in the range 0 to 2^32-1.

```scheme
(define b (make-bytevector 8 0))
(bytevector-u8-set! b 0 1)
(bytevector-u32-ref b 0 (endianness little))   ; => 1
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-u32-set!`](#bytevector-u32-set), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-s32-ref`

```scheme
(bytevector-s32-ref bytevector index endianness)
```

`bytevector-s32-ref` reads the two's-complement signed 32-bit integer held in the 4 bytes of `bytevector` that start at `index`.

`endianness` is the symbol `big` or `little`, as `(endianness big)` returns.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |
| `endianness` | the byte order, `big` or `little` |

Returns an exact integer in the range -2^31 to 2^31-1.

```scheme
(define b (make-bytevector 8 0))
(bytevector-u8-set! b 0 1)
(bytevector-s32-ref b 0 (endianness little))   ; => 1
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-s32-set!`](#bytevector-s32-set), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-u32-set!`

```scheme
(bytevector-u32-set! bytevector index n endianness)
```

`bytevector-u32-set!` stores `n`, an unsigned 32-bit integer, in the 4 bytes of `bytevector` that start at `index`.

`endianness` is the symbol `big` or `little`, as `(endianness big)` returns.

`n` must lie in the range 0 to 2^32-1.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |
| `n` | the integer to store |
| `endianness` | the byte order, `big` or `little` |

Returns an unspecified value.

```scheme
(define b (make-bytevector 8 0))
(bytevector-u32-set! b 0 258 (endianness big))
(bytevector-u8-ref b 3)   ; => 2
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-u32-ref`](#bytevector-u32-ref), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-s32-set!`

```scheme
(bytevector-s32-set! bytevector index n endianness)
```

`bytevector-s32-set!` stores `n`, a two's-complement signed 32-bit integer, in the 4 bytes of `bytevector` that start at `index`.

`endianness` is the symbol `big` or `little`, as `(endianness big)` returns.

`n` must lie in the range -2^31 to 2^31-1.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |
| `n` | the integer to store |
| `endianness` | the byte order, `big` or `little` |

Returns an unspecified value.

```scheme
(define b (make-bytevector 8 0))
(bytevector-s32-set! b 0 258 (endianness big))
(bytevector-u8-ref b 3)   ; => 2
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-s32-ref`](#bytevector-s32-ref), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-u32-native-ref`

```scheme
(bytevector-u32-native-ref bytevector index)
```

`bytevector-u32-native-ref` reads the unsigned 32-bit integer held in the 4 bytes of `bytevector` that start at `index`.

The bytes are taken in the machine's native order, which is little-endian on ROSLIN's `aarch64` and `x86_64` machines. `index` must be a multiple of 4.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |

Returns an exact integer in the range 0 to 2^32-1.

```scheme
(define b (make-bytevector 8 0))
(bytevector-u8-set! b 0 1)
(bytevector-u32-native-ref b 0)   ; => 1
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-u32-native-set!`](#bytevector-u32-native-set), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-s32-native-ref`

```scheme
(bytevector-s32-native-ref bytevector index)
```

`bytevector-s32-native-ref` reads the two's-complement signed 32-bit integer held in the 4 bytes of `bytevector` that start at `index`.

The bytes are taken in the machine's native order, which is little-endian on ROSLIN's `aarch64` and `x86_64` machines. `index` must be a multiple of 4.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |

Returns an exact integer in the range -2^31 to 2^31-1.

```scheme
(define b (make-bytevector 8 0))
(bytevector-u8-set! b 0 1)
(bytevector-s32-native-ref b 0)   ; => 1
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-s32-native-set!`](#bytevector-s32-native-set), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-u32-native-set!`

```scheme
(bytevector-u32-native-set! bytevector index n)
```

`bytevector-u32-native-set!` stores `n`, an unsigned 32-bit integer, in the 4 bytes of `bytevector` that start at `index`.

The bytes are taken in the machine's native order, which is little-endian on ROSLIN's `aarch64` and `x86_64` machines. `index` must be a multiple of 4.

`n` must lie in the range 0 to 2^32-1.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |
| `n` | the integer to store |

Returns an unspecified value.

```scheme
(define b (make-bytevector 8 0))
(bytevector-u32-native-set! b 0 258)
(bytevector-u8-ref b 0)   ; => 2
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-u32-native-ref`](#bytevector-u32-native-ref), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-s32-native-set!`

```scheme
(bytevector-s32-native-set! bytevector index n)
```

`bytevector-s32-native-set!` stores `n`, a two's-complement signed 32-bit integer, in the 4 bytes of `bytevector` that start at `index`.

The bytes are taken in the machine's native order, which is little-endian on ROSLIN's `aarch64` and `x86_64` machines. `index` must be a multiple of 4.

`n` must lie in the range -2^31 to 2^31-1.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |
| `n` | the integer to store |

Returns an unspecified value.

```scheme
(define b (make-bytevector 8 0))
(bytevector-s32-native-set! b 0 258)
(bytevector-u8-ref b 0)   ; => 2
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-s32-native-ref`](#bytevector-s32-native-ref), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-u40-ref`

```scheme
(bytevector-u40-ref bytevector index endianness)
```

`bytevector-u40-ref` reads the unsigned 40-bit integer held in the 5 bytes of `bytevector` that start at `index`.

`endianness` is the symbol `big` or `little`. This width is a Chez Scheme extension to the R6RS set.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |
| `endianness` | the byte order, `big` or `little` |

Returns an exact integer in the range 0 to 2^40-1.

```scheme
(define b (make-bytevector 8 0))
(bytevector-u8-set! b 0 1)
(bytevector-u40-ref b 0 (endianness little))   ; => 1
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-u40-set!`](#bytevector-u40-set), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-s40-ref`

```scheme
(bytevector-s40-ref bytevector index endianness)
```

`bytevector-s40-ref` reads the two's-complement signed 40-bit integer held in the 5 bytes of `bytevector` that start at `index`.

`endianness` is the symbol `big` or `little`. This width is a Chez Scheme extension to the R6RS set.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |
| `endianness` | the byte order, `big` or `little` |

Returns an exact integer in the range -2^39 to 2^39-1.

```scheme
(define b (make-bytevector 8 0))
(bytevector-u8-set! b 0 1)
(bytevector-s40-ref b 0 (endianness little))   ; => 1
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-s40-set!`](#bytevector-s40-set), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-u40-set!`

```scheme
(bytevector-u40-set! bytevector index n endianness)
```

`bytevector-u40-set!` stores `n`, an unsigned 40-bit integer, in the 5 bytes of `bytevector` that start at `index`.

`endianness` is the symbol `big` or `little`. This width is a Chez Scheme extension to the R6RS set.

`n` must lie in the range 0 to 2^40-1.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |
| `n` | the integer to store |
| `endianness` | the byte order, `big` or `little` |

Returns an unspecified value.

```scheme
(define b (make-bytevector 8 0))
(bytevector-u40-set! b 0 258 (endianness big))
(bytevector-u8-ref b 4)   ; => 2
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-u40-ref`](#bytevector-u40-ref), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-s40-set!`

```scheme
(bytevector-s40-set! bytevector index n endianness)
```

`bytevector-s40-set!` stores `n`, a two's-complement signed 40-bit integer, in the 5 bytes of `bytevector` that start at `index`.

`endianness` is the symbol `big` or `little`. This width is a Chez Scheme extension to the R6RS set.

`n` must lie in the range -2^39 to 2^39-1.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |
| `n` | the integer to store |
| `endianness` | the byte order, `big` or `little` |

Returns an unspecified value.

```scheme
(define b (make-bytevector 8 0))
(bytevector-s40-set! b 0 258 (endianness big))
(bytevector-u8-ref b 4)   ; => 2
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-s40-ref`](#bytevector-s40-ref), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-u48-ref`

```scheme
(bytevector-u48-ref bytevector index endianness)
```

`bytevector-u48-ref` reads the unsigned 48-bit integer held in the 6 bytes of `bytevector` that start at `index`.

`endianness` is the symbol `big` or `little`. This width is a Chez Scheme extension to the R6RS set.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |
| `endianness` | the byte order, `big` or `little` |

Returns an exact integer in the range 0 to 2^48-1.

```scheme
(define b (make-bytevector 8 0))
(bytevector-u8-set! b 0 1)
(bytevector-u48-ref b 0 (endianness little))   ; => 1
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-u48-set!`](#bytevector-u48-set), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-s48-ref`

```scheme
(bytevector-s48-ref bytevector index endianness)
```

`bytevector-s48-ref` reads the two's-complement signed 48-bit integer held in the 6 bytes of `bytevector` that start at `index`.

`endianness` is the symbol `big` or `little`. This width is a Chez Scheme extension to the R6RS set.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |
| `endianness` | the byte order, `big` or `little` |

Returns an exact integer in the range -2^47 to 2^47-1.

```scheme
(define b (make-bytevector 8 0))
(bytevector-u8-set! b 0 1)
(bytevector-s48-ref b 0 (endianness little))   ; => 1
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-s48-set!`](#bytevector-s48-set), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-u48-set!`

```scheme
(bytevector-u48-set! bytevector index n endianness)
```

`bytevector-u48-set!` stores `n`, an unsigned 48-bit integer, in the 6 bytes of `bytevector` that start at `index`.

`endianness` is the symbol `big` or `little`. This width is a Chez Scheme extension to the R6RS set.

`n` must lie in the range 0 to 2^48-1.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |
| `n` | the integer to store |
| `endianness` | the byte order, `big` or `little` |

Returns an unspecified value.

```scheme
(define b (make-bytevector 8 0))
(bytevector-u48-set! b 0 258 (endianness big))
(bytevector-u8-ref b 5)   ; => 2
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-u48-ref`](#bytevector-u48-ref), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-s48-set!`

```scheme
(bytevector-s48-set! bytevector index n endianness)
```

`bytevector-s48-set!` stores `n`, a two's-complement signed 48-bit integer, in the 6 bytes of `bytevector` that start at `index`.

`endianness` is the symbol `big` or `little`. This width is a Chez Scheme extension to the R6RS set.

`n` must lie in the range -2^47 to 2^47-1.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |
| `n` | the integer to store |
| `endianness` | the byte order, `big` or `little` |

Returns an unspecified value.

```scheme
(define b (make-bytevector 8 0))
(bytevector-s48-set! b 0 258 (endianness big))
(bytevector-u8-ref b 5)   ; => 2
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-s48-ref`](#bytevector-s48-ref), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-u56-ref`

```scheme
(bytevector-u56-ref bytevector index endianness)
```

`bytevector-u56-ref` reads the unsigned 56-bit integer held in the 7 bytes of `bytevector` that start at `index`.

`endianness` is the symbol `big` or `little`. This width is a Chez Scheme extension to the R6RS set.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |
| `endianness` | the byte order, `big` or `little` |

Returns an exact integer in the range 0 to 2^56-1.

```scheme
(define b (make-bytevector 8 0))
(bytevector-u8-set! b 0 1)
(bytevector-u56-ref b 0 (endianness little))   ; => 1
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-u56-set!`](#bytevector-u56-set), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-s56-ref`

```scheme
(bytevector-s56-ref bytevector index endianness)
```

`bytevector-s56-ref` reads the two's-complement signed 56-bit integer held in the 7 bytes of `bytevector` that start at `index`.

`endianness` is the symbol `big` or `little`. This width is a Chez Scheme extension to the R6RS set.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |
| `endianness` | the byte order, `big` or `little` |

Returns an exact integer in the range -2^55 to 2^55-1.

```scheme
(define b (make-bytevector 8 0))
(bytevector-u8-set! b 0 1)
(bytevector-s56-ref b 0 (endianness little))   ; => 1
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-s56-set!`](#bytevector-s56-set), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-u56-set!`

```scheme
(bytevector-u56-set! bytevector index n endianness)
```

`bytevector-u56-set!` stores `n`, an unsigned 56-bit integer, in the 7 bytes of `bytevector` that start at `index`.

`endianness` is the symbol `big` or `little`. This width is a Chez Scheme extension to the R6RS set.

`n` must lie in the range 0 to 2^56-1.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |
| `n` | the integer to store |
| `endianness` | the byte order, `big` or `little` |

Returns an unspecified value.

```scheme
(define b (make-bytevector 8 0))
(bytevector-u56-set! b 0 258 (endianness big))
(bytevector-u8-ref b 6)   ; => 2
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-u56-ref`](#bytevector-u56-ref), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-s56-set!`

```scheme
(bytevector-s56-set! bytevector index n endianness)
```

`bytevector-s56-set!` stores `n`, a two's-complement signed 56-bit integer, in the 7 bytes of `bytevector` that start at `index`.

`endianness` is the symbol `big` or `little`. This width is a Chez Scheme extension to the R6RS set.

`n` must lie in the range -2^55 to 2^55-1.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |
| `n` | the integer to store |
| `endianness` | the byte order, `big` or `little` |

Returns an unspecified value.

```scheme
(define b (make-bytevector 8 0))
(bytevector-s56-set! b 0 258 (endianness big))
(bytevector-u8-ref b 6)   ; => 2
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-s56-ref`](#bytevector-s56-ref), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-u64-ref`

```scheme
(bytevector-u64-ref bytevector index endianness)
```

`bytevector-u64-ref` reads the unsigned 64-bit integer held in the 8 bytes of `bytevector` that start at `index`.

`endianness` is the symbol `big` or `little`, as `(endianness big)` returns.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |
| `endianness` | the byte order, `big` or `little` |

Returns an exact integer in the range 0 to 2^64-1.

```scheme
(define b (make-bytevector 8 0))
(bytevector-u8-set! b 0 1)
(bytevector-u64-ref b 0 (endianness little))   ; => 1
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-u64-set!`](#bytevector-u64-set), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-s64-ref`

```scheme
(bytevector-s64-ref bytevector index endianness)
```

`bytevector-s64-ref` reads the two's-complement signed 64-bit integer held in the 8 bytes of `bytevector` that start at `index`.

`endianness` is the symbol `big` or `little`, as `(endianness big)` returns.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |
| `endianness` | the byte order, `big` or `little` |

Returns an exact integer in the range -2^63 to 2^63-1.

```scheme
(define b (make-bytevector 8 0))
(bytevector-u8-set! b 0 1)
(bytevector-s64-ref b 0 (endianness little))   ; => 1
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-s64-set!`](#bytevector-s64-set), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-u64-set!`

```scheme
(bytevector-u64-set! bytevector index n endianness)
```

`bytevector-u64-set!` stores `n`, an unsigned 64-bit integer, in the 8 bytes of `bytevector` that start at `index`.

`endianness` is the symbol `big` or `little`, as `(endianness big)` returns.

`n` must lie in the range 0 to 2^64-1.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |
| `n` | the integer to store |
| `endianness` | the byte order, `big` or `little` |

Returns an unspecified value.

```scheme
(define b (make-bytevector 8 0))
(bytevector-u64-set! b 0 258 (endianness big))
(bytevector-u8-ref b 7)   ; => 2
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-u64-ref`](#bytevector-u64-ref), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-s64-set!`

```scheme
(bytevector-s64-set! bytevector index n endianness)
```

`bytevector-s64-set!` stores `n`, a two's-complement signed 64-bit integer, in the 8 bytes of `bytevector` that start at `index`.

`endianness` is the symbol `big` or `little`, as `(endianness big)` returns.

`n` must lie in the range -2^63 to 2^63-1.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |
| `n` | the integer to store |
| `endianness` | the byte order, `big` or `little` |

Returns an unspecified value.

```scheme
(define b (make-bytevector 8 0))
(bytevector-s64-set! b 0 258 (endianness big))
(bytevector-u8-ref b 7)   ; => 2
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-s64-ref`](#bytevector-s64-ref), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-u64-native-ref`

```scheme
(bytevector-u64-native-ref bytevector index)
```

`bytevector-u64-native-ref` reads the unsigned 64-bit integer held in the 8 bytes of `bytevector` that start at `index`.

The bytes are taken in the machine's native order, which is little-endian on ROSLIN's `aarch64` and `x86_64` machines. `index` must be a multiple of 8.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |

Returns an exact integer in the range 0 to 2^64-1.

```scheme
(define b (make-bytevector 8 0))
(bytevector-u8-set! b 0 1)
(bytevector-u64-native-ref b 0)   ; => 1
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-u64-native-set!`](#bytevector-u64-native-set), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-s64-native-ref`

```scheme
(bytevector-s64-native-ref bytevector index)
```

`bytevector-s64-native-ref` reads the two's-complement signed 64-bit integer held in the 8 bytes of `bytevector` that start at `index`.

The bytes are taken in the machine's native order, which is little-endian on ROSLIN's `aarch64` and `x86_64` machines. `index` must be a multiple of 8.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |

Returns an exact integer in the range -2^63 to 2^63-1.

```scheme
(define b (make-bytevector 8 0))
(bytevector-u8-set! b 0 1)
(bytevector-s64-native-ref b 0)   ; => 1
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-s64-native-set!`](#bytevector-s64-native-set), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-u64-native-set!`

```scheme
(bytevector-u64-native-set! bytevector index n)
```

`bytevector-u64-native-set!` stores `n`, an unsigned 64-bit integer, in the 8 bytes of `bytevector` that start at `index`.

The bytes are taken in the machine's native order, which is little-endian on ROSLIN's `aarch64` and `x86_64` machines. `index` must be a multiple of 8.

`n` must lie in the range 0 to 2^64-1.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |
| `n` | the integer to store |

Returns an unspecified value.

```scheme
(define b (make-bytevector 8 0))
(bytevector-u64-native-set! b 0 258)
(bytevector-u8-ref b 0)   ; => 2
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-u64-native-ref`](#bytevector-u64-native-ref), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

#### `bytevector-s64-native-set!`

```scheme
(bytevector-s64-native-set! bytevector index n)
```

`bytevector-s64-native-set!` stores `n`, a two's-complement signed 64-bit integer, in the 8 bytes of `bytevector` that start at `index`.

The bytes are taken in the machine's native order, which is little-endian on ROSLIN's `aarch64` and `x86_64` machines. `index` must be a multiple of 8.

`n` must lie in the range -2^63 to 2^63-1.

| Operand | Meaning |
|---|---|
| `bytevector` | the bytevector |
| `index` | the index of the first byte |
| `n` | the integer to store |

Returns an unspecified value.

```scheme
(define b (make-bytevector 8 0))
(bytevector-s64-native-set! b 0 258)
(bytevector-u8-ref b 0)   ; => 2
```

Errors: An index out of range, a misaligned index for the native form, or a value out of range raises a condition of type `&assertion`.

See also: [`bytevector-s64-native-ref`](#bytevector-s64-native-ref), [`bytevector-uint-ref`](#bytevector-uint-ref), [`endianness`](#endianness).

## Floating-point numbers

#### `bytevector-ieee-single-ref`

```scheme
(bytevector-ieee-single-ref bytevector index endianness)
```

`bytevector-ieee-single-ref` reads the IEEE 754 single-precision number held in the 4 bytes of `bytevector` that start at `index`, and returns it as a flonum.

`endianness` is the symbol `big` or `little`.

Returns a flonum.

```scheme
(define b (make-bytevector 4 0))
(bytevector-ieee-single-set! b 0 1.5 (endianness little))
(bytevector-ieee-single-ref b 0 (endianness little))   ; => 1.5
```

Errors: An index out of range raises a condition of type `&assertion`.

See also: [`bytevector-ieee-single-set!`](#bytevector-ieee-single-set), [`bytevector-u8-ref`](#bytevector-u8-ref).

#### `bytevector-ieee-single-set!`

```scheme
(bytevector-ieee-single-set! bytevector index x endianness)
```

`bytevector-ieee-single-set!` stores the real number `x` as an IEEE 754 single-precision number in the 4 bytes of `bytevector` that start at `index`. A value that a single cannot represent exactly is rounded.

`endianness` is the symbol `big` or `little`.

Returns an unspecified value.

```scheme
(define b (make-bytevector 4 0))
(bytevector-ieee-single-set! b 0 0.25 (endianness big))
```

Errors: An index out of range raises a condition of type `&assertion`.

See also: [`bytevector-ieee-single-ref`](#bytevector-ieee-single-ref), [`bytevector-u8-ref`](#bytevector-u8-ref).

#### `bytevector-ieee-single-native-ref`

```scheme
(bytevector-ieee-single-native-ref bytevector index)
```

`bytevector-ieee-single-native-ref` reads the IEEE 754 single-precision number held in the 4 bytes of `bytevector` that start at `index`, and returns it as a flonum.

The bytes are in the machine's native order. `index` must be a multiple of 4.

Returns a flonum.

```scheme
(define b (make-bytevector 4 0))
(bytevector-ieee-single-native-set! b 0 1.5)
(bytevector-ieee-single-native-ref b 0)   ; => 1.5
```

Errors: An index out of range raises a condition of type `&assertion`.

See also: [`bytevector-ieee-single-native-set!`](#bytevector-ieee-single-native-set), [`bytevector-u8-ref`](#bytevector-u8-ref).

#### `bytevector-ieee-single-native-set!`

```scheme
(bytevector-ieee-single-native-set! bytevector index x)
```

`bytevector-ieee-single-native-set!` stores the real number `x` as an IEEE 754 single-precision number in the 4 bytes of `bytevector` that start at `index`. A value that a single cannot represent exactly is rounded.

The bytes are in the machine's native order. `index` must be a multiple of 4.

Returns an unspecified value.

```scheme
(define b (make-bytevector 4 0))
(bytevector-ieee-single-native-set! b 0 0.25)
```

Errors: An index out of range raises a condition of type `&assertion`.

See also: [`bytevector-ieee-single-native-ref`](#bytevector-ieee-single-native-ref), [`bytevector-u8-ref`](#bytevector-u8-ref).

#### `bytevector-ieee-double-ref`

```scheme
(bytevector-ieee-double-ref bytevector index endianness)
```

`bytevector-ieee-double-ref` reads the IEEE 754 double-precision number held in the 8 bytes of `bytevector` that start at `index`, and returns it as a flonum.

`endianness` is the symbol `big` or `little`.

Returns a flonum.

```scheme
(define b (make-bytevector 8 0))
(bytevector-ieee-double-set! b 0 1.5 (endianness little))
(bytevector-ieee-double-ref b 0 (endianness little))   ; => 1.5
```

Errors: An index out of range raises a condition of type `&assertion`.

See also: [`bytevector-ieee-double-set!`](#bytevector-ieee-double-set), [`bytevector-u8-ref`](#bytevector-u8-ref).

#### `bytevector-ieee-double-set!`

```scheme
(bytevector-ieee-double-set! bytevector index x endianness)
```

`bytevector-ieee-double-set!` stores the real number `x` as an IEEE 754 double-precision number in the 8 bytes of `bytevector` that start at `index`.

`endianness` is the symbol `big` or `little`.

Returns an unspecified value.

```scheme
(define b (make-bytevector 8 0))
(bytevector-ieee-double-set! b 0 0.25 (endianness big))
```

Errors: An index out of range raises a condition of type `&assertion`.

See also: [`bytevector-ieee-double-ref`](#bytevector-ieee-double-ref), [`bytevector-u8-ref`](#bytevector-u8-ref).

#### `bytevector-ieee-double-native-ref`

```scheme
(bytevector-ieee-double-native-ref bytevector index)
```

`bytevector-ieee-double-native-ref` reads the IEEE 754 double-precision number held in the 8 bytes of `bytevector` that start at `index`, and returns it as a flonum.

The bytes are in the machine's native order. `index` must be a multiple of 8.

Returns a flonum.

```scheme
(define b (make-bytevector 8 0))
(bytevector-ieee-double-native-set! b 0 1.5)
(bytevector-ieee-double-native-ref b 0)   ; => 1.5
```

Errors: An index out of range raises a condition of type `&assertion`.

See also: [`bytevector-ieee-double-native-set!`](#bytevector-ieee-double-native-set), [`bytevector-u8-ref`](#bytevector-u8-ref).

#### `bytevector-ieee-double-native-set!`

```scheme
(bytevector-ieee-double-native-set! bytevector index x)
```

`bytevector-ieee-double-native-set!` stores the real number `x` as an IEEE 754 double-precision number in the 8 bytes of `bytevector` that start at `index`.

The bytes are in the machine's native order. `index` must be a multiple of 8.

Returns an unspecified value.

```scheme
(define b (make-bytevector 8 0))
(bytevector-ieee-double-native-set! b 0 0.25)
```

Errors: An index out of range raises a condition of type `&assertion`.

See also: [`bytevector-ieee-double-native-ref`](#bytevector-ieee-double-native-ref), [`bytevector-u8-ref`](#bytevector-u8-ref).

## Text encodings

### `string->utf8`

```scheme
(string->utf8 string)
```

`string->utf8` returns the UTF-8 encoding of a string as a new bytevector.

Returns a bytevector.

```scheme
(string->utf8 "é")                   ; => #vu8(195 169)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`utf8->string`](#utf8-string), [`string->bytevector`](09-ports-and-transcoders.md#string-bytevector).

### `utf8->string`

```scheme
(utf8->string bytevector)
```

`utf8->string` decodes a bytevector of UTF-8 into a string. Invalid sequences become the replacement character U+FFFD.

Returns a string.

```scheme
(utf8->string #vu8(104 105))         ; => "hi"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string->utf8`](#string-utf8).

### `string->utf16`

```scheme
(string->utf16 string)
(string->utf16 string endianness)
```

`string->utf16` returns the UTF-16 encoding of a string, big-endian unless `endianness` specifies otherwise, with no byte-order mark.

Returns a bytevector.

```scheme
(string->utf16 "A")                  ; => #vu8(0 65)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`utf16->string`](#utf16-string).

### `utf16->string`

```scheme
(utf16->string bytevector endianness)
(utf16->string bytevector endianness endianness-mandatory?)
```

`utf16->string` decodes UTF-16. A byte-order mark at the start determines the order, unless `endianness-mandatory?` is true, and is then skipped.

Returns a string.

```scheme
(utf16->string #vu8(0 65) (endianness big))   ; => "A"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string->utf16`](#string-utf16).

### `string->utf32`

```scheme
(string->utf32 string)
(string->utf32 string endianness)
```

`string->utf32` returns the UTF-32 encoding of a string, big-endian unless `endianness` specifies otherwise.

Returns a bytevector.

```scheme
(string->utf32 "A" (endianness little))   ; => #vu8(65 0 0 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`utf32->string`](#utf32-string).

### `utf32->string`

```scheme
(utf32->string bytevector endianness)
(utf32->string bytevector endianness endianness-mandatory?)
```

`utf32->string` decodes UTF-32, as `utf16->string` decodes UTF-16.

Returns a string.

```scheme
(utf32->string #vu8(65 0 0 0) (endianness little))   ; => "A"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string->utf32`](#string-utf32).

## Compression

### `bytevector-compress`

```scheme
(bytevector-compress obj)
```

`bytevector-compress` returns a compressed copy of a bytevector, in the format and level that `compress-format` and `compress-level` select. The result carries a header, so `bytevector-uncompress` can restore it.

Returns an object.

```scheme
(define big (make-bytevector 10000 7))
(< (bytevector-length (bytevector-compress big)) 10000)   ; => #t
```

See also: [`bytevector-uncompress`](#bytevector-uncompress), [`compress-format`](#compress-format).

### `bytevector-uncompress`

```scheme
(bytevector-uncompress obj)
```

`bytevector-uncompress` restores a bytevector made by `bytevector-compress`.

Returns an object.

```scheme
(bytevector-uncompress (bytevector-compress #vu8(1 2 3)))   ; => #vu8(1 2 3)
```

See also: [`bytevector-compress`](#bytevector-compress).

### `compress-format`

```scheme
(compress-format)
(compress-format symbol)
```

`compress-format` is a parameter. It selects the compression used by `bytevector-compress` and for compressed files: `lz4` (the default) or `gzip`.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(compress-format)                    ; => lz4
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`compress-level`](#compress-level), [`bytevector-compress`](#bytevector-compress).

### `compress-level`

```scheme
(compress-level)
(compress-level symbol)
```

`compress-level` is a parameter. It selects how hard compression works: `minimum`, `low`, `medium` (the default), `high` or `maximum`.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(compress-level)                     ; => medium
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`compress-format`](#compress-format).

## Reference and phantom bytevectors

### `make-reference-bytevector`

```scheme
(make-reference-bytevector n)
```

`make-reference-bytevector` makes a reference bytevector of `n` bytes, all 0. A reference bytevector holds, in each aligned eight-byte word, the address of a Scheme object's contents, which the collector recognises and updates when it moves the object. It is used to pass an array of pointers to foreign code, such as a `char**` argument. The address is defined for bytevectors and flvectors (their data) and for `#f` (0). A word may also hold a foreign address.

Returns a bytevector.

```scheme
(define rb (make-reference-bytevector 16))
(define s (string->utf8 "hello"))
(bytevector-reference-set! rb 0 s)
(eq? (bytevector-reference-ref rb 0) s)   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bytevector-reference-ref`](#bytevector-reference-ref), [`reference-bytevector?`](#reference-bytevector).

### `make-immobile-reference-bytevector`

```scheme
(make-immobile-reference-bytevector n)
```

`make-immobile-reference-bytevector` is like `make-reference-bytevector`, but the collector never moves the bytevector.

Returns a bytevector.

```scheme
(make-immobile-reference-bytevector 8)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-reference-bytevector`](#make-reference-bytevector).

### `reference-bytevector?`

```scheme
(reference-bytevector? obj)
```

`reference-bytevector?` returns `#t` when `obj` is a reference bytevector.

Returns `#t` or `#f`.

```scheme
(reference-bytevector? (make-reference-bytevector 8))   ; => #t
```

See also: [`make-reference-bytevector`](#make-reference-bytevector).

### `bytevector-reference-ref`

```scheme
(bytevector-reference-ref bytevector index)
```

`bytevector-reference-ref` returns the object referred to by the eight bytes at `index` of a reference bytevector.

Returns an object.

```scheme
(bytevector-reference-ref rb 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bytevector-reference-set!`](#bytevector-reference-set), [`bytevector-reference*-ref`](#bytevector-reference-ref-1).

### `bytevector-reference*-ref`

```scheme
(bytevector-reference*-ref bytevector index)
```

`bytevector-reference*-ref` is like `bytevector-reference-ref`, but the eight bytes may also hold a plain address that is not a Scheme object, which is then returned as an integer.

Returns an object or an integer.

```scheme
(bytevector-reference*-ref rb 8)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bytevector-reference-ref`](#bytevector-reference-ref).

### `bytevector-reference-set!`

```scheme
(bytevector-reference-set! bytevector index obj)
```

`bytevector-reference-set!` stores a reference to `obj` in the eight bytes at `index` of a reference bytevector. `index` must be a multiple of 8.

Returns an unspecified value.

```scheme
(bytevector-reference-set! rb 8 (make-bytevector 4 0))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bytevector-reference-ref`](#bytevector-reference-ref).

### `object->reference-address`

```scheme
(object->reference-address obj)
```

`object->reference-address` returns the address that a reference bytevector would store for `obj`. For a bytevector or flvector the address is that of its data.

Returns a non-negative exact integer.

```scheme
(object->reference-address (make-immobile-bytevector 8))
```

See also: [`reference-address->object`](#reference-address-object).

### `reference-address->object`

```scheme
(reference-address->object n)
```

`reference-address->object` returns the object whose reference address is `n`.

Returns an object.

```scheme
(define b (make-immobile-bytevector 8))
(eq? b (reference-address->object (object->reference-address b)))   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`object->reference-address`](#object-reference-address).

### `reference*-address->object`

```scheme
(reference*-address->object n)
```

`reference*-address->object` is like `reference-address->object`, but returns `#f` for the address 0, and the address itself when it is not that of a Scheme object.

Returns an object.

```scheme
(reference*-address->object 0)       ; => #f
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`reference-address->object`](#reference-address-object).

### `make-phantom-bytevector`

```scheme
(make-phantom-bytevector n)
```

`make-phantom-bytevector` makes a phantom bytevector, which is an object that holds no data but that the collector counts as `n` bytes. It lets memory held outside Scheme, such as a foreign buffer, take part in the collector's decisions.

Returns a phantom bytevector.

```scheme
(define ph (make-phantom-bytevector 1000000))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`phantom-bytevector-length`](#phantom-bytevector-length), [`set-phantom-bytevector-length!`](#set-phantom-bytevector-length).

### `phantom-bytevector?`

```scheme
(phantom-bytevector? obj)
```

`phantom-bytevector?` returns `#t` when `obj` is a phantom bytevector.

Returns `#t` or `#f`.

```scheme
(phantom-bytevector? (make-phantom-bytevector 1))   ; => #t
```

See also: [`make-phantom-bytevector`](#make-phantom-bytevector).

### `phantom-bytevector-length`

```scheme
(phantom-bytevector-length phantom)
```

`phantom-bytevector-length` returns the size a phantom bytevector represents.

Returns a non-negative exact integer.

```scheme
(phantom-bytevector-length (make-phantom-bytevector 64))   ; => 64
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`set-phantom-bytevector-length!`](#set-phantom-bytevector-length).

### `set-phantom-bytevector-length!`

```scheme
(set-phantom-bytevector-length! phantom n)
```

`set-phantom-bytevector-length!` changes the size a phantom bytevector represents.

Returns an unspecified value.

```scheme
(set-phantom-bytevector-length! ph 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-phantom-bytevector`](#make-phantom-bytevector).
