# Errors and exceptions

Forth reports three kinds of problem:

- **Errors of the interpreter**, such as an undefined word or an open control structure, found while a line is read or compiled.
- **Exceptions**, raised by `throw` in a running word, either by the program itself or by a word such as `/` that is given a bad operand.
- **Faults**, when the machine code of a word does something the processor refuses, such as reading an address that is not mapped.

The first two are the same to a program, because the interpreter also reports its errors with `throw` and `catch` therefore catches both. A fault cannot be caught.

## Exceptions

An exception is a non-zero number, its throw code, passed to `throw`. `throw` unwinds the return stack to the most recent `catch`, restores the data stack to the depth it had when `catch` started, and makes `catch` return the code. When no `catch` is active, the exception ends the line or file being run, and Forth prints a message.

```forth
: risky ( n -- n ) dup 0< if -24 throw then 2 * ;
: try ( n -- ) ['] risky catch ?dup if ." failed with " . drop else . then ;
5 try    \ prints 10
-5 try   \ prints failed with -24
```

The codes from -1 to -255 are reserved for the system by the Forth standard. Use positive codes, or codes below -4095, for your own exceptions.

### catch

```forth
catch ( i*x xt -- j*x 0 | i*x n )
```

Runs `xt`. When it finishes normally, `catch` pushes 0 on top of what it left. When it throws `n`, the data stack is restored to the depth it had before `xt` was run, with `xt` removed, and `catch` pushes `n`. The items that `xt` would have taken are still there, but their values may have been changed.

```forth
: safe-divide ( a b -- q | 0 ) ['] / catch if 2drop 0 then ;
10 0 safe-divide .   \ prints 0
```

After a throw `catch` also restores the float stack, the locals of the definition that used it, and `self`.

See also: [`throw`](#throw), [`execute`](../library/10-system-words.md#execute).

### throw

```forth
throw ( k*x n -- k*x | i*x n )
```

When `n` is 0, does nothing but drop it. Otherwise raises the exception `n`, and control passes to the most recent `catch`, which returns `n`.

The result of a word that returns an `ior`, such as `open-file`, can be passed straight to `throw`, so that a failure ends the program with that code.

```forth
: size-of ( c-addr u -- ud ) r/o open-file throw >r r@ file-size throw r> close-file throw ;
s" no-such-file" ' size-of catch . 2drop    \ prints -62
```

See also: [`catch`](#catch), [`abort`](#abort).

### abort

```forth
abort ( i*x -- )
```

Throws -1. When nothing catches it, the run ends with the message `aborted`.

```forth
: guard ( n -- ) 0< if abort then ;
' guard -5 swap catch . drop    \ prints -1
```

See also: [`abort"`](#abort-1), [`throw`](#throw), [`assert`](#assert).

### assert

```forth
assert ( flag c-addr u -- )
```

When `flag` is false, ends the run with the string `c-addr u` as its message, by throwing -2. When `flag` is true, does nothing.

```forth
: checked ( n -- n ) dup 0< 0= s" a negative number" assert ;
-4 checked    \ prints error: a negative number
```

See also: [`abort`](#abort).

### abort"

```forth
abort" text" ( flag -- )
```

When `flag` is true, throws -2, with `text` as the message that is printed when nothing catches it. When `flag` is false, does nothing. It works at the prompt and in a definition.

```forth
: safe/ ( a b -- q ) dup 0= abort" divide by zero, really" / ;
6 0 safe/    \ prints error: divide by zero, really
```

See also: [`abort`](#abort), [`assert`](#assert), [`throw`](#throw).

### ?throw

```forth
?throw ( flag n -- )
```

Throws `n` when `flag` is true.

```forth
: check-positive ( n -- n ) dup 0< -24 ?throw ;
-3 ' check-positive catch .  drop    \ prints -24
```

See also: [`throw`](#throw).

## Throw codes

These are the codes that Forth itself throws, and the message printed for each when it is not caught. [Error messages](../appendix/01-error-messages.md#throw-codes) lists every code that has a text.

| Code | Thrown by | Message |
|---|---|---|
| -1 | `abort` | `aborted` |
| -2 | `abort"` and `assert` | The program's own text |
| -2 | `swi` and `sys`, after printing a SWI's error | `aborted` |
| -4 | The interpreter, after a word that took too many items | `stack underflow` |
| -5 | `>r` at the prompt with 64 cells kept there already | `return stack overflow` |
| -6 | `r>` or `r@` at the prompt with nothing kept | `return stack underflow` |
| -8 | `allot`, `,` and the string words, and the compiler, with no room left | `dictionary overflow` |
| -9 | A word given an index or a name token that is out of range | `invalid memory address` |
| -10 | A division by zero | `division by zero` |
| -11 | A division whose quotient does not fit in a cell | `result out of range` |
| -13 | A word that is not defined | `undefined word: NAME` |
| -14 | A compiling word, or `;`, used outside a definition | `interpreting a compile-only word: ` and the reason |
| -15 | `forget` of one of Forth's own words | `invalid FORGET` |
| -16 | A defining word or `'` with no name after it, or `char` with no character | `attempt to use zero-length string as a name` |
| -17 | A pictured number longer than 256 characters | `pictured numeric output string overflow` |
| -21 | A deferred word that has no action yet | `unsupported operation` |
| -22 | Control words that do not match | `control structure mismatch: ` and the reason |
| -24 | An unknown escape in `s\"` | `invalid numeric argument` |
| -29 | A definition started inside another | `compiler nesting: a definition is already open` |
| -31 | `>body` of a word that has no data | `>BODY used on non-CREATEd definition` |
| -32 | `to`, `+to` or `is` with a name that it cannot change | `invalid name argument` |
| -38 | `include` of a file that does not exist | `non-existent file: NAME` |
| -39 | `[if]` or `{:` with no end | `unexpected end of file` |
| -45 | The interpreter, after a word that took too many floats | `floating-point stack underflow` |
| -2058 | An object sent a message it does not understand | `the object does not understand the message` |
| -2059 to -2063 | The [managed strings and vectors](../library/12-managed-data.md#error-codes) | |

A code that has no text is printed as `exception N`. The `ior` codes of the file and memory words, from -36 to -71, are of this kind, and are listed in [Files](../library/08-files.md#error-codes). They become throw codes when a program passes them to `throw`.

## How errors are reported

When an error or an uncaught exception ends a run, Forth prints a message and stops what it was doing. The form depends on what was being run:

| Being run | Form of the message |
|---|---|
| A line at the prompt, in a task window or the Forth shell | ` ? ` and the message |
| A file loaded by a line at the prompt | ` ? FILE:LINE: error: ` and the message |
| A file, or the line given with `-e`, run by `*Forth` | `FILE:LINE: error: ` and the message, on a new line |

```text
1 0 /
 ? division by zero
foo
 ? undefined word: foo
```

A file stops at its first error. The lines after it are not read, and `*Forth` ends with exit status 1 unless it was given `-i`, which continues to the prompt. When the error is in a file that the program included, the message names that file and its line. A file that ends while a definition is still open reports `FILE:LINE: error: a definition is not ended`.

At the prompt, an error in a file that a line loads also shows the file's name and line, after the ` ? `:

```text
include MyWords
 ? MyWords:12: error: undefined word: frob
```

## Faults

A fault happens when a word's machine code is stopped by the processor. Examples are `0 @`, which reads address 0, and `execute` given a number that is not an execution token. Forth catches the fault, prints

```text
Forth: Forth code stopped with signal 11
```

and recovers, as after an error. The signal number names the kind of fault: 11 for a bad address (`SIGSEGV`), 7 for a bus error (`SIGBUS`), 4 for an illegal instruction (`SIGILL`) and 8 for an arithmetic trap (`SIGFPE`). The program's words and data are kept, and the prompt continues. `catch` does not catch a fault.

A word that fills a stack, by pushing or calling itself endlessly, also stops with signal 11. Each stack has a guard at its end, so nothing else is harmed, and the Forth continues with its words intact.

Because addresses are not checked, a fault can also happen later than the mistake that caused it, for instance when a word stores through an address that a stack mistake has made wrong.

## Escape

In the Forth shell, Escape stops a running word the next time it prints, waits with `ms`, or reads a key or a line. The shell prints `Escape` and recovers as after a fault. The menu's Quit stops a running word in the same way, and then ends the shell.

In a task window, Escape interrupts the `f66` program itself, which ends it.

## What happens after an error

After an error, an uncaught exception, a fault or Escape, the interpreter:

1. discards the definition that was being compiled, if any;
2. empties the data stack, the float stack and the return stack;
3. returns to interpreting.

The words, classes and objects defined before the error stay defined, and their data stays in place. The base and the search order are unchanged, so after an error during work in hexadecimal, type `decimal`.
