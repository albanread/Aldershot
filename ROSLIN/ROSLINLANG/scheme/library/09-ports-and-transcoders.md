# Ports and transcoders

A port is a source or a sink of data. Input ports are read from, output ports are written to, and some ports are both. A textual port carries characters and a binary port carries bytes. A transcoder joins a codec, an end-of-line style and an error-handling mode, and turns a binary port into a textual one.

Ports can be connected to files, to Linux file descriptors, to strings and bytevectors in memory, or to procedures. File names are Linux paths, and [Files and RISC OS names](../riscos/02-files-and-names.md) describes how they relate to RISC OS names.

In the IDE, the current output port and the current error port send their text to the REPL a line at a time. The current input port has nothing to read, so a read returns the end-of-file object immediately.

## Kinds of port

### `port?`

```scheme
(port? obj)
```

`port?` returns `#t` when `obj` is a port. A port is a source or sink of data: a file, a string, a bytevector, a terminal, or a procedure that supplies or accepts the data.

Returns `#t` or `#f`.

```scheme
(port? (current-output-port))        ; => #t
```

See also: [`input-port?`](#input-port), [`output-port?`](#output-port), [`textual-port?`](#textual-port).

### `input-port?`

```scheme
(input-port? obj)
```

`input-port?` returns `#t` when `obj` is a port that can be read from.

Returns `#t` or `#f`.

```scheme
(input-port? (open-input-string "x"))   ; => #t
```

See also: [`output-port?`](#output-port).

### `output-port?`

```scheme
(output-port? obj)
```

`output-port?` returns `#t` when `obj` is a port that can be written to.

Returns `#t` or `#f`.

```scheme
(output-port? (current-output-port)) ; => #t
```

See also: [`input-port?`](#input-port).

### `textual-port?`

```scheme
(textual-port? port)
```

`textual-port?` returns `#t` when the port reads or writes characters.

Returns `#t` or `#f`.

```scheme
(textual-port? (current-output-port))   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`binary-port?`](#binary-port).

### `binary-port?`

```scheme
(binary-port? port)
```

`binary-port?` returns `#t` when the port reads or writes bytes.

Returns `#t` or `#f`.

```scheme
(binary-port? (open-bytevector-input-port #vu8(1)))   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`textual-port?`](#textual-port).

### `file-port?`

```scheme
(file-port? port)
```

`file-port?` returns `#t` when the port is connected to a file descriptor: a file, a pipe or a terminal.

Returns `#t` or `#f`.

```scheme
(file-port? (open-input-string ""))  ; => #f
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`port-file-descriptor`](#port-file-descriptor).

### `port-closed?`

```scheme
(port-closed? port)
```

`port-closed?` returns `#t` when the port has been closed.

Returns `#t` or `#f`.

```scheme
(define p (open-input-string "x"))
(close-port p)
(port-closed? p)                     ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`close-port`](#close-port).

### `port-name`

```scheme
(port-name port)
```

`port-name` returns the name of a port, usually the path of its file.

Returns an object.

```scheme
(port-name (current-output-port))    ; => "stdout" in the IDE
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`set-port-name!`](#set-port-name).

### `set-port-name!`

```scheme
(set-port-name! port obj)
```

`set-port-name!` sets the name of a port.

Returns an unspecified value.

```scheme
(set-port-name! p "my data")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`port-name`](#port-name).

### `port-handler`

```scheme
(port-handler port)
```

`port-handler` returns the handler procedure of a port made by `make-input-port`, `make-output-port` or `make-input/output-port`.

Returns a procedure.

```scheme
(port-handler (make-output-port (lambda args #f) (make-string 0)))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-output-port`](#make-output-port).

## The end of file

### `eof-object`

```scheme
(eof-object)
```

`eof-object` returns the end-of-file object, the value that reading procedures return at the end of the data.

Returns the end-of-file object.

```scheme
(eof-object? (eof-object))           ; => #t
```

See also: [`eof-object?`](#eof-object-1).

### `eof-object?`

```scheme
(eof-object? obj)
```

`eof-object?` returns `#t` when `obj` is the end-of-file object.

Returns `#t` or `#f`.

```scheme
(eof-object? (read-char (open-input-string "")))   ; => #t
```

See also: [`eof-object`](#eof-object), [`port-eof?`](#port-eof).

### `port-eof?`

```scheme
(port-eof? port)
```

`port-eof?` returns `#t` when the next read from the input port would return the end of file.

Returns `#t` or `#f`.

```scheme
(port-eof? (open-input-string ""))   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`eof-object?`](#eof-object-1).

## The standard ports

### `current-input-port`

```scheme
(current-input-port)
(current-input-port port)
```

`current-input-port` is a parameter whose value is the default port for reading. In the `!Scheme` IDE nothing is typed to it, so reading from it returns the end of file immediately.

Returns a textual input port.

```scheme
(current-input-port)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`with-input-from-string`](#with-input-from-string), [`console-input-port`](#console-input-port).

### `current-output-port`

```scheme
(current-output-port)
(current-output-port port)
```

`current-output-port` is a parameter whose value is the default port for writing. In the `!Scheme` IDE it sends text to the REPL a line at a time, and in a terminal run it is standard output. The game pane library writes its calls to it.

Returns a textual output port.

```scheme
(parameterize ([current-output-port (open-output-string)]) (display "hidden"))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`current-error-port`](#current-error-port), [`with-output-to-string`](#with-output-to-string).

### `current-error-port`

```scheme
(current-error-port)
(current-error-port port)
```

`current-error-port` is a parameter whose value is the default port for error messages. In the IDE it sends its text to the REPL, and in a terminal run it is standard error.

Returns a textual output port.

```scheme
(display "warning: low disc" (current-error-port))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`current-output-port`](#current-output-port).

### `console-input-port`

```scheme
(console-input-port)
(console-input-port port)
```

`console-input-port` is a parameter whose value is the port that the interactive REPL and the debugger read. It is standard input, to which nothing is typed in the IDE.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(console-input-port)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`current-input-port`](#current-input-port).

### `console-output-port`

```scheme
(console-output-port)
(console-output-port port)
```

`console-output-port` is a parameter whose value is the port the REPL writes to. The `!Scheme` engine sets it to the same port as `current-output-port` while it evaluates.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(console-output-port)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`current-output-port`](#current-output-port).

### `console-error-port`

```scheme
(console-error-port)
(console-error-port port)
```

`console-error-port` is a parameter whose value is the port the REPL writes error messages to. The engine sets it to the same port as `current-error-port` while it evaluates.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(console-error-port)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`current-error-port`](#current-error-port).

### `standard-input-port`

```scheme
(standard-input-port)
(standard-input-port buffer-mode)
(standard-input-port buffer-mode transcoder)
```

`standard-input-port` returns a new port on the process's standard input, file descriptor 0. It is binary unless a transcoder is given.

Returns an input port.

```scheme
(standard-input-port)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`standard-output-port`](#standard-output-port).

### `standard-output-port`

```scheme
(standard-output-port)
(standard-output-port buffer-mode)
(standard-output-port buffer-mode transcoder)
```

`standard-output-port` returns a new port on the process's standard output, file descriptor 1. In the IDE the engine's standard output does not reach the REPL, so use `current-output-port` there.

Returns an output port.

```scheme
(standard-output-port (buffer-mode line) (native-transcoder))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`current-output-port`](#current-output-port).

### `standard-error-port`

```scheme
(standard-error-port)
(standard-error-port buffer-mode)
(standard-error-port buffer-mode transcoder)
```

`standard-error-port` returns a new port on the process's standard error, file descriptor 2.

Returns an output port.

```scheme
(standard-error-port)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`current-error-port`](#current-error-port).

## Opening files

### `open-file-input-port`

```scheme
(open-file-input-port path)
(open-file-input-port path options)
(open-file-input-port path options buffer-mode)
(open-file-input-port path options buffer-mode transcoder)
```

`open-file-input-port` opens the file at `path`, a Linux path, for reading. Without a transcoder the port is binary, and with one it is textual.

Returns an input port.

```scheme
(define in (open-file-input-port "/etc/hostname"))
(get-u8 in)
```

Errors: A missing file raises an `&i/o-file-does-not-exist` condition, with a message such as `failed for "/x": no such file or directory`.

See also: [`open-input-file`](#open-input-file), [`file-options`](#file-options).

### `open-file-output-port`

```scheme
(open-file-output-port path)
(open-file-output-port path options)
(open-file-output-port path options buffer-mode)
(open-file-output-port path options buffer-mode transcoder)
```

`open-file-output-port` opens the file at `path` for writing. By default it is an error for the file to exist already. With `(file-options no-fail)` the file is truncated instead, and with `(file-options no-fail no-truncate)` its contents are kept.

Returns an output port.

```scheme
(define out (open-file-output-port "/tmp/data.bin" (file-options no-fail)))
(put-bytevector out #vu8(1 2 3))
(close-port out)
```

Errors: An existing file without `no-fail` raises an `&i/o-file-already-exists` condition.

See also: [`open-output-file`](#open-output-file), [`file-options`](#file-options).

### `open-file-input/output-port`

```scheme
(open-file-input/output-port path)
(open-file-input/output-port path options)
(open-file-input/output-port path options buffer-mode)
(open-file-input/output-port path options buffer-mode transcoder)
```

`open-file-input/output-port` opens the file at `path` for both reading and writing.

Returns an input/output port.

```scheme
(open-file-input/output-port "/tmp/db.bin" (file-options no-fail no-truncate))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`open-file-output-port`](#open-file-output-port).

### `open-input-file`

```scheme
(open-input-file path)
(open-input-file path options)
```

`open-input-file` opens the file at `path` for reading as text, with the current transcoder. In Chez Scheme `options` may be a symbol or a list of symbols such as `compressed`.

Returns a textual input port.

```scheme
(define in (open-input-file "/tmp/notes.txt"))
(get-line in)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`call-with-input-file`](#call-with-input-file), [`open-file-input-port`](#open-file-input-port).

### `open-output-file`

```scheme
(open-output-file path)
(open-output-file path options)
```

`open-output-file` opens the file at `path` for writing as text. In Chez Scheme `options` may be `replace`, `append`, `truncate` or `error` (the default), or a list of such symbols. Without an option, a file that exists already is an error.

Returns a textual output port.

```scheme
(define out (open-output-file "/tmp/notes.txt" 'replace))
(display "hello" out)
(close-port out)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`call-with-output-file`](#call-with-output-file), [`open-file-output-port`](#open-file-output-port).

### `open-input-output-file`

```scheme
(open-input-output-file path)
(open-input-output-file path options)
```

`open-input-output-file` opens a file for both reading and writing as text.

Returns a textual input/output port.

```scheme
(open-input-output-file "/tmp/scratch.txt")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`open-output-file`](#open-output-file).

### `call-with-input-file`

```scheme
(call-with-input-file path procedure)
(call-with-input-file path procedure options)
```

`call-with-input-file` opens `path` for reading as text, calls `procedure` with the port, closes the port when the procedure returns, and returns its values.

Returns the values of the procedure.

```scheme
(call-with-input-file "/tmp/notes.txt" get-string-all)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`call-with-output-file`](#call-with-output-file), [`with-input-from-file`](#with-input-from-file).

### `call-with-output-file`

```scheme
(call-with-output-file path procedure)
(call-with-output-file path procedure options)
```

`call-with-output-file` opens `path` for writing as text, calls `procedure` with the port, and closes it afterwards. Pass `'replace` as `options` to overwrite an existing file.

Returns the values of the procedure.

```scheme
(call-with-output-file "/tmp/squares.txt"
  (lambda (o) (do ([i 1 (+ i 1)]) ((> i 3)) (fprintf o "~a~%" (* i i))))
  'replace)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`call-with-input-file`](#call-with-input-file), [`open-output-file`](#open-output-file).

### `with-input-from-file`

```scheme
(with-input-from-file path thunk)
(with-input-from-file path thunk options)
```

`with-input-from-file` calls `thunk` with the current input port set to the file at `path`, and closes the file afterwards.

Returns the values of the thunk.

```scheme
(with-input-from-file "/tmp/notes.txt" read)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`with-output-to-file`](#with-output-to-file).

### `with-output-to-file`

```scheme
(with-output-to-file path thunk)
(with-output-to-file path thunk options)
```

`with-output-to-file` calls `thunk` with the current output port set to the file at `path`, and closes the file afterwards.

Returns the values of the thunk.

```scheme
(with-output-to-file "/tmp/out.txt" (lambda () (display "hi")) 'replace)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`with-input-from-file`](#with-input-from-file).

### `file-options`

```scheme
(file-options option ...)
```

`file-options` makes the set of options that the file port procedures accept. R6RS defines `no-create`, `no-fail` and `no-truncate`. Chez Scheme adds `append`, `compressed`, `exclusive` and `replace`, and the permission options for a new file: `perm-set-user-id`, `perm-set-group-id`, `perm-sticky`, `perm-no-user-read`, `perm-no-user-write`, `perm-user-execute`, `perm-no-group-read`, `perm-no-group-write`, `perm-group-execute`, `perm-no-other-read`, `perm-no-other-write` and `perm-other-execute`. With no option, opening an existing file for output is an error.

Returns a file-options set.

```scheme
(open-file-output-port "/tmp/out.bin" (file-options no-fail))
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`open-file-output-port`](#open-file-output-port).

### `buffer-mode`

```scheme
(buffer-mode name)
```

`buffer-mode` checks at expansion time that `name` is `none`, `line` or `block`, and returns the symbol. It is used as the buffer-mode argument of the file and fd port procedures. `none` writes each character immediately, `line` writes at each newline, and `block` writes when the buffer is full.

Returns a symbol.

```scheme
(open-file-output-port "/tmp/log" (file-options no-fail) (buffer-mode line) (native-transcoder))
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`buffer-mode?`](#buffer-mode-1), [`output-port-buffer-mode`](#output-port-buffer-mode).

### `buffer-mode?`

```scheme
(buffer-mode? obj)
```

`buffer-mode?` returns `#t` when `obj` is one of the symbols `none`, `line` and `block`.

Returns `#t` or `#f`.

```scheme
(buffer-mode? 'line)                 ; => #t
```

See also: [`buffer-mode`](#buffer-mode).

## File descriptors

### `open-fd-input-port`

```scheme
(open-fd-input-port fd)
(open-fd-input-port fd buffer-mode)
(open-fd-input-port fd buffer-mode transcoder)
```

`open-fd-input-port` makes an input port that reads from the Linux file descriptor `fd`, which is already open.

Returns an input port.

```scheme
(open-fd-input-port 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`open-fd-output-port`](#open-fd-output-port), [`port-file-descriptor`](#port-file-descriptor).

### `open-fd-output-port`

```scheme
(open-fd-output-port fd)
(open-fd-output-port fd buffer-mode)
(open-fd-output-port fd buffer-mode transcoder)
```

`open-fd-output-port` makes an output port that writes to the Linux file descriptor `fd`.

Returns an output port.

```scheme
(define err (open-fd-output-port 2 (buffer-mode line) (native-transcoder)))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`open-fd-input-port`](#open-fd-input-port).

### `open-fd-input/output-port`

```scheme
(open-fd-input/output-port fd)
(open-fd-input/output-port fd buffer-mode)
(open-fd-input/output-port fd buffer-mode transcoder)
```

`open-fd-input/output-port` makes a port that reads and writes the Linux file descriptor `fd`.

Returns an input/output port.

```scheme
(open-fd-input/output-port 3)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`open-fd-input-port`](#open-fd-input-port).

### `port-file-descriptor`

```scheme
(port-file-descriptor port)
```

`port-file-descriptor` returns the Linux file descriptor of a file port.

Returns a non-negative fixnum.

```scheme
(port-file-descriptor (standard-output-port))   ; => 1
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`open-fd-output-port`](#open-fd-output-port).

## String and bytevector ports

### `open-string-input-port`

```scheme
(open-string-input-port string)
```

`open-string-input-port` returns a textual port that reads the characters of `string`.

Returns a textual input port.

```scheme
(read (open-string-input-port "(1 2)"))   ; => (1 2)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`open-input-string`](#open-input-string).

### `open-input-string`

```scheme
(open-input-string string)
```

`open-input-string` is Chez Scheme's name for `open-string-input-port`. The `!Scheme` engine reads each evaluation's source through such a port.

Returns a textual input port.

```scheme
(get-line (open-input-string "line one\nline two"))   ; => "line one"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`open-string-input-port`](#open-string-input-port), [`with-input-from-string`](#with-input-from-string).

### `with-input-from-string`

```scheme
(with-input-from-string string thunk)
```

`with-input-from-string` calls `thunk` with the current input port set to a port that reads `string`.

Returns the values of the thunk.

```scheme
(with-input-from-string "42 43" read)   ; => 42
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`open-input-string`](#open-input-string).

### `open-string-output-port`

```scheme
(open-string-output-port)
```

`open-string-output-port` returns two values: a textual port that collects what is written to it, and a procedure that returns the text collected so far and empties the port.

Returns two values: a port and a procedure.

```scheme
(let-values ([(out get) (open-string-output-port)])
  (write 'hi out)
  (get))                             ; => "hi"
```

See also: [`call-with-string-output-port`](#call-with-string-output-port), [`open-output-string`](#open-output-string).

### `open-output-string`

```scheme
(open-output-string)
```

`open-output-string` returns a textual port that collects what is written to it. `get-output-string` returns the text.

Returns a textual output port.

```scheme
(define o (open-output-string))
(display 42 o)
(get-output-string o)                ; => "42"
```

See also: [`get-output-string`](#get-output-string), [`open-string-output-port`](#open-string-output-port).

### `get-output-string`

```scheme
(get-output-string port)
```

`get-output-string` returns the text written so far to a port made by `open-output-string`, and empties the port.

Returns a string.

```scheme
(let ([o (open-output-string)]) (write "x" o) (get-output-string o))   ; => "\"x\""
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`open-output-string`](#open-output-string).

### `call-with-string-output-port`

```scheme
(call-with-string-output-port procedure)
```

`call-with-string-output-port` calls `procedure` with a new string output port, and returns the text written to it.

Returns a string.

```scheme
(call-with-string-output-port (lambda (p) (display "a" p) (display 1 p)))   ; => "a1"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`with-output-to-string`](#with-output-to-string).

### `with-output-to-string`

```scheme
(with-output-to-string thunk)
```

`with-output-to-string` calls `thunk` with the current output port set to a new string port, and returns the text written.

Returns a string.

```scheme
(with-output-to-string (lambda () (display "captured")))   ; => "captured"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`call-with-string-output-port`](#call-with-string-output-port).

### `open-bytevector-input-port`

```scheme
(open-bytevector-input-port bytevector)
(open-bytevector-input-port bytevector transcoder)
```

`open-bytevector-input-port` returns a port that reads the bytes of a bytevector. With a transcoder it is textual.

Returns an input port.

```scheme
(get-u8 (open-bytevector-input-port #vu8(7 8)))   ; => 7
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`open-bytevector-output-port`](#open-bytevector-output-port).

### `open-bytevector-output-port`

```scheme
(open-bytevector-output-port)
(open-bytevector-output-port transcoder)
```

`open-bytevector-output-port` returns two values: a port that collects what is written to it, and a procedure that returns the bytes collected so far as a bytevector and empties the port.

Returns two values: a port and a procedure.

```scheme
(let-values ([(out get) (open-bytevector-output-port)])
  (put-u8 out 65) (put-u8 out 66)
  (get))                             ; => #vu8(65 66)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`call-with-bytevector-output-port`](#call-with-bytevector-output-port).

### `call-with-bytevector-output-port`

```scheme
(call-with-bytevector-output-port procedure)
(call-with-bytevector-output-port procedure transcoder)
```

`call-with-bytevector-output-port` calls `procedure` with a new bytevector output port, and returns the bytes written to it.

Returns a bytevector.

```scheme
(call-with-bytevector-output-port (lambda (p) (put-u8 p 1)))   ; => #vu8(1)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`open-bytevector-output-port`](#open-bytevector-output-port).

## Custom ports

### `make-custom-binary-input-port`

```scheme
(make-custom-binary-input-port id read! get-position set-position! close)
```

`make-custom-binary-input-port` makes a binary input port whose data comes from procedures. `read!` is called with a bytevector, a start and a count. It fills up to that many bytes and returns the number filled, which is 0 at the end of the data. The other three may be `#f`.

| Operand | Meaning |
|---|---|
| `id` | a string naming the port |
| `read!` | `(lambda (bv start n) ...)`, returning the count filled |
| `get-position` | a procedure of no arguments, or `#f` |
| `set-position!` | a procedure of one argument, or `#f` |
| `close` | a procedure of no arguments, or `#f` |

Returns a binary input port.

```scheme
(define (zeros) (make-custom-binary-input-port "zeros"
  (lambda (bv start n) (bytevector-fill! bv 0) n) #f #f #f))
(get-bytevector-n (zeros) 3)         ; => #vu8(0 0 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-custom-textual-input-port`](#make-custom-textual-input-port).

### `make-custom-textual-input-port`

```scheme
(make-custom-textual-input-port id read! get-position set-position! close)
```

`make-custom-textual-input-port` makes a textual input port whose characters come from `read!`, which is called with a string, a start and a count.

Returns a textual input port.

```scheme
(define p (make-custom-textual-input-port "abc"
  (let ([done #f]) (lambda (s start n) (if done 0 (begin (set! done #t) (string-set! s start #\a) 1)))) #f #f #f))
(read-char p)                        ; => #\a
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-custom-binary-input-port`](#make-custom-binary-input-port).

### `make-custom-binary-output-port`

```scheme
(make-custom-binary-output-port id write! get-position set-position! close)
```

`make-custom-binary-output-port` makes a binary output port whose data is passed to `write!`, which is called with a bytevector, a start and a count, and returns the number of bytes it accepted.

Returns a binary output port.

```scheme
(define total 0)
(define p (make-custom-binary-output-port "counter" (lambda (bv s n) (set! total (+ total n)) n) #f #f #f))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-custom-textual-output-port`](#make-custom-textual-output-port).

### `make-custom-textual-output-port`

```scheme
(make-custom-textual-output-port id write! get-position set-position! close)
```

`make-custom-textual-output-port` makes a textual output port whose characters are passed to `write!`, which is called with a string, a start and a count. The `!Scheme` engine makes its REPL output ports this way.

Returns a textual output port.

```scheme
(define p (make-custom-textual-output-port "upper"
  (lambda (s start n) (display (string-upcase (substring s start (+ start n)))) n) #f #f #f))
(display "loud" p) (flush-output-port p)   ; prints LOUD
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-custom-binary-output-port`](#make-custom-binary-output-port).

### `make-custom-binary-input/output-port`

```scheme
(make-custom-binary-input/output-port id read! write! get-position set-position! close)
```

`make-custom-binary-input/output-port` makes a binary port that both reads through `read!` and writes through `write!`.

Returns a binary input/output port.

```scheme
(make-custom-binary-input/output-port "loop" (lambda (bv s n) 0) (lambda (bv s n) n) #f #f #f)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-custom-binary-input-port`](#make-custom-binary-input-port).

### `make-custom-textual-input/output-port`

```scheme
(make-custom-textual-input/output-port id read! write! get-position set-position! close)
```

`make-custom-textual-input/output-port` makes a textual port that both reads through `read!` and writes through `write!`.

Returns a textual input/output port.

```scheme
(make-custom-textual-input/output-port "loop" (lambda (s st n) 0) (lambda (s st n) n) #f #f #f)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-custom-textual-input-port`](#make-custom-textual-input-port).

### `make-input-port`

```scheme
(make-input-port handler buffer)
```

`make-input-port` makes a textual input port of Chez Scheme's older kind, in which every operation is performed by `handler`, a procedure called with a message symbol, the port and the message's arguments. `buffer` is the port's input buffer, a string.

Returns a textual input port.

```scheme
(make-input-port (lambda (msg . args) (case msg [(read-char) (eof-object)] [else #f])) "")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-output-port`](#make-output-port), [`make-custom-textual-input-port`](#make-custom-textual-input-port).

### `make-output-port`

```scheme
(make-output-port handler buffer)
```

`make-output-port` makes a textual output port of the older kind, driven by `handler`. `buffer` is the port's output buffer, a string.

Returns a textual output port.

```scheme
(make-output-port (lambda (msg p . args) (void)) (make-string 0))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-input-port`](#make-input-port).

### `make-input/output-port`

```scheme
(make-input/output-port handler input-buffer output-buffer)
```

`make-input/output-port` makes a textual port of the older kind that both reads and writes, driven by `handler`.

Returns a textual input/output port.

```scheme
(make-input/output-port (lambda (msg p . args) (void)) "" (make-string 0))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-input-port`](#make-input-port).

## Closing

### `close-port`

```scheme
(close-port port)
```

`close-port` closes a port. Pending output is flushed first. Closing a closed port does nothing.

Returns an unspecified value.

```scheme
(close-port (open-input-string "x"))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`call-with-port`](#call-with-port), [`close-input-port`](#close-input-port).

### `close-input-port`

```scheme
(close-input-port port)
```

`close-input-port` closes an input port.

Returns an unspecified value.

```scheme
(close-input-port (open-input-string "x"))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`close-port`](#close-port).

### `close-output-port`

```scheme
(close-output-port port)
```

`close-output-port` closes an output port, after flushing it.

Returns an unspecified value.

```scheme
(close-output-port (open-output-string))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`close-port`](#close-port).

### `call-with-port`

```scheme
(call-with-port port procedure)
```

`call-with-port` calls `procedure` with `port`, closes the port when the procedure returns, and returns its values.

Returns the values of the procedure.

```scheme
(call-with-port (open-input-string "a b") read)   ; => a
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`call-with-input-file`](#call-with-input-file).

### `mark-port-closed!`

```scheme
(mark-port-closed! port)
```

`mark-port-closed!` marks a port as closed without calling its handler. A custom port handler uses it when the other end has gone.

Returns an unspecified value.

```scheme
(mark-port-closed! p)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`close-port`](#close-port).

## Positions and lengths

### `port-has-port-position?`

```scheme
(port-has-port-position? port)
```

`port-has-port-position?` returns `#t` when `port-position` works on the port.

Returns `#t` or `#f`.

```scheme
(port-has-port-position? (open-input-string "abc"))   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`port-position`](#port-position).

### `port-position`

```scheme
(port-position port)
```

`port-position` returns the current position of a port, which is a byte offset for a binary port or a position for a textual one.

Returns an object.

```scheme
(define p (open-input-string "abc"))
(read-char p)
(port-position p)                    ; => 1
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`set-port-position!`](#set-port-position), [`file-position`](#file-position).

### `port-has-set-port-position!?`

```scheme
(port-has-set-port-position!? port)
```

`port-has-set-port-position!?` returns `#t` when `set-port-position!` works on the port.

Returns `#t` or `#f`.

```scheme
(port-has-set-port-position!? (open-input-string "abc"))   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`set-port-position!`](#set-port-position).

### `set-port-position!`

```scheme
(set-port-position! port position)
```

`set-port-position!` moves a port to `position`, a value returned by `port-position` or a byte offset.

Returns an unspecified value.

```scheme
(set-port-position! p 0)
```

Errors: A position the port cannot reach raises an `&i/o-invalid-position` condition.

See also: [`port-position`](#port-position).

### `file-position`

```scheme
(file-position port)
(file-position port position)
```

`file-position` is Chez Scheme's older name. With one argument it returns the position, as `port-position` does, and with two it sets the position.

Returns the position, or an unspecified value.

```scheme
(file-position p)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`port-position`](#port-position).

### `port-has-port-length?`

```scheme
(port-has-port-length? port)
```

`port-has-port-length?` returns `#t` when `port-length` works on the port.

Returns `#t` or `#f`.

```scheme
(port-has-port-length? (open-input-string "abc"))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`port-length`](#port-length).

### `port-length`

```scheme
(port-length port)
```

`port-length` returns the length of the data behind a port, such as a file's size in bytes.

Returns a non-negative exact integer.

```scheme
(call-with-port (open-file-input-port "/etc/hostname") port-length)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`file-length`](#file-length), [`set-port-length!`](#set-port-length).

### `file-length`

```scheme
(file-length port)
```

`file-length` returns the length, in bytes, of the file behind a file port.

Returns a non-negative exact integer.

```scheme
(call-with-input-file "/etc/hostname" file-length)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`port-length`](#port-length).

### `port-has-set-port-length!?`

```scheme
(port-has-set-port-length!? port)
```

`port-has-set-port-length!?` returns `#t` when `set-port-length!` works on the port.

Returns `#t` or `#f`.

```scheme
(port-has-set-port-length!? (current-output-port))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`set-port-length!`](#set-port-length).

### `set-port-length!`

```scheme
(set-port-length! port n)
```

`set-port-length!` truncates or extends the file behind a port to `n` bytes.

Returns an unspecified value.

```scheme
(set-port-length! out 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`truncate-port`](#truncate-port).

### `truncate-port`

```scheme
(truncate-port port)
(truncate-port port position)
```

`truncate-port` truncates the file behind an output port to `position`, 0 by default, and moves the port there.

Returns an unspecified value.

```scheme
(truncate-port out)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`truncate-file`](#truncate-file), [`set-port-length!`](#set-port-length).

### `truncate-file`

```scheme
(truncate-file port)
(truncate-file port position)
```

`truncate-file` is another name for `truncate-port`.

Returns an unspecified value.

```scheme
(truncate-file out 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`truncate-port`](#truncate-port).

## Buffers and blocking

### `flush-output-port`

```scheme
(flush-output-port)
(flush-output-port port)
```

`flush-output-port` sends any buffered output of the port, the current output port by default, to its destination. The game pane library calls it after each frame.

Returns an unspecified value.

```scheme
(display "progress...") (flush-output-port)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`output-port-buffer-mode`](#output-port-buffer-mode).

### `output-port-buffer-mode`

```scheme
(output-port-buffer-mode port)
```

`output-port-buffer-mode` returns the buffer mode of an output port, which is `none`, `line` or `block`.

Returns a symbol.

```scheme
(output-port-buffer-mode (open-output-string))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`buffer-mode`](#buffer-mode).

### `clear-input-port`

```scheme
(clear-input-port)
(clear-input-port port)
```

`clear-input-port` discards any input buffered in the port.

Returns an unspecified value.

```scheme
(clear-input-port (console-input-port))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`clear-output-port`](#clear-output-port).

### `clear-output-port`

```scheme
(clear-output-port)
(clear-output-port port)
```

`clear-output-port` discards any output buffered in the port, without sending it.

Returns an unspecified value.

```scheme
(clear-output-port)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`flush-output-port`](#flush-output-port).

### `input-port-ready?`

```scheme
(input-port-ready? port)
```

`input-port-ready?` returns `#t` when a character or byte can be read from the port without waiting.

Returns `#t` or `#f`.

```scheme
(input-port-ready? (open-input-string "a"))   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`char-ready?`](#char-ready).

### `char-ready?`

```scheme
(char-ready?)
(char-ready? port)
```

`char-ready?` returns `#t` when a character can be read from the textual port, the current input port by default, without waiting.

Returns `#t` or `#f`.

```scheme
(char-ready? (open-input-string "a"))   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`input-port-ready?`](#input-port-ready).

### `port-input-empty?`

```scheme
(port-input-empty? port)
```

`port-input-empty?` returns `#t` when the input port's buffer is empty.

Returns `#t` or `#f`.

```scheme
(port-input-empty? (open-input-string ""))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`port-input-count`](#port-input-count).

### `port-output-full?`

```scheme
(port-output-full? port)
```

`port-output-full?` returns `#t` when the output port's buffer is full.

Returns `#t` or `#f`.

```scheme
(port-output-full? (current-output-port))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`port-output-count`](#port-output-count).

### `port-bol?`

```scheme
(port-bol? port)
```

`port-bol?` returns `#t` when the textual output port is at the beginning of a line, that is, when nothing has been written since the last newline.

Returns `#t` or `#f`.

```scheme
(port-bol? (open-output-string))     ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fresh-line`](10-reading-and-writing.md#fresh-line), [`set-port-bol!`](#set-port-bol).

### `set-port-bol!`

```scheme
(set-port-bol! port bool)
```

`set-port-bol!` sets whether a textual output port counts as being at the beginning of a line.

Returns an unspecified value.

```scheme
(set-port-bol! (current-output-port) #t)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`port-bol?`](#port-bol).

### `set-port-eof!`

```scheme
(set-port-eof! port bool)
```

`set-port-eof!` makes the next read from an input port return the end of file when `bool` is true. A custom port handler uses it.

Returns an unspecified value.

```scheme
(set-port-eof! p #t)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`port-eof?`](#port-eof).

### `port-has-port-nonblocking??`

```scheme
(port-has-port-nonblocking?? port)
```

`port-has-port-nonblocking??` returns `#t` when `port-nonblocking?` works on the port. (The name ends in two question marks.)

Returns `#t` or `#f`.

```scheme
(port-has-port-nonblocking?? (current-output-port))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`port-nonblocking?`](#port-nonblocking).

### `port-nonblocking?`

```scheme
(port-nonblocking? port)
```

`port-nonblocking?` returns `#t` when a file port is in non-blocking mode, in which a read or write that cannot proceed returns immediately.

Returns `#t` or `#f`.

```scheme
(port-nonblocking? (standard-input-port))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`set-port-nonblocking!`](#set-port-nonblocking).

### `port-has-set-port-nonblocking!?`

```scheme
(port-has-set-port-nonblocking!? port)
```

`port-has-set-port-nonblocking!?` returns `#t` when `set-port-nonblocking!` works on the port.

Returns `#t` or `#f`.

```scheme
(port-has-set-port-nonblocking!? (standard-input-port))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`set-port-nonblocking!`](#set-port-nonblocking).

### `set-port-nonblocking!`

```scheme
(set-port-nonblocking! port bool)
```

`set-port-nonblocking!` turns non-blocking mode on or off for a file port.

Returns an unspecified value.

```scheme
(set-port-nonblocking! (standard-input-port) #t)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`port-nonblocking?`](#port-nonblocking).

### `file-buffer-size`

```scheme
(file-buffer-size)
(file-buffer-size fx)
```

`file-buffer-size` is a parameter whose value is the size, in bytes, of the buffer of a new file port.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(file-buffer-size)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`custom-port-buffer-size`](#custom-port-buffer-size).

### `custom-port-buffer-size`

```scheme
(custom-port-buffer-size)
(custom-port-buffer-size fx)
```

`custom-port-buffer-size` is a parameter whose value is the size of the buffer of a new custom port.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(custom-port-buffer-size)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`file-buffer-size`](#file-buffer-size).

### `transcoded-port-buffer-size`

```scheme
(transcoded-port-buffer-size)
(transcoded-port-buffer-size fx)
```

`transcoded-port-buffer-size` is a parameter whose value is the size, in characters, of the buffer of a port made by `transcoded-port`.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(transcoded-port-buffer-size)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`file-buffer-size`](#file-buffer-size).

### `port-file-compressed!`

```scheme
(port-file-compressed! port)
```

`port-file-compressed!` makes a file port compress what it writes, or decompress what it reads, in the format of `compress-format`.

Returns an unspecified value.

```scheme
(port-file-compressed! out)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`compress-format`](07-bytevectors.md#compress-format).

## Buffer access for port handlers

These procedures read and set a port's buffers directly. They are meant for the handlers of custom ports.

#### `port-input-buffer`

```scheme
(port-input-buffer port)
```

`port-input-buffer` returns the input buffer of an input port. It is a bytevector for a binary port and a string for a textual one.

Returns the buffer.

```scheme
(port-input-buffer (open-input-string "abc"))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`set-port-input-buffer!`](#set-port-input-buffer).

#### `port-input-count`

```scheme
(port-input-count port)
```

`port-input-count` returns the number of elements left to read in the input buffer of an input port, which is the buffer's size less its index.

Returns a non-negative fixnum.

```scheme
(port-input-count (open-input-string "abc"))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`port-input-index`](#port-input-index), [`port-input-size`](#port-input-size).

#### `port-input-index`

```scheme
(port-input-index port)
```

`port-input-index` returns the index within the input buffer of the next element to read. The port must be an input port.

Returns a non-negative fixnum.

```scheme
(port-input-index (open-input-string "abc"))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`set-port-input-index!`](#set-port-input-index).

#### `port-input-size`

```scheme
(port-input-size port)
```

`port-input-size` returns the number of elements of the input buffer that are in use. The port must be an input port.

Returns a non-negative fixnum.

```scheme
(port-input-size (open-input-string "abc"))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`set-port-input-size!`](#set-port-input-size).

#### `port-output-buffer`

```scheme
(port-output-buffer port)
```

`port-output-buffer` returns the output buffer of an output port. It is a bytevector for a binary port and a string for a textual one.

Returns the buffer.

```scheme
(port-output-buffer (current-output-port))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`set-port-output-buffer!`](#set-port-output-buffer).

#### `port-output-count`

```scheme
(port-output-count port)
```

`port-output-count` returns the number of elements that can still be written to the output buffer of an output port, which is the buffer's size less its index.

Returns a non-negative fixnum.

```scheme
(port-output-count (current-output-port))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`port-output-index`](#port-output-index), [`port-output-size`](#port-output-size).

#### `port-output-index`

```scheme
(port-output-index port)
```

`port-output-index` returns the index within the output buffer of the next element to write. The port must be an output port.

Returns a non-negative fixnum.

```scheme
(port-output-index (current-output-port))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`set-port-output-index!`](#set-port-output-index).

#### `port-output-size`

```scheme
(port-output-size port)
```

`port-output-size` returns the number of elements of the output buffer that are in use. The port must be an output port.

Returns a non-negative fixnum.

```scheme
(port-output-size (current-output-port))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`set-port-output-size!`](#set-port-output-size).

#### `set-port-input-buffer!`

```scheme
(set-port-input-buffer! port obj)
```

`set-port-input-buffer!` sets the input buffer of the port to a bytevector for a binary port and a string for a textual one. It is meant for custom port handlers that manage their own buffers.

Setting the buffer also sets the size to the buffer's length and the index to 0.

Returns an unspecified value.

```scheme
; inside a custom port handler
(set-port-input-buffer! p (make-string 64))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`port-input-buffer`](#port-input-buffer).

#### `set-port-input-index!`

```scheme
(set-port-input-index! port n)
```

`set-port-input-index!` sets the index within the input buffer of the next element to read. It is meant for custom port handlers that manage their own buffers.

Returns an unspecified value.

```scheme
; inside a custom port handler
(set-port-input-index! p 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`port-input-index`](#port-input-index).

#### `set-port-input-size!`

```scheme
(set-port-input-size! port n)
```

`set-port-input-size!` sets the number of elements of the input buffer that are in use. It is meant for custom port handlers that manage their own buffers.

Returns an unspecified value.

```scheme
; inside a custom port handler
(set-port-input-size! p 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`port-input-size`](#port-input-size).

#### `set-port-output-buffer!`

```scheme
(set-port-output-buffer! port obj)
```

`set-port-output-buffer!` sets the output buffer of the port to a bytevector for a binary port and a string for a textual one. It is meant for custom port handlers that manage their own buffers.

Setting the buffer also sets the size to the buffer's length and the index to 0.

Returns an unspecified value.

```scheme
; inside a custom port handler
(set-port-output-buffer! p (make-string 64))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`port-output-buffer`](#port-output-buffer).

#### `set-port-output-index!`

```scheme
(set-port-output-index! port n)
```

`set-port-output-index!` sets the index within the output buffer of the next element to write. It is meant for custom port handlers that manage their own buffers.

Returns an unspecified value.

```scheme
; inside a custom port handler
(set-port-output-index! p 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`port-output-index`](#port-output-index).

#### `set-port-output-size!`

```scheme
(set-port-output-size! port n)
```

`set-port-output-size!` sets the number of elements of the output buffer that are in use. It is meant for custom port handlers that manage their own buffers.

Returns an unspecified value.

```scheme
; inside a custom port handler
(set-port-output-size! p 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`port-output-size`](#port-output-size).

#### `binary-port-input-buffer`

```scheme
(binary-port-input-buffer port)
```

`binary-port-input-buffer` returns the input buffer of a binary input port. It is a bytevector.

Returns the buffer.

```scheme
(binary-port-input-buffer (open-bytevector-input-port #vu8(1 2 3)))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`set-binary-port-input-buffer!`](#set-binary-port-input-buffer).

#### `binary-port-input-count`

```scheme
(binary-port-input-count port)
```

`binary-port-input-count` returns the number of elements left to read in the input buffer of a binary input port, which is the buffer's size less its index.

Returns a non-negative fixnum.

```scheme
(binary-port-input-count (open-bytevector-input-port #vu8(1 2 3)))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`binary-port-input-index`](#binary-port-input-index), [`binary-port-input-size`](#binary-port-input-size).

#### `binary-port-input-index`

```scheme
(binary-port-input-index port)
```

`binary-port-input-index` returns the index within the input buffer of the next element to read. The port must be a binary input port.

Returns a non-negative fixnum.

```scheme
(binary-port-input-index (open-bytevector-input-port #vu8(1 2 3)))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`set-binary-port-input-index!`](#set-binary-port-input-index).

#### `binary-port-input-size`

```scheme
(binary-port-input-size port)
```

`binary-port-input-size` returns the number of elements of the input buffer that are in use. The port must be a binary input port.

Returns a non-negative fixnum.

```scheme
(binary-port-input-size (open-bytevector-input-port #vu8(1 2 3)))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`set-binary-port-input-size!`](#set-binary-port-input-size).

#### `binary-port-output-buffer`

```scheme
(binary-port-output-buffer port)
```

`binary-port-output-buffer` returns the output buffer of a binary output port. It is a bytevector.

Returns the buffer.

```scheme
(binary-port-output-buffer (standard-output-port))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`set-binary-port-output-buffer!`](#set-binary-port-output-buffer).

#### `binary-port-output-count`

```scheme
(binary-port-output-count port)
```

`binary-port-output-count` returns the number of elements that can still be written to the output buffer of a binary output port, which is the buffer's size less its index.

Returns a non-negative fixnum.

```scheme
(binary-port-output-count (standard-output-port))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`binary-port-output-index`](#binary-port-output-index), [`binary-port-output-size`](#binary-port-output-size).

#### `binary-port-output-index`

```scheme
(binary-port-output-index port)
```

`binary-port-output-index` returns the index within the output buffer of the next element to write. The port must be a binary output port.

Returns a non-negative fixnum.

```scheme
(binary-port-output-index (standard-output-port))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`set-binary-port-output-index!`](#set-binary-port-output-index).

#### `binary-port-output-size`

```scheme
(binary-port-output-size port)
```

`binary-port-output-size` returns the number of elements of the output buffer that are in use. The port must be a binary output port.

Returns a non-negative fixnum.

```scheme
(binary-port-output-size (standard-output-port))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`set-binary-port-output-size!`](#set-binary-port-output-size).

#### `set-binary-port-input-buffer!`

```scheme
(set-binary-port-input-buffer! port obj)
```

`set-binary-port-input-buffer!` sets the input buffer of the port to a bytevector. It is meant for custom port handlers that manage their own buffers.

Setting the buffer also sets the size to the buffer's length and the index to 0.

Returns an unspecified value.

```scheme
; inside a custom binary port handler
(set-binary-port-input-buffer! p (make-bytevector 64))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`binary-port-input-buffer`](#binary-port-input-buffer).

#### `set-binary-port-input-index!`

```scheme
(set-binary-port-input-index! port n)
```

`set-binary-port-input-index!` sets the index within the input buffer of the next element to read. It is meant for custom port handlers that manage their own buffers.

Returns an unspecified value.

```scheme
; inside a custom binary port handler
(set-binary-port-input-index! p 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`binary-port-input-index`](#binary-port-input-index).

#### `set-binary-port-input-size!`

```scheme
(set-binary-port-input-size! port n)
```

`set-binary-port-input-size!` sets the number of elements of the input buffer that are in use. It is meant for custom port handlers that manage their own buffers.

Returns an unspecified value.

```scheme
; inside a custom binary port handler
(set-binary-port-input-size! p 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`binary-port-input-size`](#binary-port-input-size).

#### `set-binary-port-output-buffer!`

```scheme
(set-binary-port-output-buffer! port obj)
```

`set-binary-port-output-buffer!` sets the output buffer of the port to a bytevector. It is meant for custom port handlers that manage their own buffers.

Setting the buffer also sets the size to the buffer's length and the index to 0.

Returns an unspecified value.

```scheme
; inside a custom binary port handler
(set-binary-port-output-buffer! p (make-bytevector 64))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`binary-port-output-buffer`](#binary-port-output-buffer).

#### `set-binary-port-output-index!`

```scheme
(set-binary-port-output-index! port n)
```

`set-binary-port-output-index!` sets the index within the output buffer of the next element to write. It is meant for custom port handlers that manage their own buffers.

Returns an unspecified value.

```scheme
; inside a custom binary port handler
(set-binary-port-output-index! p 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`binary-port-output-index`](#binary-port-output-index).

#### `set-binary-port-output-size!`

```scheme
(set-binary-port-output-size! port n)
```

`set-binary-port-output-size!` sets the number of elements of the output buffer that are in use. It is meant for custom port handlers that manage their own buffers.

Returns an unspecified value.

```scheme
; inside a custom binary port handler
(set-binary-port-output-size! p 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`binary-port-output-size`](#binary-port-output-size).

#### `textual-port-input-buffer`

```scheme
(textual-port-input-buffer port)
```

`textual-port-input-buffer` returns the input buffer of a textual input port. It is a string.

Returns the buffer.

```scheme
(textual-port-input-buffer (open-input-string "abc"))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`set-textual-port-input-buffer!`](#set-textual-port-input-buffer).

#### `textual-port-input-count`

```scheme
(textual-port-input-count port)
```

`textual-port-input-count` returns the number of elements left to read in the input buffer of a textual input port, which is the buffer's size less its index.

Returns a non-negative fixnum.

```scheme
(textual-port-input-count (open-input-string "abc"))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`textual-port-input-index`](#textual-port-input-index), [`textual-port-input-size`](#textual-port-input-size).

#### `textual-port-input-index`

```scheme
(textual-port-input-index port)
```

`textual-port-input-index` returns the index within the input buffer of the next element to read. The port must be a textual input port.

Returns a non-negative fixnum.

```scheme
(textual-port-input-index (open-input-string "abc"))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`set-textual-port-input-index!`](#set-textual-port-input-index).

#### `textual-port-input-size`

```scheme
(textual-port-input-size port)
```

`textual-port-input-size` returns the number of elements of the input buffer that are in use. The port must be a textual input port.

Returns a non-negative fixnum.

```scheme
(textual-port-input-size (open-input-string "abc"))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`set-textual-port-input-size!`](#set-textual-port-input-size).

#### `textual-port-output-buffer`

```scheme
(textual-port-output-buffer port)
```

`textual-port-output-buffer` returns the output buffer of a textual output port. It is a string.

Returns the buffer.

```scheme
(textual-port-output-buffer (current-output-port))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`set-textual-port-output-buffer!`](#set-textual-port-output-buffer).

#### `textual-port-output-count`

```scheme
(textual-port-output-count port)
```

`textual-port-output-count` returns the number of elements that can still be written to the output buffer of a textual output port, which is the buffer's size less its index.

Returns a non-negative fixnum.

```scheme
(textual-port-output-count (current-output-port))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`textual-port-output-index`](#textual-port-output-index), [`textual-port-output-size`](#textual-port-output-size).

#### `textual-port-output-index`

```scheme
(textual-port-output-index port)
```

`textual-port-output-index` returns the index within the output buffer of the next element to write. The port must be a textual output port.

Returns a non-negative fixnum.

```scheme
(textual-port-output-index (current-output-port))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`set-textual-port-output-index!`](#set-textual-port-output-index).

#### `textual-port-output-size`

```scheme
(textual-port-output-size port)
```

`textual-port-output-size` returns the number of elements of the output buffer that are in use. The port must be a textual output port.

Returns a non-negative fixnum.

```scheme
(textual-port-output-size (current-output-port))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`set-textual-port-output-size!`](#set-textual-port-output-size).

#### `set-textual-port-input-buffer!`

```scheme
(set-textual-port-input-buffer! port obj)
```

`set-textual-port-input-buffer!` sets the input buffer of the port to a string. It is meant for custom port handlers that manage their own buffers.

Setting the buffer also sets the size to the buffer's length and the index to 0.

Returns an unspecified value.

```scheme
; inside a custom textual port handler
(set-textual-port-input-buffer! p (make-string 64))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`textual-port-input-buffer`](#textual-port-input-buffer).

#### `set-textual-port-input-index!`

```scheme
(set-textual-port-input-index! port n)
```

`set-textual-port-input-index!` sets the index within the input buffer of the next element to read. It is meant for custom port handlers that manage their own buffers.

Returns an unspecified value.

```scheme
; inside a custom textual port handler
(set-textual-port-input-index! p 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`textual-port-input-index`](#textual-port-input-index).

#### `set-textual-port-input-size!`

```scheme
(set-textual-port-input-size! port n)
```

`set-textual-port-input-size!` sets the number of elements of the input buffer that are in use. It is meant for custom port handlers that manage their own buffers.

Returns an unspecified value.

```scheme
; inside a custom textual port handler
(set-textual-port-input-size! p 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`textual-port-input-size`](#textual-port-input-size).

#### `set-textual-port-output-buffer!`

```scheme
(set-textual-port-output-buffer! port obj)
```

`set-textual-port-output-buffer!` sets the output buffer of the port to a string. It is meant for custom port handlers that manage their own buffers.

Setting the buffer also sets the size to the buffer's length and the index to 0.

Returns an unspecified value.

```scheme
; inside a custom textual port handler
(set-textual-port-output-buffer! p (make-string 64))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`textual-port-output-buffer`](#textual-port-output-buffer).

#### `set-textual-port-output-index!`

```scheme
(set-textual-port-output-index! port n)
```

`set-textual-port-output-index!` sets the index within the output buffer of the next element to write. It is meant for custom port handlers that manage their own buffers.

Returns an unspecified value.

```scheme
; inside a custom textual port handler
(set-textual-port-output-index! p 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`textual-port-output-index`](#textual-port-output-index).

#### `set-textual-port-output-size!`

```scheme
(set-textual-port-output-size! port n)
```

`set-textual-port-output-size!` sets the number of elements of the output buffer that are in use. It is meant for custom port handlers that manage their own buffers.

Returns an unspecified value.

```scheme
; inside a custom textual port handler
(set-textual-port-output-size! p 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`textual-port-output-size`](#textual-port-output-size).

## Codecs and transcoders

### `latin-1-codec`

```scheme
(latin-1-codec)
```

`latin-1-codec` returns the codec for ISO 8859-1, in which each byte is one character from 0 to 255. It is the character set of RISC OS text.

Returns a codec.

```scheme
(bytevector->string #vu8(163 49) (make-transcoder (latin-1-codec)))   ; => "£1"
```

See also: [`utf-8-codec`](#utf-8-codec), [`make-transcoder`](#make-transcoder).

### `utf-8-codec`

```scheme
(utf-8-codec)
```

`utf-8-codec` returns the codec for UTF-8.

Returns a codec.

```scheme
(make-transcoder (utf-8-codec))
```

See also: [`latin-1-codec`](#latin-1-codec).

### `utf-16-codec`

```scheme
(utf-16-codec)
(utf-16-codec endianness)
```

`utf-16-codec` returns the codec for UTF-16. Without an argument it reads a byte-order mark to decide the order, and writes big-endian. Chez Scheme accepts `big` or `little` to fix the order.

Returns a codec.

```scheme
(utf-16-codec 'little)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`utf-16le-codec`](#utf-16le-codec), [`utf-16be-codec`](#utf-16be-codec).

### `utf-16le-codec`

```scheme
(utf-16le-codec)
```

`utf-16le-codec` returns the codec for little-endian UTF-16, with no byte-order mark.

Returns a codec.

```scheme
(utf-16le-codec)
```

See also: [`utf-16-codec`](#utf-16-codec).

### `utf-16be-codec`

```scheme
(utf-16be-codec)
```

`utf-16be-codec` returns the codec for big-endian UTF-16, with no byte-order mark.

Returns a codec.

```scheme
(utf-16be-codec)
```

See also: [`utf-16-codec`](#utf-16-codec).

### `iconv-codec`

```scheme
(iconv-codec name)
```

`iconv-codec` returns a codec for the encoding `name`, a string such as `"ISO-8859-15"`, carried out by the C library's `iconv` functions. The engine is linked statically with musl, whose `iconv` supports a limited set of encodings, so a name may be refused when the codec is first used.

Returns a codec.

```scheme
(make-transcoder (iconv-codec "UTF-8"))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-transcoder`](#make-transcoder), [`latin-1-codec`](#latin-1-codec).

### `make-transcoder`

```scheme
(make-transcoder codec)
(make-transcoder codec eol-style)
(make-transcoder codec eol-style error-handling-mode)
```

`make-transcoder` makes a transcoder, which is a codec together with an end-of-line style and an error-handling mode. A transcoder turns a binary port into a textual one. The defaults are the native end-of-line style and `replace`.

Returns a transcoder.

```scheme
(define latin1 (make-transcoder (latin-1-codec)))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`native-transcoder`](#native-transcoder), [`transcoded-port`](#transcoded-port).

### `native-transcoder`

```scheme
(native-transcoder)
```

`native-transcoder` returns the system's default transcoder: UTF-8, end-of-line style `none`, and `replace` for errors.

Returns a transcoder.

```scheme
(transcoder-codec (native-transcoder))
```

See also: [`make-transcoder`](#make-transcoder), [`current-transcoder`](#current-transcoder).

### `current-transcoder`

```scheme
(current-transcoder)
(current-transcoder transcoder)
```

`current-transcoder` is a parameter whose value is the transcoder used by the procedures that open textual file ports without one, such as `open-input-file`. The default is the native transcoder.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(parameterize ([current-transcoder (make-transcoder (latin-1-codec))])
  (call-with-input-file "/tmp/riscos-text" get-string-all))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`native-transcoder`](#native-transcoder).

### `transcoder?`

```scheme
(transcoder? obj)
```

`transcoder?` returns `#t` when `obj` is a transcoder.

Returns `#t` or `#f`.

```scheme
(transcoder? (native-transcoder))    ; => #t
```

See also: [`make-transcoder`](#make-transcoder).

### `transcoder-codec`

```scheme
(transcoder-codec transcoder)
```

`transcoder-codec` returns the codec of a transcoder.

Returns a codec.

```scheme
(transcoder-codec (make-transcoder (latin-1-codec)))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-transcoder`](#make-transcoder).

### `transcoder-eol-style`

```scheme
(transcoder-eol-style transcoder)
```

`transcoder-eol-style` returns the end-of-line style of a transcoder.

Returns a symbol.

```scheme
(transcoder-eol-style (native-transcoder))   ; => none
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`eol-style`](#eol-style).

### `transcoder-error-handling-mode`

```scheme
(transcoder-error-handling-mode transcoder)
```

`transcoder-error-handling-mode` returns the error-handling mode of a transcoder.

Returns a symbol.

```scheme
(transcoder-error-handling-mode (native-transcoder))   ; => replace
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`error-handling-mode`](#error-handling-mode).

### `port-transcoder`

```scheme
(port-transcoder port)
```

`port-transcoder` returns the transcoder of a textual port, or `#f` for a binary port or a textual port without one.

Returns an object.

```scheme
(port-transcoder (open-bytevector-input-port #vu8()))   ; => #f
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`transcoded-port`](#transcoded-port).

### `transcoded-port`

```scheme
(transcoded-port port transcoder)
```

`transcoded-port` returns a new textual port that reads or writes the binary `port` through `transcoder`. The binary port is then closed in a special way, so that it cannot be used directly.

Returns a textual port.

```scheme
(define in (transcoded-port (open-bytevector-input-port #vu8(104 105)) (native-transcoder)))
(get-line in)                        ; => "hi"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-transcoder`](#make-transcoder).

### `eol-style`

```scheme
(eol-style name)
```

`eol-style` checks at expansion time that `name` is one of the end-of-line styles `lf`, `cr`, `crlf`, `nel`, `crnel`, `ls` or `none`, and returns the symbol. A transcoder uses it to translate line endings.

Returns a symbol.

```scheme
(make-transcoder (utf-8-codec) (eol-style crlf))
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`native-eol-style`](#native-eol-style), [`make-transcoder`](#make-transcoder).

### `native-eol-style`

```scheme
(native-eol-style)
```

`native-eol-style` returns the end-of-line style of the system, `none`, which leaves line endings unchanged.

Returns a symbol.

```scheme
(native-eol-style)                   ; => none
```

See also: [`eol-style`](#eol-style).

### `error-handling-mode`

```scheme
(error-handling-mode name)
```

`error-handling-mode` checks at expansion time that `name` is `ignore`, `raise` or `replace`, and returns the symbol. It determines what a transcoder does with bytes it cannot decode or characters it cannot encode.

Returns a symbol.

```scheme
(make-transcoder (latin-1-codec) (eol-style none) (error-handling-mode replace))
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`make-transcoder`](#make-transcoder).

### `make-codec-buffer`

```scheme
(make-codec-buffer)
(make-codec-buffer procedure)
```

`make-codec-buffer` is a parameter. Its value is a procedure that makes the byte buffer a transcoded port uses. It is a hook for special needs, and is seldom changed.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(procedure? (make-codec-buffer))     ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`transcoded-port`](#transcoded-port).

### `bytevector->string`

```scheme
(bytevector->string bytevector transcoder)
```

`bytevector->string` decodes a bytevector into a string with a transcoder.

Returns a string.

```scheme
(bytevector->string #vu8(65 66) (native-transcoder))   ; => "AB"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string->bytevector`](#string-bytevector), [`utf8->string`](07-bytevectors.md#utf8-string).

### `string->bytevector`

```scheme
(string->bytevector string transcoder)
```

`string->bytevector` encodes a string into a bytevector with a transcoder.

Returns a bytevector.

```scheme
(string->bytevector "£" (make-transcoder (latin-1-codec)))   ; => #vu8(163)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bytevector->string`](#bytevector-string).
