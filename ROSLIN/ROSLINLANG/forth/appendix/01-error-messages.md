# Error messages

This appendix lists the messages that Forth prints, grouped by where they come from. How errors are reported and handled is described in [Errors and exceptions](../language/07-exceptions-and-errors.md).

In the tables, `NAME` stands for the name of a word, `FILE` for a file name and `N` for a number.

## Messages of the programs

These are printed by the `f66` program and the Forth shell themselves.

| Message | Printed by | Meaning |
|---|---|---|
| `Syntax: Forth [-i] [<file>]  \|  Forth [-i] -e "<forth>"` | `*Forth` | An option was not understood; the status is 2 |
| `Forth: FILE not found` | `*Forth` | The file to run does not exist; the status is 1 |
| `Forth: the Forth could not be started` | `*Forth` | The Forth failed to start; the status is 1 |
| `Forth: the Forth did not start: TEXT` | Both | Why the Forth failed to start |
| `Forth: Forth code stopped with signal N` | Both | Forth code faulted; see [Faults](../language/07-exceptions-and-errors.md#faults) |
| `Forth: internal error: TEXT` | Both | The Forth's own code failed; the run ends with an error |
| `Escape` | The shell | Escape or Quit stopped a running word |
| `bye: the Forth is started again` | The shell | `bye` was run; a new Forth has started |
| `The Forth did not start.` | The shell | The Forth failed to start |

## Forms of an error

| Form | When |
|---|---|
| ` ? MESSAGE` | An error in a line typed at the prompt or in the shell |
| ` ? FILE:LINE: error: MESSAGE` | An error in a file that such a line loaded |
| `FILE:LINE: error: MESSAGE` | An error in a file run by `*Forth`, or in a file that it included |

## Messages with a reason

Some messages contain more than the text of their throw code.

| Message | Cause |
|---|---|
| `undefined word: NAME` | `NAME` is not a word or a number; the throw code is -13 |
| `non-existent file: NAME` | `include` or a similar word cannot find the file; -38 |
| `interpreting a compile-only word: not compiling` | A control word that does not open a structure, `literal` or another compiling word was used outside a definition; -14 |
| `interpreting a compile-only word: no definition is open` | `;` was used outside a definition; -14 |
| `interpreting a compile-only word: does> in a :noname definition` | `does>` was used in a definition that has no name; -14 |
| `compiler nesting: a definition is already open` | A definition was started inside another; -29 |
| `FILE:LINE: error: a definition is not ended` | The file ended before the `;` of a definition |
| `no such SWI: NAME` | `swi"` names a SWI that ROSLIN does not know; -2 |

`control structure mismatch: ` is followed by one of these reasons. The throw code is -22, and the definition is discarded.

| Reason | Cause |
|---|---|
| `unbalanced control flow in NAME` | A control structure in the definition `NAME` is not closed |
| `else without if`, `then without if` | There is no open `if` |
| `until without begin`, `while without begin`, `again without begin`, `repeat without begin` | There is no open `begin` |
| `repeat without while` | The `begin` loop has no `while` |
| `loop without do`, `+loop without do` | There is no open `do` |
| `leave outside a do loop` | `leave` is not inside a `do` loop |
| `endcase without case` | There is no open `case` |
| `locals inside a control structure` | `{:` comes after an `if`, `do` or `begin` that is still open |
| `more than 32 locals` | A definition has more than 32 locals |
| `not compiling` | `{:` was used outside a definition |

`abort"` and `assert` print the program's own text as the message. Forth's object words also use `abort"`:

| Message | Cause |
|---|---|
| `not inside a class` | `ivar:`, `:m`, `;m`, `super` or `end-class` outside a class |
| `subclass: the parent is not a class` | The value before `subclass` is not a class |
| `new: not a class` | The value before `new` is not a class |
| `super: -> and a message are wanted` | `super` is not followed by `->` |
| `more than 256 messages` | A session used more than 256 different message names |

## Throw codes

When an exception is not caught, the text of its code is printed. The codes are those of the Forth 2012 standard. Forth throws only some of them, which are listed in [Errors and exceptions](../language/07-exceptions-and-errors.md#throw-codes), but a program can throw any of them. A code with no text is printed as `exception N`.

| Code | Message |
|---|---|
| -1 | `aborted` |
| -2 | The text of `abort"`, or `aborted` when there is none |
| -13 | `undefined word: ` and the last word that was not found |
| -3 | `stack overflow` |
| -4 | `stack underflow` |
| -5 | `return stack overflow` |
| -6 | `return stack underflow` |
| -7 | `do-loops nested too deeply` |
| -8 | `dictionary overflow` |
| -9 | `invalid memory address` |
| -10 | `division by zero` |
| -11 | `result out of range` |
| -12 | `argument type mismatch` |
| -14 | `interpreting a compile-only word` |
| -15 | `invalid FORGET` |
| -16 | `attempt to use zero-length string as a name` |
| -17 | `pictured numeric output string overflow` |
| -18 | `parsed string overflow` |
| -19 | `definition name too long` |
| -20 | `write to a read-only location` |
| -21 | `unsupported operation` |
| -22 | `control structure mismatch` |
| -23 | `address alignment exception` |
| -24 | `invalid numeric argument` |
| -25 | `return stack imbalance` |
| -26 | `loop parameters unavailable` |
| -27 | `invalid recursion` |
| -28 | `user interrupt` |
| -29 | `compiler nesting` |
| -30 | `obsolescent feature` |
| -31 | `>BODY used on non-CREATEd definition` |
| -32 | `invalid name argument` |
| -37 | `file I/O exception` |
| -38 | `non-existent file` |
| -39 | `unexpected end of file` |
| -40 | `invalid BASE for floating point conversion` |
| -41 | `loss of precision` |
| -42 | `floating-point divide by zero` |
| -43 | `floating-point result out of range` |
| -44 | `floating-point stack overflow` |
| -45 | `floating-point stack underflow` |
| -46 | `floating-point invalid argument` |
| -57 | `exception in sending or receiving a character` |
| -58 | `[IF], [ELSE], or [THEN] exception` |

Forth defines these additional codes:

| Code | Message |
|---|---|
| -2058 | `the object does not understand the message` |
| -2059 | `the heap is full` |
| -2060 | `a managed value of the wrong kind` |
| -2061 | `nothing in the heap slot` |
| -2062 | `the string builder is full` |
| -2063 | `not valid UTF-8` |

The first is thrown by an object that is sent a message its class has no method for; see [Objects](../language/08-objects.md#errors). The others are thrown by the words of [Managed strings and vectors](../library/12-managed-data.md#error-codes).

## File and memory results

The `ior` codes of the file and memory words have no text. If one is passed to `throw` and not caught, it is printed as `exception N`.

| ior | Word | Meaning |
|---|---|---|
| -36 | `open-file`, `create-file` | The access method is not valid |
| -59 | `allocate` | No memory is left |
| -60 | `free` | The address is not that of a block in use |
| -61 | `resize` | No memory is left, or the address is not that of a block in use |
| -62 | `open-file`, `create-file` | The file cannot be opened or created |
| -63 | `close-file` | The file is not open |
| -64 | `read-file`, `read-line` | The read failed |
| -65 | `write-file`, `write-line` | The write failed |
| -66 | `delete-file` | The file cannot be deleted |
| -67 | `file-position` | The position cannot be read |
| -68 | `file-size` | The size cannot be read |
| -69 | `reposition-file` | The position cannot be set |
| -70 | `rename-file` | The file cannot be renamed |
| -71 | `flush-file` | The file is not open |

Two more codes have no text: -49, thrown by `set-order` for more than 64 word lists, and -78, thrown by `replaces` for a name that contains a `%` and returned by `substitute` when its result does not fit.

## SWI errors

A SWI that fails returns a RISC OS error block, which contains an error number and a text. `sys` and `swi` print the text on a separate line and throw -2, so the run then ends with `aborted`. `xsys` and `xswi` return the block to the program instead. ROSLIN's own messages include `SWI &N not known`, with the SWI's number in hexadecimal, for a number that libriscos has no SWI for, and, from the game pane, `this program is not in a game pane: drag it onto !GamePane or !GraphTask` and `GamePane's sprites and tiles are !GamePane's: drag the program onto it`.

The Forth shell refuses the SWIs that would make it a second desktop task, with `The Forth shell is a desktop task already: run a program that makes its own window by the menu's Run in > A task window`.
