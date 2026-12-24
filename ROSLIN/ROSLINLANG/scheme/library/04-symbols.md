# Symbols

A symbol is a name. Two symbols with the same name are the same object, so symbols compare with `eq?` in one step. Symbols are used as identifiers in programs, as keys in association lists and property lists, and as enumeration values. A gensym is a symbol made to be unique.

## Symbols

### `symbol?`

```scheme
(symbol? obj)
```

`symbol?` returns `#t` when `obj` is a symbol, including a gensym.

Returns `#t` or `#f`.

```scheme
(symbol? 'apple)                     ; => #t
(symbol? "apple")                    ; => #f
```

See also: [`string->symbol`](#string-symbol), [`gensym?`](#gensym-1).

### `symbol->string`

```scheme
(symbol->string symbol)
```

`symbol->string` returns the name of a symbol as a string. The string must not be changed.

Returns a string.

```scheme
(symbol->string 'hello)              ; => "hello"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string->symbol`](#string-symbol).

### `string->symbol`

```scheme
(string->symbol string)
```

`string->symbol` returns the interned symbol whose name is `string`, creating it if necessary. Two calls with equal strings return the same symbol.

Returns a symbol.

```scheme
(eq? (string->symbol "abc") 'abc)    ; => #t
(string->symbol "with space")        ; => with\x20;space, as `write` writes it
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`symbol->string`](#symbol-string), [`string->uninterned-symbol`](#string-uninterned-symbol).

### `symbol=?`

```scheme
(symbol=? symbol1 symbol2 symbol3 ...)
```

`symbol=?` returns `#t` when all its arguments are the same symbol.

Returns `#t` or `#f`.

```scheme
(symbol=? 'a 'a 'a)                  ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`eq?`](../language/02-data-types.md#eq).

### `symbol-hash`

```scheme
(symbol-hash symbol)
```

`symbol-hash` returns a hash value for a symbol, for use with `make-hashtable`.

Returns a non-negative exact integer.

```scheme
(define h (make-hashtable symbol-hash eq?))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-hashtable`](08-boxes-hashtables-and-enumerations.md#make-hashtable), [`string-hash`](05-characters-and-strings.md#string-hash).

### `string->uninterned-symbol`

```scheme
(string->uninterned-symbol string)
```

`string->uninterned-symbol` makes a new symbol with the name `string` that is not interned, so it is not `eq?` to any symbol the reader makes, nor to any other made by this procedure.

Returns an uninterned symbol.

```scheme
(eq? (string->uninterned-symbol "a") 'a)   ; => #f
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`uninterned-symbol?`](#uninterned-symbol), [`gensym`](#gensym).

### `uninterned-symbol?`

```scheme
(uninterned-symbol? obj)
```

`uninterned-symbol?` returns `#t` when `obj` is a symbol made by `string->uninterned-symbol`.

Returns `#t` or `#f`.

```scheme
(uninterned-symbol? (string->uninterned-symbol "x"))   ; => #t
```

See also: [`string->uninterned-symbol`](#string-uninterned-symbol).

### `oblist`

```scheme
(oblist)
```

`oblist` returns a list of every interned symbol in the system.

Returns a list.

```scheme
(> (length (oblist)) 1000)           ; => #t
```

See also: [`string->symbol`](#string-symbol).

## Gensyms

### `gensym`

```scheme
(gensym)
(gensym pretty-name)
(gensym pretty-name unique-name)
```

`gensym` makes a new symbol, a gensym, that is distinct from every other symbol, and stays distinct even when it is written to a file and read back. It has a pretty name, used for printing, and a globally unique name, made when first needed.

Gensyms are written `#{pretty unique}` when `print-gensym` is true, so that the reader can read them back as the same gensym.

Returns a gensym.

```scheme
(define g (gensym "temp"))
(symbol? g)                          ; => #t
(eq? g (gensym "temp"))              ; => #f
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`gensym?`](#gensym-1), [`gensym->unique-string`](#gensym-unique-string), [`print-gensym`](10-reading-and-writing.md#print-gensym).

### `gensym?`

```scheme
(gensym? obj)
```

`gensym?` returns `#t` when `obj` is a gensym.

Returns `#t` or `#f`.

```scheme
(gensym? (gensym))                   ; => #t
(gensym? 'a)                         ; => #f
```

See also: [`gensym`](#gensym).

### `gensym->unique-string`

```scheme
(gensym->unique-string gensym)
```

`gensym->unique-string` returns the unique name of a gensym, creating it first if it has none yet.

Returns a string.

```scheme
(gensym->unique-string (gensym))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`gensym`](#gensym).

### `gensym-prefix`

```scheme
(gensym-prefix)
(gensym-prefix obj)
```

`gensym-prefix` is a parameter. Its value is the prefix of the pretty names that `gensym` makes when it is given none. The default is `"g"`.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(gensym-prefix)                      ; => "g"
```

See also: [`gensym`](#gensym), [`gensym-count`](#gensym-count).

### `gensym-count`

```scheme
(gensym-count)
(gensym-count n)
```

`gensym-count` is a parameter. Its value is the number added to `gensym-prefix` to make the next default pretty name. It counts up by one for each gensym made without a name.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(gensym-count)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`gensym-prefix`](#gensym-prefix).

## Property lists

Every symbol has a property list, which is a small table of keys and values attached to it.

### `putprop`

```scheme
(putprop symbol key value)
```

`putprop` stores `value` under `key` on the property list of `symbol`. A property list is a small table attached to each symbol. Keys are compared with `eq?`.

Returns an unspecified value.

```scheme
(putprop 'dog 'legs 4)
(getprop 'dog 'legs)                 ; => 4
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`getprop`](#getprop), [`remprop`](#remprop), [`property-list`](#property-list).

### `getprop`

```scheme
(getprop symbol key)
(getprop symbol key default)
```

`getprop` returns the value stored under `key` on the property list of `symbol`. When there is none it returns `default`, which is `#f` when it is not given.

Returns the value, or the default.

```scheme
(getprop 'cat 'legs 'unknown)        ; => unknown
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`putprop`](#putprop).

### `remprop`

```scheme
(remprop symbol key)
```

`remprop` removes `key` and its value from the property list of `symbol`.

Returns an unspecified value.

```scheme
(remprop 'dog 'legs)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`putprop`](#putprop).

### `property-list`

```scheme
(property-list symbol)
```

`property-list` returns a copy of the property list of `symbol`, as a list of alternating keys and values.

Returns a list.

```scheme
(putprop 'p 'a 1)
(property-list 'p)                   ; => (a 1)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`putprop`](#putprop).
