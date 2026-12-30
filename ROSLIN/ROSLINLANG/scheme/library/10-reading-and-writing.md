# Reading and writing

This chapter describes the procedures that read and write through ports: bytes, characters, strings, lines and whole Scheme data, the formatted output of `format` and `printf`, the pretty printer, the parameters that control how values are printed, and fasl, Chez Scheme's fast binary form of data.

## Reading bytes

### `get-u8`

```scheme
(get-u8 port)
```

`get-u8` reads one byte from a binary input port, or returns the end-of-file object.

Returns an octet, or the end-of-file object.

```scheme
(get-u8 (open-bytevector-input-port #vu8(5)))   ; => 5
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`lookahead-u8`](#lookahead-u8), [`put-u8`](#put-u8).

### `lookahead-u8`

```scheme
(lookahead-u8 port)
```

`lookahead-u8` returns the next byte of a binary input port without consuming it.

Returns an octet, or the end-of-file object.

```scheme
(lookahead-u8 (open-bytevector-input-port #vu8(5)))   ; => 5
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`get-u8`](#get-u8).

### `unget-u8`

```scheme
(unget-u8 port octet)
```

`unget-u8` pushes a byte back onto a binary input port, so the next read returns it. The end-of-file object may also be pushed back.

Returns an unspecified value.

```scheme
(define p (open-bytevector-input-port #vu8(1)))
(unget-u8 p (get-u8 p))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`get-u8`](#get-u8).

### `get-bytevector-n`

```scheme
(get-bytevector-n port n)
```

`get-bytevector-n` reads up to `n` bytes and returns them as a new bytevector, or the end-of-file object when none are left.

Returns a bytevector, or the end-of-file object.

```scheme
(get-bytevector-n (open-bytevector-input-port #vu8(1 2 3)) 2)   ; => #vu8(1 2)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`get-bytevector-n!`](#get-bytevector-n-1), [`get-bytevector-all`](#get-bytevector-all).

### `get-bytevector-n!`

```scheme
(get-bytevector-n! port bytevector start n)
```

`get-bytevector-n!` reads up to `n` bytes into `bytevector` from `start`, and returns how many it read, or the end-of-file object.

Returns a count, or the end-of-file object.

```scheme
(define b (make-bytevector 4 0))
(get-bytevector-n! (open-bytevector-input-port #vu8(9 9)) b 0 4)   ; => 2
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`get-bytevector-n`](#get-bytevector-n).

### `get-bytevector-some`

```scheme
(get-bytevector-some port)
```

`get-bytevector-some` reads the bytes that are available, at least one unless at the end of the data, without waiting for more.

Returns a bytevector, or the end-of-file object.

```scheme
(get-bytevector-some (open-bytevector-input-port #vu8(1 2)))   ; => #vu8(1 2)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`get-bytevector-n`](#get-bytevector-n).

### `get-bytevector-some!`

```scheme
(get-bytevector-some! port bytevector start n)
```

`get-bytevector-some!` reads available bytes into `bytevector`, as `get-bytevector-some` does, and returns the count.

Returns a count, or the end-of-file object.

```scheme
(get-bytevector-some! p buf 0 64)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`get-bytevector-some`](#get-bytevector-some).

### `get-bytevector-all`

```scheme
(get-bytevector-all port)
```

`get-bytevector-all` reads all the remaining bytes of a binary input port.

Returns a bytevector, or the end-of-file object.

```scheme
(call-with-port (open-file-input-port "/etc/hostname") get-bytevector-all)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`get-string-all`](#get-string-all).

## Reading characters and lines

### `get-char`

```scheme
(get-char port)
```

`get-char` reads one character from a textual input port, or returns the end-of-file object.

Returns a character, or the end-of-file object.

```scheme
(get-char (open-input-string "hi"))  ; => #\h
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`read-char`](#read-char), [`lookahead-char`](#lookahead-char).

### `lookahead-char`

```scheme
(lookahead-char port)
```

`lookahead-char` returns the next character of a textual input port without consuming it.

Returns a character, or the end-of-file object.

```scheme
(lookahead-char (open-input-string "hi"))   ; => #\h
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`peek-char`](#peek-char).

### `unget-char`

```scheme
(unget-char port char)
```

`unget-char` pushes a character back onto a textual input port.

Returns an unspecified value.

```scheme
(define p (open-input-string "x"))
(unget-char p (get-char p))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`unread-char`](#unread-char).

### `read-char`

```scheme
(read-char)
(read-char port)
```

`read-char` reads one character from the port, the current input port by default.

Returns a character, or the end-of-file object.

```scheme
(read-char (open-input-string "z"))  ; => #\z
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`get-char`](#get-char), [`peek-char`](#peek-char).

### `peek-char`

```scheme
(peek-char)
(peek-char port)
```

`peek-char` returns the next character of the port without consuming it.

Returns a character, or the end-of-file object.

```scheme
(peek-char (open-input-string "z"))  ; => #\z
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`lookahead-char`](#lookahead-char).

### `unread-char`

```scheme
(unread-char char)
(unread-char char port)
```

`unread-char` pushes the character just read back onto the port.

Returns an unspecified value.

```scheme
(define p (open-input-string "q"))
(unread-char (read-char p) p)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`unget-char`](#unget-char).

### `get-string-n`

```scheme
(get-string-n port n)
```

`get-string-n` reads up to `n` characters and returns them as a string, or the end-of-file object.

Returns a string, or the end-of-file object.

```scheme
(get-string-n (open-input-string "abcdef") 3)   ; => "abc"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`get-string-n!`](#get-string-n-1).

### `get-string-n!`

```scheme
(get-string-n! port string start n)
```

`get-string-n!` reads up to `n` characters into `string` from `start`, and returns the count, or the end-of-file object.

Returns a count, or the end-of-file object.

```scheme
(define s (make-string 3))
(get-string-n! (open-input-string "xyz") s 0 3)   ; => 3
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`get-string-n`](#get-string-n).

### `get-string-some`

```scheme
(get-string-some port)
```

`get-string-some` reads the characters that are available, without waiting for more.

Returns a string, or the end-of-file object.

```scheme
(get-string-some (open-input-string "abc"))   ; => "abc"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`get-string-n`](#get-string-n).

### `get-string-some!`

```scheme
(get-string-some! port string start n)
```

`get-string-some!` reads available characters into `string`, and returns the count.

Returns a count, or the end-of-file object.

```scheme
(get-string-some! p buf 0 80)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`get-string-some`](#get-string-some).

### `get-string-all`

```scheme
(get-string-all port)
```

`get-string-all` reads all the remaining characters of a textual input port.

Returns a string, or the end-of-file object.

```scheme
(get-string-all (open-input-string "all of it"))   ; => "all of it"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`get-line`](#get-line).

### `get-line`

```scheme
(get-line port)
```

`get-line` reads characters up to the next newline and returns them, without the newline, or the end-of-file object at the end.

Returns a string, or the end-of-file object.

```scheme
(define p (open-input-string "one\ntwo"))
(get-line p)                         ; => "one"
(get-line p)                         ; => "two"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`get-string-all`](#get-string-all), [`read-char`](#read-char).

### `block-read`

```scheme
(block-read port string)
(block-read port string n)
```

`block-read` reads up to `n` characters, by default the string's length, into `string` in one operation, and returns how many it read, or the end-of-file object.

Returns a count, or the end-of-file object.

```scheme
(define buf (make-string 100))
(block-read (open-input-string "abc") buf)   ; => 3
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`block-write`](#block-write), [`get-string-n!`](#get-string-n-1).

## Reading data

### `read`

```scheme
(read)
(read port)
```

`read` reads the next datum from the port, the current input port by default. It parses the written forms of lists, vectors, numbers, strings, symbols and the rest, as the lexical syntax describes. The engine uses it to read each form of a buffer.

Returns a datum, or the end-of-file object.

```scheme
(read (open-input-string "(1 \"two\" #(3))"))   ; => (1 "two" #(3))
```

Errors: Text that is not valid syntax raises a `&lexical` condition.

See also: [`get-datum`](#get-datum), [`write`](#write), [`read-token`](#read-token).

### `get-datum`

```scheme
(get-datum port)
```

`get-datum` reads one datum, the written form of a Scheme value, from a textual input port, as `read` does.

Returns an object.

```scheme
(get-datum (open-input-string "(a . b)"))   ; => (a . b)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`read`](#read), [`put-datum`](#put-datum).

### `get-datum/annotations`

```scheme
(get-datum/annotations port sfd position)
```

`get-datum/annotations` reads a datum like `get-datum`, but returns it with annotations that record where each part came from in the source, and the position after it. `sfd` is a source-file descriptor and `position` is the character position where reading starts.

Returns two values: the annotated datum and the next position.

```scheme
(define sfd (make-source-file-descriptor "x.ss" (open-bytevector-input-port #vu8())))
(get-datum/annotations (open-input-string "(f 1)") sfd 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-annotation`](18-source-objects.md#make-annotation), [`source-file-descriptor`](18-source-objects.md#source-file-descriptor).

### `read-token`

```scheme
(read-token)
(read-token port)
(read-token port sfd position)
```

`read-token` reads one token of Scheme's lexical syntax and returns four values: the token's type, such as `atomic`, `lparen` or `quote`, its value, and its start and end positions (or `#f`).

Returns four values.

```scheme
(read-token (open-input-string "42 rest"))   ; returns atomic, 42, and two positions
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`read`](#read).

## Writing bytes

### `put-u8`

```scheme
(put-u8 port octet)
```

`put-u8` writes one byte to a binary output port.

Returns an unspecified value.

```scheme
(call-with-bytevector-output-port (lambda (p) (put-u8 p 255)))   ; => #vu8(255)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`get-u8`](#get-u8), [`put-bytevector`](#put-bytevector).

### `put-bytevector`

```scheme
(put-bytevector port bytevector)
(put-bytevector port bytevector start)
(put-bytevector port bytevector start n)
```

`put-bytevector` writes the bytes of a bytevector, or `n` of them from `start`, to a binary output port.

Returns an unspecified value.

```scheme
(call-with-bytevector-output-port (lambda (p) (put-bytevector p #vu8(1 2 3) 1)))   ; => #vu8(2 3)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`put-u8`](#put-u8), [`put-bytevector-some`](#put-bytevector-some).

### `put-bytevector-some`

```scheme
(put-bytevector-some port bytevector)
(put-bytevector-some port bytevector start)
(put-bytevector-some port bytevector start n)
```

`put-bytevector-some` writes as many of the bytes as it can without blocking, at least one, and returns the count.

Returns a count.

```scheme
(put-bytevector-some out #vu8(1 2 3))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`put-bytevector`](#put-bytevector).

## Writing characters and strings

### `put-char`

```scheme
(put-char port char)
```

`put-char` writes one character to a textual output port.

Returns an unspecified value.

```scheme
(put-char (current-output-port) #\!)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`write-char`](#write-char), [`put-string`](#put-string).

### `write-char`

```scheme
(write-char char)
(write-char char port)
```

`write-char` writes one character to the port, the current output port by default.

Returns an unspecified value.

```scheme
(write-char #\x)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`put-char`](#put-char).

### `put-string`

```scheme
(put-string port string)
(put-string port string start)
(put-string port string start n)
```

`put-string` writes a string, or `n` of its characters from `start`, to a textual output port. The Declaritive library uses it to build its lines.

Returns an unspecified value.

```scheme
(put-string (current-output-port) "hello\n")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`put-char`](#put-char), [`display`](#display).

### `put-string-some`

```scheme
(put-string-some port string)
(put-string-some port string start)
(put-string-some port string start n)
```

`put-string-some` writes as many characters as it can without blocking, at least one, and returns the count.

Returns a count.

```scheme
(put-string-some (current-output-port) "abc")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`put-string`](#put-string).

### `display-string`

```scheme
(display-string string)
(display-string string port)
```

`display-string` writes the characters of a string, as `display` does, but only for strings, and slightly faster.

Returns an unspecified value.

```scheme
(display-string "plain text")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`display`](#display), [`put-string`](#put-string).

### `block-write`

```scheme
(block-write port string)
(block-write port string n)
```

`block-write` writes the first `n` characters of `string`, by default all of them, in one operation.

Returns an unspecified value.

```scheme
(block-write (current-output-port) "abc\n")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`block-read`](#block-read), [`put-string`](#put-string).

### `newline`

```scheme
(newline)
(newline port)
```

`newline` writes a newline character to the port, the current output port by default.

Returns an unspecified value.

```scheme
(display "line") (newline)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fresh-line`](#fresh-line).

### `fresh-line`

```scheme
(fresh-line)
(fresh-line port)
```

`fresh-line` writes a newline unless the port is already at the beginning of a line.

Returns an unspecified value.

```scheme
(display "a") (fresh-line) (fresh-line)   ; prints one newline only
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`newline`](#newline), [`port-bol?`](09-ports-and-transcoders.md#port-bol).

## Writing data

### `write`

```scheme
(write obj)
(write obj port)
```

`write` writes the written form of `obj`, with strings in quotes with escapes, characters as `#\x`, and symbols in bars where they need them. `read` can read back what `write` writes. Cycles are written with labels when `print-graph` is true.

Returns an unspecified value.

```scheme
(write "say \"hi\"")                 ; prints "say \"hi\""
(write #\a)                          ; prints #\a
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`display`](#display), [`read`](#read), [`print-graph`](#print-graph).

### `display`

```scheme
(display obj)
(display obj port)
```

`display` writes `obj` for people to read, with strings without quotes and characters as themselves. It writes to the current output port by default.

Returns an unspecified value.

```scheme
(display "say \"hi\"")               ; prints say "hi"
(display '(1 #\a "b"))               ; prints (1 a b)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`write`](#write), [`printf`](#printf).

### `put-datum`

```scheme
(put-datum port obj)
```

`put-datum` writes the written form of `obj` to a textual output port, as `write` does.

Returns an unspecified value.

```scheme
(put-datum (current-output-port) '(a "b"))   ; prints (a "b")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`get-datum`](#get-datum), [`write`](#write).

## Formatted output

### `format`

```scheme
(format format-string obj ...)
(format #f format-string obj ...)
(format #t format-string obj ...)
(format port format-string obj ...)
```

`format` builds text from `format-string` and the objects. Ordinary characters are copied. A directive, which is a tilde followed by a letter, inserts the next object or performs another action. With a string first, or `#f`, it returns the text. With `#t` it writes to the current output port, and with a port it writes there.

The common directives are `~a` (as `display` writes), `~s` (as `write` writes), `~d`, `~b`, `~o` and `~x` (an integer in decimal, binary, octal or hex), `~%` or `~n` (a newline), `~~` (a tilde), `~c` (a character), `~f` and `~e` (fixed and exponential flonums), and `~{...~}` (iterate over a list). Chez Scheme's `format` follows Common Lisp's, including column, padding and conditional directives.

Returns a string, or an unspecified value when writing to a port.

```scheme
(format "~a has ~s items" "basket" 3)   ; => "basket has 3 items"
(format "~x" 255)                    ; => "FF"
(format "~{~a~^, ~}" '(1 2 3))       ; => "1, 2, 3"
(format "~8,3f" 3.14159)             ; => "   3.142"
```

Errors: A directive with no object left raises a condition: `too few arguments for control string`.

See also: [`printf`](#printf), [`fprintf`](#fprintf), [`display`](#display), [`write`](#write).

### `printf`

```scheme
(printf format-string obj ...)
```

`printf` writes the text that `format` would build to the current output port. In the IDE that is the REPL.

Returns an unspecified value.

```scheme
(printf "~a squared is ~a~%" 7 (* 7 7))   ; prints 7 squared is 49
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`format`](#format), [`fprintf`](#fprintf).

### `fprintf`

```scheme
(fprintf port format-string obj ...)
```

`fprintf` writes the text that `format` would build to `port`.

Returns an unspecified value.

```scheme
(call-with-output-file "/tmp/report.txt"
  (lambda (o) (fprintf o "total: ~a~%" 42)) 'replace)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`printf`](#printf), [`format`](#format).

## The pretty printer

### `pretty-print`

```scheme
(pretty-print obj)
(pretty-print obj port)
```

`pretty-print` writes `obj` as `write` does, but breaks it across lines and indents it to show its structure, within `pretty-line-length` columns. It ends with a newline.

Returns an unspecified value.

```scheme
(pretty-print '(define (f x) (let loop ([i 0]) (if (< i x) (begin (display i) (loop (+ i 1)))))))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`pretty-line-length`](#pretty-line-length), [`pretty-format`](#pretty-format), [`pretty-file`](#pretty-file).

### `pretty-file`

```scheme
(pretty-file in-path out-path)
```

`pretty-file` reads every datum of the file `in-path` and writes it, pretty-printed, to the file `out-path`. Comments are lost.

Returns an unspecified value.

```scheme
(pretty-file "/tmp/messy.ss" "/tmp/tidy.ss")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`pretty-print`](#pretty-print).

### `pretty-format`

```scheme
(pretty-format symbol)
(pretty-format symbol format)
```

`pretty-format` reads or sets how `pretty-print` lays out a form whose first element is `symbol`. The format is a pattern of the form's parts and line breaks, in the style used by the built-in formats for `let`, `define` and `if`.

Returns the format, or an unspecified value when setting.

```scheme
(pretty-format 'let)
(pretty-format 'my-let (pretty-format 'let))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`pretty-print`](#pretty-print).

### `pretty-line-length`

```scheme
(pretty-line-length)
(pretty-line-length n)
```

`pretty-line-length` is a parameter whose value is the number of columns `pretty-print` tries to fit within. The default is 75.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(parameterize ([pretty-line-length 40]) (pretty-print (iota 30)))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`pretty-print`](#pretty-print), [`pretty-one-line-limit`](#pretty-one-line-limit).

### `pretty-one-line-limit`

```scheme
(pretty-one-line-limit)
(pretty-one-line-limit n)
```

`pretty-one-line-limit` is a parameter. A form shorter than its value in characters is printed on one line when it fits. The default is 60.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(pretty-one-line-limit)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`pretty-line-length`](#pretty-line-length).

### `pretty-initial-indent`

```scheme
(pretty-initial-indent)
(pretty-initial-indent n)
```

`pretty-initial-indent` is a parameter whose value is the column that `pretty-print` assumes its output starts at. The default is 0.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(pretty-initial-indent)              ; => 0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`pretty-standard-indent`](#pretty-standard-indent).

### `pretty-standard-indent`

```scheme
(pretty-standard-indent)
(pretty-standard-indent n)
```

`pretty-standard-indent` is a parameter whose value is the number of columns by which `pretty-print` indents the body of a form. The default is 1.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(pretty-standard-indent)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`pretty-initial-indent`](#pretty-initial-indent).

### `pretty-maximum-lines`

```scheme
(pretty-maximum-lines)
(pretty-maximum-lines n)
```

`pretty-maximum-lines` is a parameter whose value is the largest number of lines `pretty-print` writes for one object, or `#f` (the default) for no limit. When an object needs more, `pretty-print` stops with the condition `maximum-lines parameter exceeded`.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(parameterize ([pretty-maximum-lines 2]) (pretty-print (iota 20)))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`print-length`](#print-length).

## Print parameters

### `print-radix`

```scheme
(print-radix)
(print-radix n)
```

`print-radix` is a parameter whose value is the base in which `write` and `display` write exact numbers, from 2 to 36. The default is 10. In another base, numbers are written with a prefix such as `#x`, or `#36r`.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(parameterize ([print-radix 16]) (format "~s" 255))   ; => "#xFF"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`number->string`](01-numbers.md#number-string).

### `print-graph`

```scheme
(print-graph)
(print-graph obj)
```

`print-graph` is a parameter. When it is true, `write` marks shared and cyclic structure with labels such as `#0=` and `#0#`, so that the output can be read back with the same sharing. The default is `#f`, in which case writing a cyclic structure never finishes.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(define l (list 1 2))
(set-cdr! (cdr l) l)
(parameterize ([print-graph #t]) (format "~s" l))   ; => "#0=(1 2 . #0#)"
```

See also: [`write`](#write).

### `print-length`

```scheme
(print-length)
(print-length n)
```

`print-length` is a parameter whose value is the largest number of elements of a list or vector that `write` and `display` print, or `#f` (the default) for all. Elements beyond the limit appear as `...`.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(parameterize ([print-length 3]) (format "~s" (iota 10)))   ; => "(0 1 2 ...)"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`print-level`](#print-level).

### `print-level`

```scheme
(print-level)
(print-level n)
```

`print-level` is a parameter whose value is the depth to which nested lists and vectors are printed, or `#f` (the default) for any depth. A list or vector at a deeper level appears as `(...)` or `#(...)`.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(parameterize ([print-level 2]) (format "~s" '(1 (2 (3 (4))))))   ; => "(1 (2 (...)))"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`print-length`](#print-length).

### `print-brackets`

```scheme
(print-brackets)
(print-brackets obj)
```

`print-brackets` is a parameter. When it is true (the default), `pretty-print` writes some forms, such as the bindings of `let`, with square brackets.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(print-brackets)                     ; => #t
```

See also: [`pretty-print`](#pretty-print).

### `print-char-name`

```scheme
(print-char-name)
(print-char-name obj)
```

`print-char-name` is a parameter. When it is true, `write` uses the names given to characters with `char-name`. The default is `#f`.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(print-char-name)                    ; => #f
```

See also: [`char-name`](05-characters-and-strings.md#char-name).

### `print-extended-identifiers`

```scheme
(print-extended-identifiers)
(print-extended-identifiers obj)
```

`print-extended-identifiers` is a parameter. When it is true, `write` writes symbols that only Chez Scheme's extended syntax can read, such as `1+`, without bars. The default is `#f`, which writes them with bars, as `|1+|`, so that any R6RS reader can read them.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(print-extended-identifiers)         ; => #f
```

See also: [`write`](#write).

### `print-gensym`

```scheme
(print-gensym)
(print-gensym obj)
```

`print-gensym` is a parameter that controls how gensyms are written. `#t` (the default) writes the form `#{pretty unique}`, which reads back as the same gensym. `pretty` writes only the pretty name with a prefix of `#:`, and `#f` writes the pretty name alone.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(parameterize ([print-gensym #f]) (format "~s" (gensym "x")))   ; => "x"
```

See also: [`gensym`](04-symbols.md#gensym).

### `print-positive-exponent-sign`

```scheme
(print-positive-exponent-sign)
(print-positive-exponent-sign obj)
```

`print-positive-exponent-sign` is a parameter. When it is true, flonums with a positive exponent are written with a plus sign, as `1e+30`. The default is `#f`.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(print-positive-exponent-sign)       ; => #f
```

See also: [`print-precision`](#print-precision).

### `print-precision`

```scheme
(print-precision)
(print-precision n)
```

`print-precision` is a parameter whose value is the number of significant digits used to write flonums, or `#f` (the default) for the fewest digits that read back to the same flonum.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(parameterize ([print-precision 3]) (format "~s" 3.14159))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`print-select-flonum-exponential-format`](#print-select-flonum-exponential-format).

### `print-select-flonum-exponential-format`

```scheme
(print-select-flonum-exponential-format)
(print-select-flonum-exponential-format procedure)
```

`print-select-flonum-exponential-format` is a parameter. Its value is a procedure that decides whether a flonum is written in exponential form, given its sign, digits and exponent.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(procedure? (print-select-flonum-exponential-format))   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`print-precision`](#print-precision).

### `print-subnormal-precision`

```scheme
(print-subnormal-precision)
(print-subnormal-precision obj)
```

`print-subnormal-precision` is a parameter. When it is true (the default), subnormal flonums are written with only the digits they really carry.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(print-subnormal-precision)
```

See also: [`print-precision`](#print-precision).

### `print-record`

```scheme
(print-record)
(print-record obj)
```

`print-record` is a parameter. When it is true (the default), records are written with their type name and fields, as `#[name field ...]`. When it is `#f` they are written as `#<record name>`.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(print-record)                       ; => #t
```

See also: [`record-writer`](../language/07-records.md#record-writer).

### `print-unicode`

```scheme
(print-unicode)
(print-unicode obj)
```

`print-unicode` is a parameter. When it is true (the default), `write` writes characters outside ASCII as themselves. When it is `#f`, it writes them as hex escapes. Text that reaches the RISC OS window is converted to Latin-1, so characters beyond Latin-1 appear as `?` there.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(parameterize ([print-unicode #f]) (format "~s" "λ"))   ; the λ is written as a hex escape
```

See also: [`write`](#write).

### `print-vector-length`

```scheme
(print-vector-length)
(print-vector-length obj)
```

`print-vector-length` is a parameter. When it is true, vectors are written with their length after the `#`, as `#3(a b c)`, and runs of the same last element are shortened. The default is `#f`.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(parameterize ([print-vector-length #t]) (format "~s" (make-vector 4 0)))   ; => "#4(0)"
```

See also: [`write`](#write).

## Fasl data

### `fasl-write`

```scheme
(fasl-write obj port)
(fasl-write obj port external?)
(fasl-write obj port external? omit-rtds?)
```

`fasl-write` writes `obj` to a binary output port in fasl format, Chez Scheme's fast-loading binary form. The format can hold any data except procedures, ports and some other objects, for example lists, vectors, strings, numbers, records with nongenerative types and hashtables. `fasl-read` reads it back.

Returns an unspecified value.

```scheme
(define bv (call-with-bytevector-output-port (lambda (p) (fasl-write '(1 #(2) "three") p))))
(fasl-read (open-bytevector-input-port bv))   ; => (1 #(2) "three")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fasl-read`](#fasl-read), [`fasl-file`](#fasl-file), [`fasl-compressed`](#fasl-compressed).

### `fasl-read`

```scheme
(fasl-read port)
(fasl-read port situation)
(fasl-read port situation externals)
```

`fasl-read` reads one object written by `fasl-write` from a binary input port, or returns the end-of-file object.

Returns an object, or the end-of-file object.

```scheme
(fasl-read (open-file-input-port "/tmp/data.fasl"))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fasl-write`](#fasl-write).

### `fasl-file`

```scheme
(fasl-file in-path out-path)
```

`fasl-file` reads every datum of the source file `in-path` and writes it, in fasl format, to `out-path`.

Returns an unspecified value.

```scheme
(fasl-file "/tmp/table.ss" "/tmp/table.fasl")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fasl-write`](#fasl-write).

### `fasl-compressed`

```scheme
(fasl-compressed)
(fasl-compressed obj)
```

`fasl-compressed` is a parameter. When it is true (the default), fasl output, including compiled files, is compressed in the format of `compress-format`.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(fasl-compressed)                    ; => #t
```

See also: [`compress-format`](07-bytevectors.md#compress-format), [`fasl-write`](#fasl-write).

### `fasl-strip-options`

```scheme
(fasl-strip-options option ...)
```

`fasl-strip-options` creates an enumeration set of options for `strip-fasl-file`. The options are `inspector-source`, `profile-source`, `source-annotations` and `compile-time-information`.

Returns an enumeration set.

```scheme
(strip-fasl-file "prog.so" "prog-small.so" (fasl-strip-options inspector-source))
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`strip-fasl-file`](16-compiling.md#strip-fasl-file).
