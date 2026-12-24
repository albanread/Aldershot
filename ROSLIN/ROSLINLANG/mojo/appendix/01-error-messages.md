# Error messages

This appendix collects the messages a Mojo programmer meets on ROSLIN: from building a program, from the compiler, from a running program, from ROSLIN's SWI back end, and from the riscos package. Each table gives the message and what causes it.

## Building

These messages come from [`*Mojo`](../guide/02-the-mojo-command.md) and from !Code's engine.

| Message | Cause |
|---|---|
| `Syntax: *Mojo <source> [-o <program>]` | No source was given |
| `Mojo: -o needs a value` | `-o` was the last word |
| `Mojo: <word> is not an option` | A word that starts with `-` and is not `-o` |
| `Mojo: one source (<word>?)` | Two sources were given |
| `Mojo: <source> is not there` | The source is not a file |
| `Mojo: the source is not mojo.<name> or <name>/mojo: give -o <program>` | No program name can be made from the source's name |
| `Mojo: the program would be written over its source` | The program's name is the source's |
| `Mojo: !Code builds Mojo programs, and it has not been seen (Code$Dir is not set)` | The Filer has not seen !Code |
| `Mojo: the source could not be copied to <directory>` | The program's directory cannot be written |
| `Mojo: <source> did not compile` | The compile or the link failed. The messages above explain why |
| `This file has no main(): it is not a program of its own (a project builds it with others)` | The source has no `def main(` |
| `Save the file first: Build and Run work from its file` | !Code's document has no file |
| `This program imports the riscos library, which is in ROSLIN's SDK (/roslin/sdk: roslin/mojo and roslin/lib/mojo-riscos.rsp): this machine's has none` | A program on the riscos package, on a machine without the full SDK |
| `There is no Mojo runtime for this processor (the SDK's roslin/lib/mojo_rt.o, or !Code's SDK.<arch>.mojo_rt.o)` | Neither the SDK nor !Code has `mojo_rt.o` |
| `Mojo: <program> could not be run: <error>` | A build step's program could not be started |

## The compiler

The compiler writes each message as `<file>:<line>:<column>: error: <text>`, or `warning:` or `note:` in place of `error:`, with the line of source and a mark under the place. !Code and `*Mojo` read these lines as problems. The messages met most often are listed here, with what to write instead.

| Message | Cause and remedy |
|---|---|
| `'fn' has been removed; use 'def' instead` | Older Mojo's `fn`. Write `def` |
| `'alias' is deprecated; use 'comptime'` | Warning. Write `comptime NAME = value` |
| `'read' is deprecated; use 'imm'` | Warning. Write `imm`, or nothing |
| `'__del__' is deprecated; use '__deinit__'` | Write `def __deinit__(deinit self)` |
| `implicit declaration of 'x' is deprecated; add 'var' before the name` | Warning. Declare the variable with `var` |
| `global variables are not supported; move this into a function body or use 'comptime' to declare a constant` | A `var` at the top of a module |
| `cannot call function that may raise in a context that cannot raise` | Declare the caller `raises`, or put the call in `try` |
| `'raise' requires a surrounding 'try' block or the enclosing function to declare 'raises'` | The same, for a `raise` |
| `use of unknown declaration '<name>'` | A misspelt name, or one not imported. For a standard library type the message says which module to import it from |
| `unable to locate module '<name>'` | The module is not beside the source or on the import path. The standard library's modules are `std.<name>` |
| `cannot implicitly convert '<type>' value to '<type>'` | A value of the wrong type. Convert it explicitly, as `Int(x)` or `String(x)` |
| `value of type '<type>' cannot be implicitly copied, it does not conform to 'ImplicitlyCopyable'` | Write `.copy()` for a copy, or `^` to move it |
| `use of uninitialized value` | The variable has no value yet, or its value was moved away with `^` |
| `expression must be mutable in assignment` | Assigning to a `let` name, a constant, or an argument that is not `mut` |
| `expression must be mutable for in-place operator destination` | `+=` and the like on something that cannot change, such as a `for` loop's variable |
| `invalid use of mutating method on rvalue of type '<type>'` | Calling a `mut self` method on an argument that is not `mut` |
| `aliasing values passed mutably` | One value passed twice to one call where either could be changed, such as a list and a slice of it |
| `Could not infer capture convention of the captured value <name>` | A nested function uses an outer variable. Declare it `capturing`, or give a capture list |
| `variadic keyword arguments only support the 'var' convention; add 'var' before '**'` | Write `var **kwargs: T` |
| `unparenthesized lambda arguments are not supported` | Write `lambda (x: Int) -> Int: x + 1` |
| `field '<name>' has non-'Deinitable' type '<T>'` | A field whose type is a parameter. Add `& Deinitable` to the parameter's traits |
| `redundant trait composition: 'Copyable' already implies 'Movable'` | Warning. Omit the implied trait |
| `'Self' type may only be used inside a struct, trait, or extension` | `Self` outside a struct |
| `` `len(String/StringSlice)` is not supported because Mojo strings are UTF-8 encoded `` | Use `s.byte_length()` or `s.count_codepoints()` |
| `String does not support direct positional indexing like s[i]` | Use `s[byte=i]`, `s[codepoint=i]` or `s[grapheme=i]` |
| `'<type>' does not implement the '__iter__' method` | Looping over a tuple, or another type that cannot be iterated |
| `missing required argument: '__list_literal__'` | Older Mojo's `List[T](a, b)`. Write a literal, `[a, b]` |
| `Pointer is non-nullable` | A pointer made from address 0. Keep the address as an `Int` |
| `unexpected token in expression` | Often a Python statement that Mojo does not have: `match`, `del`, `yield`, `global`, `nonlocal` |
| `unexpected character` at line 1, column 1 | The file starts with a byte-order mark. Save it without one |
| `@export requires an explicit 'abi()' effect on the function` | Warning. Add `abi("C")` after the argument list |
| `use of unknown declaration 'value'` | Older Mojo's `@value`. Use `@fieldwise_init` and conform to `Copyable` |

## A running program

| Message | Cause |
|---|---|
| `Unhandled exception caught during execution: <text>` | An error escaped from a `main` declared `raises`. It is written to standard error, after the line `stack trace was not collected...`, and the program exits with status 1 |
| `<SWI name>: <message> (error &<number>)` | A generated binding's SWI failed. It is written to standard error and shown in an error box titled `Error`, and the program exits with status 1 |

## ROSLIN's SWI back end

| Number | Message | Cause |
|---|---|---|
| &1E6 | `SWI &<number> is not known on ROSLIN` | A SWI that ROSLIN does not answer. See [SWIs on ROSLIN](../riscos/12-swis-on-roslin.md) |
| &1E6 | `SWI name not known` | OS_SWINumberFromString with a name ROSLIN does not know |
| &1E6 | `Unknown dynamic area` | OS_ReadDynamicArea for an area other than 6 |
| &1E6 | `OS_GBPB <n> is not on ROSLIN` | An OS_GBPB reason other than 1 to 4, 9 and 10 |
| &1E6 | `OS_FSControl <n> is not on ROSLIN` | An OS_FSControl reason other than 18, 25, 26, 31 and 37 |
| &1E6 | `File type '<name>' not known` | OS_FSControl 31 with a name that is not a file type |
| &1E6 | `ROSApps_LinuxPath: no name or no room` | ROSApps_LinuxPath with no name or a buffer under 2 bytes |
| &1E6 | `ColourTrans_SetTextColour is not on ROSLIN` | ColourTrans_SetTextColour in a program without the ColourTrans module |
| &D6 | `Directory '<name>' not found` | OS_GBPB 9 or 10 on a directory that is not there |
| &D6 | `File '<name>' not found` | OS_FSControl 25 or 26 on an object that is not there |
| &C3 | `Rename '<a>' to '<b>': <reason>`, `Copy '<a>' to '<b>': <reason>` | A rename or copy that Linux refused |
| 0 | `TaskManager_EnumerateTasks: no room in the buffer` | A buffer with room for no task |
| 0 | `TaskManager_EnumerateTasks: no memory below 2 GB for the names` | The pool for task names could not be mapped |
| 0 | `The command failed` | OS_CLI with a command that failed without an error text |

## The riscos package

| Message | Raised by |
|---|---|
| `File '<name>' not found` | [`files.file_type`](../riscos/03-files.md#file_type), [`files.length`](../riscos/03-files.md#length), [`File`](../riscos/03-files.md#file)'s constructors, and FileSwitch itself |
| `Template '<name>' not found in <file>` | [`Window.from_template`](../riscos/07-desktop-applications.md#windowfrom_template) |
| `Application kernels are not on ROSLIN yet` | [`workers.load_kernel`](../riscos/10-workers-text-and-maths.md#load_kernel) |
| Declaritive's errors, such as `no node <id> in window <n>` or `<id> has no property <p>` | [`riscos.declaritive`](../riscos/08-declaritive.md) |
| The Worker errors, &C0180 to &C018F | [`riscos.workers`](../riscos/10-workers-text-and-maths.md#worker-errors) |

Declaritive shows two messages to the user in error boxes: `To save, drag the icon to a directory display.` and `Not enough memory for the data.`

## See also

- [Errors and error handling](../language/09-errors.md)
- [SWIs on ROSLIN](../riscos/12-swis-on-roslin.md)
