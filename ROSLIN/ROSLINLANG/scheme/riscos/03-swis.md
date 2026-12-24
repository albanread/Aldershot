# SWIs from Scheme

A SWI (software interrupt) is a RISC OS system call, named by a number such as 6 or by a name such as `OS_Byte`. It takes its arguments in the processor's registers R0 to R9 and returns results in them. The `riscos` module lets Scheme call SWIs. Load it with `(load-module 'riscos)`.

## How a SWI call travels

The engine is a Linux program and cannot call a SWI itself. The `riscos` module therefore sends each call to the front end as a question, `swi` followed by the SWI's name and the registers, and waits for the answer. Strings and bytevectors are sent as hexadecimal bytes, and bytevectors are returned in the same way, so a SWI can fill a buffer.

On ROSLIN, the front end does not carry out SWIs for the engine. It answers every `swi` question with the error `err,0,SWIs from the engine are not on ROSLIN yet`. As a result:

- [`swi`](#swi) raises an `&riscos-error` condition with error number 0 and the message `SWIs from the engine are not on ROSLIN yet`;
- [`swi-x`](#swi-x) returns a `riscos-error` record with that number and message;
- [`riscos-var`](#riscos-var) returns `#f`, and the other convenience procedures raise that error.

In a run without a front end, in a task window or a pane, there is no front end to ask, and both [`swi`](#swi) and [`swi-x`](#swi-x) raise `SWIs are called by the !Scheme window's front end, and there is none`.

A program that must work everywhere should use the Scheme facilities that need no SWI: [`real-time`](../library/13-time-and-dates.md#real-time) or [`current-time`](../library/13-time-and-dates.md#current-time) for the time, [`getenv`](../library/11-files-and-the-system.md#getenv) for the Linux environment, Scheme's ports for files, and the [Declaritive library](04-declaritive-windows.md) for windows.

```scheme
(load-module 'riscos)
(define (uptime-cs)
  (let ([r (swi-x "OS_ReadMonotonicTime")])
    (if (riscos-error? r)
        (quotient (real-time) 10)          ; milliseconds since the engine started, in cs
        (vector-ref r 0))))
```

The module is shared with BOX, where the same calls do work, and the demonstration `demos/swis.ss` shows each of them.

## Calling SWIs

### `swi`

```scheme
(swi swi-name register ...)
```

`swi` calls a RISC OS SWI, a system call, with registers R0 upwards taken from the arguments, and returns the ten registers R0 to R9 after the call as a vector of unsigned numbers. `swi-name` is a name such as `"OS_ReadMonotonicTime"`, a symbol, or a number. The X form, which returns errors instead of raising them in RISC OS, is always the form called, so `"XOS_Byte"` and `"OS_Byte"` are equivalent.

Each register argument is converted as the table shows. A bytevector is copied in, and copied back after the call, so a SWI can fill it as a buffer.

The SWI is carried out by the `!Scheme` window's task, the front end, for the engine. On ROSLIN that front end does not carry out SWIs, and every call returns the RISC OS error number 0 with the text `SWIs from the engine are not on ROSLIN yet`, which `swi` raises. In a terminal run there is no front end, and `swi` raises `SWIs are called by the !Scheme window's front end, and there is none`.

| Operand | Meaning |
|---|---|
| exact integer | that number |
| `string` | its Latin-1 bytes and a terminating zero, copied in; the register holds their address |
| `bytevector` | its bytes, copied in and back out; the register holds their address |
| `#f` or `()` | 0 |
| `#t` | 1 |
| `character` | its code |

Returns a vector of ten exact integers.

```scheme
(load-module 'riscos)
(guard (c [(riscos-error-condition? c) (condition-message c)])
  (swi "OS_ReadMonotonicTime"))      ; on ROSLIN => "SWIs from the engine are not on ROSLIN yet"
```

Errors: More than ten registers raises `Exception in swi: more than ten registers`, with the register list as its irritant. An argument of another type raises `not a register: an integer, string, bytevector, character or boolean`. A RISC OS error is raised as an `&riscos-error` condition. Its `who` is the SWI's name when `swi-name` was a string, and the symbol `swi` otherwise.

See also: [`swi-x`](#swi-x), [`riscos-error?`](#riscos-error-1), [`signed`](#signed), [`riscos-var`](#riscos-var).

### `swi-x`

```scheme
(swi-x swi-name register ...)
```

`swi-x` calls a SWI as `swi` does, but instead of raising a RISC OS error it returns a `riscos-error` record in place of the registers. On ROSLIN, inside the IDE, it returns that record for every call, with number 0 and the message `SWIs from the engine are not on ROSLIN yet`.

Returns a vector of ten exact integers, or a `riscos-error` record.

```scheme
(load-module 'riscos)
(let ([r (swi-x "OS_File" 5 "NoSuchFS::Nothing")])
  (if (riscos-error? r)
      (printf "error &~x: ~a~%" (riscos-error-number r) (riscos-error-message r))
      (vector-ref r 0)))
```

Errors: As for `swi`, except that RISC OS errors are returned. With no front end it raises `SWIs are called by the !Scheme window's front end, and there is none`.

See also: [`swi`](#swi), [`riscos-error?`](#riscos-error-1).

### `swi-carry?`

```scheme
(swi-carry?)
```

`swi-carry?` returns `#t` when the last SWI that succeeded set the processor's C flag, as some SWIs do to return a second result, for example `OS_BGet` at the end of a file.

Returns `#t` or `#f`.

```scheme
(swi-carry?)
```

See also: [`swi`](#swi).

### `swi-last-flags`

```scheme
swi-last-flags
```

`swi-last-flags` is a variable that holds the processor flags after the last SWI that succeeded, as an integer. `swi-carry?` tests its C bit, `#x20000000`.

```scheme
swi-last-flags                       ; => 0 before any successful SWI
```

See also: [`swi-carry?`](#swi-carry).

### `signed`

```scheme
(signed n)
```

`signed` reads a 32-bit register value as a signed number, so values from `#x80000000` upwards become negative.

Returns an exact integer.

```scheme
(signed #xFFFFFFFF)                  ; => -1
```

See also: [`swi`](#swi).

## RISC OS errors

### `riscos-error`

```scheme
riscos-error
```

`riscos-error` is the record type of the errors that `swi-x` returns, defined with `define-record-type` and nongenerative uid `riscos-error-v1`. Its fields are `number` and `message`.

```scheme
(record-type-name (record-type-descriptor riscos-error))   ; => riscos-error
```

See also: [`make-riscos-error`](#make-riscos-error), [`riscos-error?`](#riscos-error-1).

### `riscos-error?`

```scheme
(riscos-error? obj)
```

`riscos-error?` returns `#t` when `obj` is a `riscos-error` record, which `swi-x` returns for a RISC OS error. It is not true of the condition that `swi` raises. Use `riscos-error-condition?` for that.

Returns `#t` or `#f`.

```scheme
(riscos-error? (swi-x "OS_ReadMonotonicTime"))   ; => #t on ROSLIN
```

See also: [`swi-x`](#swi-x), [`riscos-error-condition?`](#riscos-error-condition).

### `make-riscos-error`

```scheme
(make-riscos-error number message)
```

`make-riscos-error` creates a `riscos-error` record, which is a RISC OS error with its number and message. RISC OS errors are 32-bit numbers with a text, as an error block holds them.

Returns a `riscos-error` record.

```scheme
(riscos-error-message (make-riscos-error #x1E6 "Unknown SWI"))   ; => "Unknown SWI"
```

See also: [`riscos-error-number`](#riscos-error-number), [`riscos-error?`](#riscos-error-1).

### `riscos-error-number`

```scheme
(riscos-error-number error)
```

`riscos-error-number` returns the RISC OS error number of a `riscos-error` record or of an `&riscos-error` condition.

Returns an exact integer.

```scheme
(riscos-error-number (make-riscos-error 214 "Not found"))   ; => 214
```

See also: [`riscos-error-message`](#riscos-error-message).

### `riscos-error-message`

```scheme
(riscos-error-message error)
```

`riscos-error-message` returns the text of a `riscos-error` record, or the message of an `&riscos-error` condition.

Returns a string.

```scheme
(riscos-error-message (make-riscos-error 214 "Not found"))   ; => "Not found"
```

See also: [`riscos-error-number`](#riscos-error-number).

### `&riscos-error`

```scheme
&riscos-error
```

`&riscos-error` is the condition type that `swi` raises for a RISC OS error. It is a subtype of `&error` with one field, the error number. The condition also has a `&who` part, the SWI's name when it was given as a string and the symbol `swi` otherwise, and a `&message` part, the error's text.

```scheme
(guard (c [(riscos-error-condition? c) (list (condition-who c) (riscos-error-number c))])
  (swi "OS_Byte" 0))                 ; => ("OS_Byte" 0) on ROSLIN
```

See also: [`riscos-error-condition?`](#riscos-error-condition), [`make-riscos-error-condition`](#make-riscos-error-condition).

### `make-riscos-error-condition`

```scheme
(make-riscos-error-condition number)
```

`make-riscos-error-condition` creates an `&riscos-error` condition with the given error number.

Returns a condition.

```scheme
(raise (condition (make-riscos-error-condition 214) (make-message-condition "Not found")))
```

See also: [`&riscos-error`](#riscos-error-2).

### `riscos-error-condition?`

```scheme
(riscos-error-condition? obj)
```

`riscos-error-condition?` returns `#t` when `obj` is a condition with an `&riscos-error` component.

Returns `#t` or `#f`.

```scheme
(guard (c [(riscos-error-condition? c) 'riscos]) (swi "OS_Byte" 0))   ; => riscos on ROSLIN
```

See also: [`&riscos-error`](#riscos-error-2).

## Convenience procedures

### `riscos-cli`

```scheme
(riscos-cli command)
```

`riscos-cli` runs a RISC OS `*` command with `OS_CLI`. On ROSLIN, as for every SWI from the engine, it raises the error `SWIs from the engine are not on ROSLIN yet`.

Returns an unspecified value.

```scheme
(riscos-cli "Echo hello")
```

See also: [`swi`](#swi), [`riscos-var`](#riscos-var).

### `riscos-var`

```scheme
(riscos-var name)
```

`riscos-var` returns the value of the RISC OS system variable `name`, read with `OS_ReadVarVal` into a buffer of 1024 bytes, or `#f` when the SWI returns an error. With no front end, as in a task window or a pane, it raises `SWIs are called by the !Scheme window's front end, and there is none` instead. A system variable is a named string that RISC OS keeps for all programs, such as `Wimp$State`. On ROSLIN the SWI fails from the engine, so `riscos-var` returns `#f`.

Returns a string, or `#f`.

```scheme
(riscos-var "Wimp$State")            ; => #f on ROSLIN
```

See also: [`riscos-set-var!`](#riscos-set-var), [`getenv`](../library/11-files-and-the-system.md#getenv).

### `riscos-set-var!`

```scheme
(riscos-set-var! name value)
```

`riscos-set-var!` sets the RISC OS system variable `name` to the string `value` with `OS_SetVarVal`. On ROSLIN it raises the engine's SWI error.

Returns an unspecified value.

```scheme
(riscos-set-var! "Scheme$Hello" "set from Scheme")
```

See also: [`riscos-var`](#riscos-var), [`putenv`](../library/11-files-and-the-system.md#putenv).

### `riscos-time`

```scheme
(riscos-time)
```

`riscos-time` returns the time since the machine started, in centiseconds, from `OS_ReadMonotonicTime`. On ROSLIN it raises the engine's SWI error. `real-time` and `current-time` return the time without a SWI.

Returns an exact integer.

```scheme
(guard (c [#t (real-time)]) (riscos-time))
```

See also: [`real-time`](../library/13-time-and-dates.md#real-time), [`current-time`](../library/13-time-and-dates.md#current-time).

### `riscos-swi-number`

```scheme
(riscos-swi-number name)
```

`riscos-swi-number` returns the number of the SWI called `name`, from `OS_SWINumberFromString`. On ROSLIN it raises the engine's SWI error.

Returns an exact integer.

```scheme
(riscos-swi-number "OS_Byte")        ; 6 where SWIs can be called
```

See also: [`riscos-swi-name`](#riscos-swi-name).

### `riscos-swi-name`

```scheme
(riscos-swi-name number)
```

`riscos-swi-name` returns the name of SWI `number`, from `OS_SWINumberToString`. On ROSLIN it raises the engine's SWI error.

Returns a string.

```scheme
(riscos-swi-name 2)                  ; "OS_Write0" where SWIs can be called
```

See also: [`riscos-swi-number`](#riscos-swi-number).

### `riscos-filetype`

```scheme
(riscos-filetype path)
```

`riscos-filetype` returns the RISC OS file type of the object at `path`, a RISC OS file name, from `OS_File` 23, or `#f` when there is no object there. On ROSLIN it raises the engine's SWI error, but the type is also in the `,xxx` suffix of the file's Linux name.

Returns an exact integer, or `#f`.

```scheme
(riscos-filetype "<Scheme$Dir>.!Run")   ; &FEB where SWIs can be called
```

See also: [`path-extension`](../library/11-files-and-the-system.md#path-extension).

## Buffers and strings

### `bytevector->string-z`

```scheme
(bytevector->string-z bytevector)
(bytevector->string-z bytevector start)
```

`bytevector->string-z` returns the string held in a bytevector from `start`, 0 by default, up to the first control character (any byte below 32) or the end. Each byte is one Latin-1 character. It is used to read strings that a SWI has written into a buffer.

Returns a string.

```scheme
(bytevector->string-z (bytevector 104 105 0 120))   ; => "hi"
```

See also: [`string->latin1-z`](#string-latin1-z).

### `string->latin1-z`

```scheme
(string->latin1-z string)
```

`string->latin1-z` returns a new bytevector of the string's characters as Latin-1 bytes, with a zero byte at the end. A character beyond Latin-1 becomes `?`. `swi` passes a string in this form.

Returns a bytevector.

```scheme
(string->latin1-z "£1")              ; => #vu8(163 49 0)
```

See also: [`bytevector->string-z`](#bytevector-string-z).

## Internal procedures

#### `hex-of-bytevector`

```scheme
(hex-of-bytevector bytevector)
```

`hex-of-bytevector` returns the bytes of a bytevector as a string of lower-case hexadecimal digit pairs. The `riscos` library sends buffers to the front end in this form.

Returns a string.

```scheme
(hex-of-bytevector #vu8(1 171))      ; => "01ab"
```

See also: [`hex->bytevector!`](#hex-bytevector).

#### `hex->bytevector!`

```scheme
(hex->bytevector! string bytevector)
```

`hex->bytevector!` stores the bytes written as hexadecimal pairs in `string` into `bytevector`, as many as fit, and returns the bytevector.

Returns the bytevector.

```scheme
(hex->bytevector! "ff00" (make-bytevector 2 9))   ; => #vu8(255 0)
```

See also: [`hex-of-bytevector`](#hex-of-bytevector).

#### `split-commas`

```scheme
(split-commas string limit)
```

`split-commas` splits `string` at its commas into at most `limit` fields. The last field keeps any further commas, so an error's text may contain them. The `riscos` library reads the front end's answers with it.

Returns a list of strings.

```scheme
(split-commas "err,214,Not found, really" 3)   ; => ("err" "214" "Not found, really")
```

See also: [`swi-x`](#swi-x).

#### `swi-register`

```scheme
(swi-register obj)
```

`swi-register` returns the text by which `swi` sends one register argument to the front end: `i` and a number, `s` and hexadecimal bytes for a string, or `b` and hexadecimal bytes for a bytevector.

Returns a string.

```scheme
(swi-register 7)                     ; => "i7"
(swi-register "A")                   ; => "s4100"
```

Errors: An object that cannot be a register raises `Exception in swi: not a register: an integer, string, bytevector, character or boolean`.

See also: [`swi`](#swi).

#### `swi-name`

```scheme
(swi-name swi-name)
```

`swi-name` returns the text by which `swi` names a SWI to the front end. A number loses its X bit, `#x20000`, and a name loses a leading `X` before a capital letter. A symbol is converted to a string first.

Returns a string.

```scheme
(swi-name "XOS_Byte")                ; => "OS_Byte"
(swi-name #x20006)                   ; => "6"
```

Errors: Anything else raises `Exception in swi: not a SWI name or number`.

See also: [`swi`](#swi).

#### `%riscos-condition-number`

```scheme
(%riscos-condition-number condition)
```

`%riscos-condition-number` is the field accessor of the `&riscos-error` condition type. `riscos-error-number` calls it.

Returns an exact integer.

```scheme
(%riscos-condition-number (make-riscos-error-condition 5))   ; => 5
```

See also: [`riscos-error-number`](#riscos-error-number).

#### `%riscos-record-number`

```scheme
(%riscos-record-number error)
```

`%riscos-record-number` is the accessor of a `riscos-error` record's number.

Returns an exact integer.

```scheme
(%riscos-record-number (make-riscos-error 5 "x"))   ; => 5
```

See also: [`riscos-error-number`](#riscos-error-number).

#### `%riscos-record-message`

```scheme
(%riscos-record-message error)
```

`%riscos-record-message` is the accessor of a `riscos-error` record's message.

Returns a string.

```scheme
(%riscos-record-message (make-riscos-error 5 "x"))   ; => "x"
```

See also: [`riscos-error-message`](#riscos-error-message).
