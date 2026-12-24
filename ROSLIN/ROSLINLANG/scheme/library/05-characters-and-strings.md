# Characters and strings

A character is a Unicode scalar value, which is any code point from 0 to #x10FFFF except the surrogates. A string is a sequence of characters, indexed from 0. Strings made by a program are mutable, but literal strings in source text are constants. Comparison and case conversion follow Unicode's rules.

Text passes between the engine and RISC OS as Latin-1, so characters beyond Latin-1 become `?` in the RISC OS window, although Scheme itself stores them in full. The [character set appendix](../appendix/05-character-set.md) has the details.

## Characters

### `char?`

```scheme
(char? obj)
```

`char?` returns `#t` when `obj` is a character. A character is a Unicode scalar value.

Returns `#t` or `#f`.

```scheme
(char? #\a)                          ; => #t
```

See also: [`char->integer`](#char-integer).

### `char->integer`

```scheme
(char->integer char)
```

`char->integer` returns the Unicode scalar value of a character.

Returns a fixnum.

```scheme
(char->integer #\A)                  ; => 65
(char->integer #\x3bb)               ; => 955
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`integer->char`](#integer-char).

### `integer->char`

```scheme
(integer->char n)
```

`integer->char` returns the character whose Unicode scalar value is `n`. `n` must be from 0 to #xD7FF or from #xE000 to #x10FFFF.

Returns a character.

```scheme
(integer->char 955)                  ; => #\λ
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`char->integer`](#char-integer).

### `char-`

```scheme
(char- char1 char2)
```

`char-` returns the difference between the scalar values of two characters.

Returns a fixnum.

```scheme
(char- #\d #\a)                      ; => 3
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`char->integer`](#char-integer).

### `char-name`

```scheme
(char-name obj)
(char-name symbol char)
```

With one argument, `char-name` returns the name of a character as a symbol, when it has one, or the character named by a symbol. With two, it defines `symbol` as a new name for `char`, which the reader and printer then use as `#\name`. Passing `#f` as the character removes the name.

Returns a symbol, a character or `#f`.

```scheme
(char-name #\space)                  ; => space
(char-name 'tab)                     ; => #\tab
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`print-char-name`](10-reading-and-writing.md#print-char-name).

## Character comparison

### `char=?`

```scheme
(char=? char1 char2 ...)
```

`char=?` returns `#t` when its arguments, all characters, are all equal, and `#f` otherwise.

Characters are ordered by their Unicode scalar values.

In Chez Scheme one argument is enough, and the result is then `#t`. The R6RS form needs at least two.

Returns `#t` or `#f`.

```scheme
(char=? #\a #\b)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`char<?`](#char-2), [`char<=?`](#char-3), [`char>?`](#char-4), [`char>=?`](#char-5).

### `char<?`

```scheme
(char<? char1 char2 ...)
```

`char<?` returns `#t` when its arguments, all characters, are strictly increasing, and `#f` otherwise.

Characters are ordered by their Unicode scalar values.

In Chez Scheme one argument is enough, and the result is then `#t`. The R6RS form needs at least two.

Returns `#t` or `#f`.

```scheme
(char<? #\a #\b)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`char<=?`](#char-3), [`char=?`](#char-1), [`char>?`](#char-4), [`char>=?`](#char-5).

### `char<=?`

```scheme
(char<=? char1 char2 ...)
```

`char<=?` returns `#t` when its arguments, all characters, are non-decreasing, and `#f` otherwise.

Characters are ordered by their Unicode scalar values.

In Chez Scheme one argument is enough, and the result is then `#t`. The R6RS form needs at least two.

Returns `#t` or `#f`.

```scheme
(char<=? #\a #\b)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`char<?`](#char-2), [`char=?`](#char-1), [`char>?`](#char-4), [`char>=?`](#char-5).

### `char>?`

```scheme
(char>? char1 char2 ...)
```

`char>?` returns `#t` when its arguments, all characters, are strictly decreasing, and `#f` otherwise.

Characters are ordered by their Unicode scalar values.

In Chez Scheme one argument is enough, and the result is then `#t`. The R6RS form needs at least two.

Returns `#t` or `#f`.

```scheme
(char>? #\a #\b)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`char<?`](#char-2), [`char<=?`](#char-3), [`char=?`](#char-1), [`char>=?`](#char-5).

### `char>=?`

```scheme
(char>=? char1 char2 ...)
```

`char>=?` returns `#t` when its arguments, all characters, are non-increasing, and `#f` otherwise.

Characters are ordered by their Unicode scalar values.

In Chez Scheme one argument is enough, and the result is then `#t`. The R6RS form needs at least two.

Returns `#t` or `#f`.

```scheme
(char>=? #\a #\b)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`char<?`](#char-2), [`char<=?`](#char-3), [`char=?`](#char-1), [`char>?`](#char-4).

### `char-ci=?`

```scheme
(char-ci=? char1 char2 ...)
```

`char-ci=?` returns `#t` when its arguments, all characters, are all equal, and `#f` otherwise.

Characters are ordered by their Unicode scalar values after each is case-folded with `char-foldcase`.

In Chez Scheme one argument is enough, and the result is then `#t`. The R6RS form needs at least two.

Returns `#t` or `#f`.

```scheme
(char-ci=? #\a #\B)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`char-ci<?`](#char-ci-1), [`char-ci<=?`](#char-ci-2), [`char-ci>?`](#char-ci-3), [`char-ci>=?`](#char-ci-4).

### `char-ci<?`

```scheme
(char-ci<? char1 char2 ...)
```

`char-ci<?` returns `#t` when its arguments, all characters, are strictly increasing, and `#f` otherwise.

Characters are ordered by their Unicode scalar values after each is case-folded with `char-foldcase`.

In Chez Scheme one argument is enough, and the result is then `#t`. The R6RS form needs at least two.

Returns `#t` or `#f`.

```scheme
(char-ci<? #\a #\B)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`char-ci<=?`](#char-ci-2), [`char-ci=?`](#char-ci), [`char-ci>?`](#char-ci-3), [`char-ci>=?`](#char-ci-4).

### `char-ci<=?`

```scheme
(char-ci<=? char1 char2 ...)
```

`char-ci<=?` returns `#t` when its arguments, all characters, are non-decreasing, and `#f` otherwise.

Characters are ordered by their Unicode scalar values after each is case-folded with `char-foldcase`.

In Chez Scheme one argument is enough, and the result is then `#t`. The R6RS form needs at least two.

Returns `#t` or `#f`.

```scheme
(char-ci<=? #\a #\B)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`char-ci<?`](#char-ci-1), [`char-ci=?`](#char-ci), [`char-ci>?`](#char-ci-3), [`char-ci>=?`](#char-ci-4).

### `char-ci>?`

```scheme
(char-ci>? char1 char2 ...)
```

`char-ci>?` returns `#t` when its arguments, all characters, are strictly decreasing, and `#f` otherwise.

Characters are ordered by their Unicode scalar values after each is case-folded with `char-foldcase`.

In Chez Scheme one argument is enough, and the result is then `#t`. The R6RS form needs at least two.

Returns `#t` or `#f`.

```scheme
(char-ci>? #\a #\B)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`char-ci<?`](#char-ci-1), [`char-ci<=?`](#char-ci-2), [`char-ci=?`](#char-ci), [`char-ci>=?`](#char-ci-4).

### `char-ci>=?`

```scheme
(char-ci>=? char1 char2 ...)
```

`char-ci>=?` returns `#t` when its arguments, all characters, are non-increasing, and `#f` otherwise.

Characters are ordered by their Unicode scalar values after each is case-folded with `char-foldcase`.

In Chez Scheme one argument is enough, and the result is then `#t`. The R6RS form needs at least two.

Returns `#t` or `#f`.

```scheme
(char-ci>=? #\a #\B)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`char-ci<?`](#char-ci-1), [`char-ci<=?`](#char-ci-2), [`char-ci=?`](#char-ci), [`char-ci>?`](#char-ci-3).

## Character classes and case

### `char-alphabetic?`

```scheme
(char-alphabetic? char)
```

`char-alphabetic?` returns `#t` when the character is a letter, according to Unicode's Alphabetic property.

Returns `#t` or `#f`.

```scheme
(char-alphabetic? #\é)               ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`char-numeric?`](#char-numeric).

### `char-numeric?`

```scheme
(char-numeric? char)
```

`char-numeric?` returns `#t` when the character is a digit, according to Unicode's Numeric property.

Returns `#t` or `#f`.

```scheme
(char-numeric? #\7)                  ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`char-alphabetic?`](#char-alphabetic).

### `char-whitespace?`

```scheme
(char-whitespace? char)
```

`char-whitespace?` returns `#t` when the character is white space, such as space, tab or newline.

Returns `#t` or `#f`.

```scheme
(char-whitespace? #\tab)             ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`char-alphabetic?`](#char-alphabetic).

### `char-upper-case?`

```scheme
(char-upper-case? char)
```

`char-upper-case?` returns `#t` when the character is an upper-case letter.

Returns `#t` or `#f`.

```scheme
(char-upper-case? #\Q)               ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`char-lower-case?`](#char-lower-case).

### `char-lower-case?`

```scheme
(char-lower-case? char)
```

`char-lower-case?` returns `#t` when the character is a lower-case letter.

Returns `#t` or `#f`.

```scheme
(char-lower-case? #\q)               ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`char-upper-case?`](#char-upper-case).

### `char-title-case?`

```scheme
(char-title-case? char)
```

`char-title-case?` returns `#t` when the character is a title-case letter, such as `#\x1C5`.

Returns `#t` or `#f`.

```scheme
(char-title-case? #\A)               ; => #f
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`char-titlecase`](#char-titlecase).

### `char-general-category`

```scheme
(char-general-category char)
```

`char-general-category` returns the Unicode general category of a character, as a two-letter symbol such as `Lu` (upper-case letter) or `Nd` (decimal digit).

Returns a symbol.

```scheme
(char-general-category #\a)          ; => Ll
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`char-alphabetic?`](#char-alphabetic).

### `char-upcase`

```scheme
(char-upcase char)
```

`char-upcase` returns the upper-case form of a character, or the character itself when it has none.

Returns a character.

```scheme
(char-upcase #\a)                    ; => #\A
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`char-downcase`](#char-downcase), [`string-upcase`](#string-upcase).

### `char-downcase`

```scheme
(char-downcase char)
```

`char-downcase` returns the lower-case form of a character.

Returns a character.

```scheme
(char-downcase #\A)                  ; => #\a
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`char-upcase`](#char-upcase).

### `char-titlecase`

```scheme
(char-titlecase char)
```

`char-titlecase` returns the title-case form of a character.

Returns a character.

```scheme
(char-titlecase #\a)                 ; => #\A
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`char-upcase`](#char-upcase).

### `char-foldcase`

```scheme
(char-foldcase char)
```

`char-foldcase` returns the case-folded form of a character, which is the form used for comparisons that ignore case.

Returns a character.

```scheme
(char-foldcase #\A)                  ; => #\a
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`char-ci=?`](#char-ci).

## Grapheme clusters

A grapheme cluster is what a reader sees as one character, which may be several code points, such as a letter with a combining accent.

### `char-extended-pictographic?`

```scheme
(char-extended-pictographic? char)
```

`char-extended-pictographic?` returns `#t` when the character has Unicode's Extended_Pictographic property, as most emoji do.

Returns `#t` or `#f`.

```scheme
(char-extended-pictographic? #\a)    ; => #f
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`char-grapheme-break-property`](#char-grapheme-break-property).

### `char-grapheme-break-property`

```scheme
(char-grapheme-break-property char)
```

`char-grapheme-break-property` returns the character's Unicode grapheme-break property, a symbol such as `Other`, `CR`, `Extend` or `Regional_Indicator`. It is used to find the boundaries of user-perceived characters.

Returns a symbol.

```scheme
(char-grapheme-break-property #\a)   ; => Other
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`char-grapheme-step`](#char-grapheme-step), [`string-grapheme-span`](#string-grapheme-span).

### `char-indic-break-property`

```scheme
(char-indic-break-property char)
```

`char-indic-break-property` returns the character's Unicode Indic_Conjunct_Break property, a symbol, which the grapheme rules use for Indic scripts.

Returns a symbol.

```scheme
(char-indic-break-property #\a)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`char-grapheme-break-property`](#char-grapheme-break-property).

### `char-grapheme-step`

```scheme
(char-grapheme-step char state)
```

`char-grapheme-step` takes one step of Unicode's grapheme-cluster rules. Starting with state 0, call it with each character in turn. It returns two values: `#t` when a cluster boundary falls before this character, and the next state.

Returns two values: a boolean and a fixnum.

```scheme
(char-grapheme-step #\a 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string-grapheme-count`](#string-grapheme-count), [`string-grapheme-span`](#string-grapheme-span).

### `string-grapheme-count`

```scheme
(string-grapheme-count string)
(string-grapheme-count string start)
(string-grapheme-count string start end)
```

`string-grapheme-count` returns the number of grapheme clusters, the characters a reader sees, in `string` or in the part from `start` to `end`. A letter with a combining accent is one cluster of two characters.

Returns a non-negative exact integer.

```scheme
(string-grapheme-count "e\x301;x")   ; => 2
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string-grapheme-span`](#string-grapheme-span), [`char-grapheme-step`](#char-grapheme-step).

### `string-grapheme-span`

```scheme
(string-grapheme-span string start)
(string-grapheme-span string start end)
```

`string-grapheme-span` returns the number of characters in the grapheme cluster that starts at `start`.

Returns a non-negative exact integer.

```scheme
(string-grapheme-span "e\x301;x" 0)  ; => 2
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string-grapheme-count`](#string-grapheme-count).

## Making strings

### `string?`

```scheme
(string? obj)
```

`string?` returns `#t` when `obj` is a string.

Returns `#t` or `#f`.

```scheme
(string? "abc")                      ; => #t
```

See also: [`mutable-string?`](#mutable-string), [`immutable-string?`](#immutable-string).

### `mutable-string?`

```scheme
(mutable-string? obj)
```

`mutable-string?` returns `#t` when `obj` is a string that can be changed.

Returns `#t` or `#f`.

```scheme
(mutable-string? (make-string 2))    ; => #t
```

See also: [`immutable-string?`](#immutable-string).

### `immutable-string?`

```scheme
(immutable-string? obj)
```

`immutable-string?` returns `#t` when `obj` is a string that cannot be changed, such as one made by `string->immutable-string`.

Returns `#t` or `#f`.

```scheme
(immutable-string? (string->immutable-string "x"))   ; => #t
```

See also: [`string->immutable-string`](#string-immutable-string).

### `make-string`

```scheme
(make-string n)
(make-string n char)
```

`make-string` returns a new string of `n` characters, each `char`. Without `char` the contents are unspecified.

Returns a string.

```scheme
(make-string 3 #\*)                  ; => "***"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string`](#string-1), [`string-fill!`](#string-fill).

### `string`

```scheme
(string char ...)
```

`string` returns a new string of its character arguments.

Returns a string.

```scheme
(string #\h #\i)                     ; => "hi"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-string`](#make-string), [`list->string`](#list-string).

### `string-copy`

```scheme
(string-copy string)
```

`string-copy` returns a new mutable string with the same characters.

Returns a string.

```scheme
(string-copy "abc")                  ; => "abc"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string-copy!`](#string-copy-1), [`substring`](#substring).

### `string->immutable-string`

```scheme
(string->immutable-string string)
```

`string->immutable-string` returns an immutable string with the same characters, or the string itself when it is already immutable.

Returns an immutable string.

```scheme
(immutable-string? (string->immutable-string (string #\a)))   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`immutable-string?`](#immutable-string).

### `string-append`

```scheme
(string-append string ...)
```

`string-append` returns a new string of the characters of its arguments, in order.

Returns a string.

```scheme
(string-append "foo" "-" "bar")      ; => "foo-bar"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string-append-immutable`](#string-append-immutable), [`substring`](#substring).

### `string-append-immutable`

```scheme
(string-append-immutable string ...)
```

`string-append-immutable` is like `string-append`, but returns an immutable string. When there is only one argument and it is already immutable, that argument itself may be returned.

Returns an immutable string.

```scheme
(immutable-string? (string-append-immutable "a" "b"))   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string-append`](#string-append).

### `substring`

```scheme
(substring string start end)
```

`substring` returns a new string of the characters of `string` from `start` up to, but not including, `end`.

Returns a string.

```scheme
(substring "hello world" 6 11)       ; => "world"
```

Errors: An index out of range, or `start` after `end`, raises a condition of type `&assertion`.

See also: [`string-copy`](#string-copy), [`string-append`](#string-append).

### `list->string`

```scheme
(list->string list)
```

`list->string` returns a new string of the characters in `list`.

Returns a string.

```scheme
(list->string '(#\o #\k))            ; => "ok"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string->list`](#string-list).

### `string->list`

```scheme
(string->list string)
```

`string->list` returns a list of the characters of a string.

Returns a list.

```scheme
(string->list "abc")                 ; => (#\a #\b #\c)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`list->string`](#list-string).

## Using strings

### `string-length`

```scheme
(string-length string)
```

`string-length` returns the number of characters in a string.

Returns a non-negative exact integer.

```scheme
(string-length "hello")              ; => 5
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string-ref`](#string-ref).

### `string-ref`

```scheme
(string-ref string index)
```

`string-ref` returns the character at `index` of a string, counting from 0.

Returns a character.

```scheme
(string-ref "hello" 1)               ; => #\e
```

Errors: An index out of range raises a condition: `Exception in string-ref: 9 is not a valid index for "hello"`.

See also: [`string-set!`](#string-set), [`string-length`](#string-length).

### `string-set!`

```scheme
(string-set! string index char)
```

`string-set!` stores `char` at `index` of a mutable string.

Returns an unspecified value.

```scheme
(define s (make-string 3 #\a))
(string-set! s 0 #\b)
s                                    ; => "baa"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string-ref`](#string-ref), [`string-fill!`](#string-fill).

### `string-fill!`

```scheme
(string-fill! string char)
```

`string-fill!` stores `char` in every position of a mutable string.

Returns an unspecified value.

```scheme
(define s (make-string 3))
(string-fill! s #\z)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`substring-fill!`](#substring-fill).

### `substring-fill!`

```scheme
(substring-fill! string start end char)
```

`substring-fill!` stores `char` in the positions of `string` from `start` up to `end`.

Returns an unspecified value.

```scheme
(define s (make-string 5 #\.))
(substring-fill! s 1 3 #\x)
s                                    ; => ".xx.."
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string-fill!`](#string-fill).

### `string-copy!`

```scheme
(string-copy! src src-start dst dst-start n)
```

`string-copy!` copies `n` characters of `src`, from `src-start`, into the mutable string `dst` from `dst-start`. The ranges may overlap.

Returns an unspecified value.

```scheme
(define d (make-string 5 #\-))
(string-copy! "abc" 0 d 1 3)
d                                    ; => "-abc-"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string-copy`](#string-copy).

### `string-truncate!`

```scheme
(string-truncate! string n)
```

`string-truncate!` shortens a mutable string to its first `n` characters, in place, and returns it. With `n` of 0 it returns the empty string.

Returns a string.

```scheme
(define s (make-string 6 #\$))
(string-truncate! s 3)               ; => "$$$"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bytevector-truncate!`](07-bytevectors.md#bytevector-truncate).

### `string-for-each`

```scheme
(string-for-each procedure string1 string2 ...)
```

`string-for-each` applies `procedure` to the characters of the strings, in order, for its effect.

Returns an unspecified value.

```scheme
(string-for-each (lambda (c) (display (char-upcase c))) "abc")   ; prints ABC
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`for-each`](03-pairs-and-lists.md#for-each), [`string->list`](#string-list).

## String comparison

### `string=?`

```scheme
(string=? string1 string2 ...)
```

`string=?` returns `#t` when its arguments, all strings, are all equal, and `#f` otherwise.

Strings are compared character by character, by Unicode scalar value. A string that is a proper prefix of another is less than it.

In Chez Scheme one argument is enough, and the result is then `#t`. The R6RS form needs at least two.

Returns `#t` or `#f`.

```scheme
(string=? "apple" "banana")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string<?`](#string-3), [`string<=?`](#string-4), [`string>?`](#string-5), [`string>=?`](#string-6).

### `string<?`

```scheme
(string<? string1 string2 ...)
```

`string<?` returns `#t` when its arguments, all strings, are strictly increasing, and `#f` otherwise.

Strings are compared character by character, by Unicode scalar value. A string that is a proper prefix of another is less than it.

In Chez Scheme one argument is enough, and the result is then `#t`. The R6RS form needs at least two.

Returns `#t` or `#f`.

```scheme
(string<? "apple" "banana")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string<=?`](#string-4), [`string=?`](#string-2), [`string>?`](#string-5), [`string>=?`](#string-6).

### `string<=?`

```scheme
(string<=? string1 string2 ...)
```

`string<=?` returns `#t` when its arguments, all strings, are non-decreasing, and `#f` otherwise.

Strings are compared character by character, by Unicode scalar value. A string that is a proper prefix of another is less than it.

In Chez Scheme one argument is enough, and the result is then `#t`. The R6RS form needs at least two.

Returns `#t` or `#f`.

```scheme
(string<=? "apple" "banana")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string<?`](#string-3), [`string=?`](#string-2), [`string>?`](#string-5), [`string>=?`](#string-6).

### `string>?`

```scheme
(string>? string1 string2 ...)
```

`string>?` returns `#t` when its arguments, all strings, are strictly decreasing, and `#f` otherwise.

Strings are compared character by character, by Unicode scalar value. A string that is a proper prefix of another is less than it.

In Chez Scheme one argument is enough, and the result is then `#t`. The R6RS form needs at least two.

Returns `#t` or `#f`.

```scheme
(string>? "apple" "banana")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string<?`](#string-3), [`string<=?`](#string-4), [`string=?`](#string-2), [`string>=?`](#string-6).

### `string>=?`

```scheme
(string>=? string1 string2 ...)
```

`string>=?` returns `#t` when its arguments, all strings, are non-increasing, and `#f` otherwise.

Strings are compared character by character, by Unicode scalar value. A string that is a proper prefix of another is less than it.

In Chez Scheme one argument is enough, and the result is then `#t`. The R6RS form needs at least two.

Returns `#t` or `#f`.

```scheme
(string>=? "apple" "banana")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string<?`](#string-3), [`string<=?`](#string-4), [`string=?`](#string-2), [`string>?`](#string-5).

### `string-ci=?`

```scheme
(string-ci=? string1 string2 ...)
```

`string-ci=?` returns `#t` when its arguments, all strings, are all equal, and `#f` otherwise.

Strings are compared character by character, by Unicode scalar value, after both are case-folded with `string-foldcase`. A string that is a proper prefix of another is less than it.

In Chez Scheme one argument is enough, and the result is then `#t`. The R6RS form needs at least two.

Returns `#t` or `#f`.

```scheme
(string-ci=? "Apple" "apple")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string-ci<?`](#string-ci-1), [`string-ci<=?`](#string-ci-2), [`string-ci>?`](#string-ci-3), [`string-ci>=?`](#string-ci-4).

### `string-ci<?`

```scheme
(string-ci<? string1 string2 ...)
```

`string-ci<?` returns `#t` when its arguments, all strings, are strictly increasing, and `#f` otherwise.

Strings are compared character by character, by Unicode scalar value, after both are case-folded with `string-foldcase`. A string that is a proper prefix of another is less than it.

In Chez Scheme one argument is enough, and the result is then `#t`. The R6RS form needs at least two.

Returns `#t` or `#f`.

```scheme
(string-ci<? "Apple" "apple")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string-ci<=?`](#string-ci-2), [`string-ci=?`](#string-ci), [`string-ci>?`](#string-ci-3), [`string-ci>=?`](#string-ci-4).

### `string-ci<=?`

```scheme
(string-ci<=? string1 string2 ...)
```

`string-ci<=?` returns `#t` when its arguments, all strings, are non-decreasing, and `#f` otherwise.

Strings are compared character by character, by Unicode scalar value, after both are case-folded with `string-foldcase`. A string that is a proper prefix of another is less than it.

In Chez Scheme one argument is enough, and the result is then `#t`. The R6RS form needs at least two.

Returns `#t` or `#f`.

```scheme
(string-ci<=? "Apple" "apple")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string-ci<?`](#string-ci-1), [`string-ci=?`](#string-ci), [`string-ci>?`](#string-ci-3), [`string-ci>=?`](#string-ci-4).

### `string-ci>?`

```scheme
(string-ci>? string1 string2 ...)
```

`string-ci>?` returns `#t` when its arguments, all strings, are strictly decreasing, and `#f` otherwise.

Strings are compared character by character, by Unicode scalar value, after both are case-folded with `string-foldcase`. A string that is a proper prefix of another is less than it.

In Chez Scheme one argument is enough, and the result is then `#t`. The R6RS form needs at least two.

Returns `#t` or `#f`.

```scheme
(string-ci>? "Apple" "apple")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string-ci<?`](#string-ci-1), [`string-ci<=?`](#string-ci-2), [`string-ci=?`](#string-ci), [`string-ci>=?`](#string-ci-4).

### `string-ci>=?`

```scheme
(string-ci>=? string1 string2 ...)
```

`string-ci>=?` returns `#t` when its arguments, all strings, are non-increasing, and `#f` otherwise.

Strings are compared character by character, by Unicode scalar value, after both are case-folded with `string-foldcase`. A string that is a proper prefix of another is less than it.

In Chez Scheme one argument is enough, and the result is then `#t`. The R6RS form needs at least two.

Returns `#t` or `#f`.

```scheme
(string-ci>=? "Apple" "apple")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string-ci<?`](#string-ci-1), [`string-ci<=?`](#string-ci-2), [`string-ci=?`](#string-ci), [`string-ci>?`](#string-ci-3).

## Case and normalisation

### `string-upcase`

```scheme
(string-upcase string)
```

`string-upcase` returns a new string in upper case. Unicode rules apply, so the result may differ in length.

Returns a string.

```scheme
(string-upcase "Straße")             ; => "STRASSE"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string-downcase`](#string-downcase), [`char-upcase`](#char-upcase).

### `string-downcase`

```scheme
(string-downcase string)
```

`string-downcase` returns a new string in lower case.

Returns a string.

```scheme
(string-downcase "HELLO")            ; => "hello"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string-upcase`](#string-upcase).

### `string-titlecase`

```scheme
(string-titlecase string)
```

`string-titlecase` returns a new string in which the first letter of each word is in title case and the rest in lower case.

Returns a string.

```scheme
(string-titlecase "hello world")     ; => "Hello World"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string-upcase`](#string-upcase).

### `string-foldcase`

```scheme
(string-foldcase string)
```

`string-foldcase` returns the case-folded form of a string, used for comparisons that ignore case.

Returns a string.

```scheme
(string-foldcase "ABC")              ; => "abc"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string-ci=?`](#string-ci).

### `string-normalize-nfd`

```scheme
(string-normalize-nfd string)
```

`string-normalize-nfd` returns the Unicode Normalization Form D of a string, which is canonical decomposition.

Returns a string.

```scheme
(string-length (string-normalize-nfd "é"))   ; => 2
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string-normalize-nfc`](#string-normalize-nfc).

### `string-normalize-nfkd`

```scheme
(string-normalize-nfkd string)
```

`string-normalize-nfkd` returns the Unicode Normalization Form KD of a string, which is compatibility decomposition.

Returns a string.

```scheme
(string-normalize-nfkd "ﬁ")          ; => "fi"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string-normalize-nfkc`](#string-normalize-nfkc).

### `string-normalize-nfc`

```scheme
(string-normalize-nfc string)
```

`string-normalize-nfc` returns the Unicode Normalization Form C of a string, which is canonical decomposition followed by composition.

Returns a string.

```scheme
(string-length (string-normalize-nfc "e\x301;"))   ; => 1
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string-normalize-nfd`](#string-normalize-nfd).

### `string-normalize-nfkc`

```scheme
(string-normalize-nfkc string)
```

`string-normalize-nfkc` returns the Unicode Normalization Form KC of a string.

Returns a string.

```scheme
(string-normalize-nfkc "ﬁ")          ; => "fi"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string-normalize-nfkd`](#string-normalize-nfkd).

## Hashing

### `string-hash`

```scheme
(string-hash string)
```

`string-hash` returns a hash value for a string, for use with `make-hashtable` and `string=?`.

Returns a non-negative exact integer.

```scheme
(define h (make-hashtable string-hash string=?))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string-ci-hash`](#string-ci-hash), [`make-hashtable`](08-boxes-hashtables-and-enumerations.md#make-hashtable).

### `string-ci-hash`

```scheme
(string-ci-hash string)
```

`string-ci-hash` returns a hash value for a string that ignores case, for use with `string-ci=?`.

Returns a non-negative exact integer.

```scheme
(define h (make-hashtable string-ci-hash string-ci=?))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string-hash`](#string-hash).
