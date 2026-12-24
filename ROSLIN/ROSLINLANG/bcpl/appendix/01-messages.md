# Messages

This appendix lists the messages that the BCPL compiler, its run-time system and the `*BCPL` command produce, with their causes. Compile messages appear in the form `<file>:<line>: error: <message>`. In the tables, `...` stands for the part of the program or the name that the message quotes.

## Lexical errors

These come from reading the characters of the text. Each starts with `lex: `, and the compiler stops at the first one.

| Message | Cause |
|---|---|
| ``unexpected character `x` (0xNN)`` | A character that is not part of BCPL outside a string or comment, such as a byte above 127 or a backtick |
| ``unterminated /* … */ comment`` | A block comment with no `*/` |
| ``hex number `#X` requires at least one hex digit`` | `#X` not followed by a hexadecimal digit |
| ``digit `8` is not valid in an octal literal`` | An 8 or 9 in a number after `#` |
| ``unterminated string literal`` | The file ends inside a string |
| ``newline in string literal — close the string before the line break`` | A string that runs past the end of its line |
| ``unterminated `*` escape in string literal`` | A `*` at the very end of the file inside a string |
| ``unterminated character literal`` | The file ends after `'` |
| ``unterminated `*` escape in character literal`` | The file ends after `'*` |
| ``empty character literal `''` `` | `''` |
| ``newline in character literal`` | A line break after `'` |
| ``character literal missing closing `'` `` | More than one character between single quotes, or a multi-byte character |
| ``stray `$` — expected `$(` or `$)` `` | A `$` not followed by a bracket |

## Syntax errors

These come from parsing. The compiler stops at the first one.

| Message | Cause |
|---|---|
| ``expected declaration, got `...` `` | Something other than a declaration at the top level, such as a statement outside any procedure |
| ``expected expression, got `...` `` | An operator or keyword where a value should be, such as `x := + 1`, a missing operand, or a `#` that starts no number |
| ``expected identifier, got `...` `` | A keyword or symbol where a name should be, such as a keyword used as a variable name |
| ``expected `X`, got `...` `` | A particular symbol is missing, such as `)` or `=` |
| ``expected `=` or `BE` after parameter list, got `...` `` | A procedure with no body |
| ``expected `=` or `BE` after `AND name(params)`, got `...` `` | An `AND` chain with a part that has no body |
| ``expected `=` after `name`, got `...` `` | A `MANIFEST` or `GLOBAL` binding with no value |
| ``LET binding has N names but M expressions`` | Different numbers of names and values in a `LET` |
| ``multi-assignment has N targets but M values`` | Different numbers of targets and values in `:=` |
| ``expected `:=` after comma-separated targets, got `...` `` | A list of expressions that is not an assignment |
| ``expected `TO` in FOR loop, got `...` `` | A `FOR` without `TO` |
| ``expected `IN` in FOREACH, got `...` `` | A `FOREACH` without `IN` |
| ``expected `,` or `)` in FOREACH destructuring, got `...` `` | A bad list of names in `FOREACH (...)` |
| ``expected `ELSE` after TEST … THEN …, got `...` `` | A `TEST` without `ELSE` |
| ``expected `$(` or `{` after SWITCHON, got `...` `` | A `SWITCHON` without a bracketed body |
| ``expected CASE, DEFAULT or `$)` in SWITCHON, got `...` `` | A statement before the first `CASE` |
| ``unterminated SWITCHON — expected `$)` `` | A `SWITCHON` body that is not closed |
| ``unterminated block — expected `$)` `` | A block, or a `MANIFEST` or `GLOBAL` list, that is not closed. The line is that of the opening bracket. |
| ``expected `$(` or `{` to open block, got `...` `` | A `MANIFEST`, `STATIC` or `GLOBAL` list without brackets |
| ``expected `{` or `$(` block after POOL, got `...` `` | `POOL` not followed by a block |
| ``expected string literal after GET, got `...` `` | `GET` without a string |
| ``invalid integer `...` `` | An integer too large for 64 bits |
| ``invalid real `...` `` | A floating-point number that cannot be read |
| `GLOBALS (the classic slot-pinning global-vector form) is not supported in NewBCPL ...` | `GLOBALS` was used |
| `` `name: K` slot-pinning is the classic GLOBALS form; ... `` | A `GLOBAL` binding written `name : number` |
| ``expected `$(` or `{` after CLASS header, got `...` `` | A `CLASS` without a body |
| ``unterminated CLASS body — expected `$)` `` | A `CLASS` body that is not closed |
| ``expected class member (DECL / LET / FLET / ROUTINE / FUNCTION), got `...` `` | Something else inside a `CLASS` |
| ``expected ROUTINE or FUNCTION after VIRTUAL, FINAL or ABSTRACT in a class, got `...` `` | `VIRTUAL`, `FINAL` or `ABSTRACT` not followed by a method |
| ``expected `=` or `BE` after ROUTINE parameters, got `...` `` | A class method with no body; also for `FUNCTION` |
| ``unterminated ASM body — missing closing `}` `` | An `ASM` body that is not closed |
| `Objective-C message has a receiver but no selector` | `[x]` |
| ``expected an Objective-C selector keyword or `]` `` | A bad Objective-C message |

## Checking errors

These come from checking the program after parsing. The compiler lists all of them.

| Message | Cause |
|---|---|
| ``cannot assign to `s % i` on a String — NSStrings are immutable; ...`` | An assignment to a character of a value that the compiler knows to be a string. See [strings and characters](../language/08-strings-and-characters.md#characters-of-a-string). |
| ``cannot assign to `s ! i` / `s !# i` on a String — ...`` | An assignment through `!` or `.%` to a value known to be a string |
| ``cannot use `!` / `!#` subscript on a String — ...`` | `s!i` read from a value known to be a string; use `s % i` |

### Classes

These concern [classes and objects](../language/14-classes-and-objects.md). `A` and `B` stand for the names of classes, `f` for a method and `x` for a field or a variable.

| Message | Cause |
|---|---|
| ``there are two classes named `A` `` | Two classes with one name |
| `` `BOOL` is a type, so a class may not have that name`` | The name of a type used for a class |
| `` `B` extends `A`, but there is no class of that name`` | A misspelt base class, or a module that is not in the library |
| `` `A` extends itself, through `B` `` | A circle of `EXTENDS` |
| `` `A` has two members named `x` `` | Two members with one name in a class |
| `` `A` already has a member named `x` `` | A field with the name of a member of the base class |
| ``a member may not be named `SELF` `` | A member called `SELF` or `SUPER` |
| ``a class is declared outside any routine`` | `CLASS` inside a procedure |
| ``there is no type or class named `Q` `` | An unknown name after `AS` |
| `` `B` has no body for the ABSTRACT method `f` (of `A`): write one, or make it an ABSTRACT CLASS`` | An abstract method that the class does not supply |
| `` `A` has an ABSTRACT method, so it must be an ABSTRACT CLASS`` | `ABSTRACT` missing before `CLASS` |
| `` `f` is ABSTRACT, so it cannot be FINAL ...`` | An abstract method that is also `FINAL` or private |
| `` `CREATE` cannot be ABSTRACT`` | `ABSTRACT` before `CREATE` or `RELEASE` |
| `` `CREATE` returns nothing, so it is a ROUTINE with a body after BE`` | `CREATE` or `RELEASE` declared as a `FUNCTION` |
| `` `RELEASE` is called when an object is freed, so it has no parameters`` | A `RELEASE` with parameters |
| `` `f` is FINAL in `A`, so `B` cannot have its own`` | A `FINAL` method overridden |
| `` `f` takes 1 parameter in `A` and 2 here``, `` `f` is a FUNCTION in `A` and a ROUTINE here``, and similar messages about types and visibility | A method that does not match the one it overrides |
| `` `f` returns FLOAT here and STRING in `A` `` | The versions of a method return different types |
| ``there is no class named `Q` `` | `NEW`, `ISMEMBER` or `AS_CLASS` with an unknown class |
| `` `A` is an ABSTRACT CLASS: make an object of a class that extends it`` | `NEW` of an abstract class |
| `` `CREATE` of `A` takes 1 argument, and this gives it 2``, and the same for other methods | The wrong number of arguments |
| `` `A` has no `CREATE`, so `NEW A` takes no arguments`` | Arguments that nothing receives |
| `` `A` has no member named `x` ``, `` `A` has no method named `f` `` | A misspelt name, or an object of another class |
| ``no class has a member named `x` ``, ``no class has a method named `f` `` | The same, for an object of unknown class |
| `` `x` is FLOAT in `A` and STRING in `B`: give the object's class with AS, ...`` | A member of an object of unknown class, when the classes disagree about its type |
| `` `f` is a method of `A`: call it, with brackets after its name`` | A method's name without brackets |
| `` `x` is a field of `A`, not a method`` | A field's name with brackets |
| `` `f` is a method of `A`: write `SELF.f(...)` `` | A method called by its plain name |
| `` `x` is private to `A` ``, `` `x` is protected: only the methods of `A` and of classes that extend it may use it`` | A member used where it is not visible |
| `` `SELF` has a meaning only in a method`` | `SELF` or `SUPER` outside a class |
| `` `A` extends no class, so `SUPER` has no meaning in it`` | `SUPER` in a class without a base class |
| `` `f` is ABSTRACT in `A`, so `SUPER` has none to call`` | `SUPER` with an abstract method |
| `` `SELF` cannot be assigned to`` | An assignment to `SELF` |
| `` `x` is an `A`, but this is a `B`, and no `B` is one``, and the same for arguments | An object of the wrong class |
| ``... which need not be one: `AS_CLASS(..., B)` checks it`` | An object of a base class where one of an extending class is needed |
| ``no `A` is a `B` `` | `AS_CLASS` that could never succeed |
| `` `x` is freed at the end of its block, so ...`` | An object of a `MANAGED` class, or of a `USING`, that is returned, retained, disposed of or replaced |
| `` `x` of `f` is an `FQUAD`, which is wider than an argument can be ...`` | A pack of more than one word as a parameter |
| ``a message to a Mac object, `[object message]`, works only on the Mac`` | An Objective-C message |

## Build errors

These come after the program has been checked, while it is linked and turned into machine code. Most are reported against line 0 of the program.

| Message | Cause |
|---|---|
| `no such routine: name, name, ...` | Names that are called or used but defined nowhere. See [link errors](../language/12-errors.md#link-errors). |
| `no such name: name` | One name defined nowhere: the `*BCPL` command's form of `no such routine`, at the line of the name's first use |
| `the program has no START` | No procedure called `START` |
| `cannot be read` | The program's file, or a file that `GET` found, could not be read |
| ``GET "name": not found beside it or in the library`` | See [GET](../language/11-modules-and-get.md#get) |
| `GET nesting is more than 32 deep (a GET that includes itself?)` | A chain of `GET`s more than 32 deep |
| `module <name>: <reason>` | A library module could not be linked with the program |
| `LLVM verify: <reason>` | LLVM found the generated code inconsistent; an internal problem |
| `the JIT could not be made: <reason>` | LLVM's JIT could not start |
| `START could not be made` | LLVM could not produce the code for `START` |
| `code generation: <reason>` | LLVM's code generator failed, with `-c` |
| `(more errors not shown)` | More than 50 errors; the rest are not listed |

## Run-time errors

These are written on the standard output when a program stops.

| Message | Cause |
|---|---|
| `<text> (error &<number>)` | `SYS` or `SYSN` called a SWI that returned an error; the library modules' routines produce it too, because they call `SYS` |
| `SYSN: no SWI is called <name>` | `SYSN` or `XSYSN` was given a name that is not a SWI |
| ``BCPL: the program stopped: line <n>: nil has no `<name>` `` | A member of nil was used. This and the next five are described in [classes and objects](../language/14-classes-and-objects.md#errors). For another file the line is followed by its name, as in `line 12 of Shapes`. |
| ``BCPL: the program stopped: line <n>: `<name>` of something that is not an object`` | A member of a number, a string or a vector was used |
| ``BCPL: the program stopped: line <n>: `<name>` of an object that has been freed`` | A method of an object was called after `DISPOSE` |
| ``BCPL: the program stopped: line <n>: `<Class>` has no member named `<name>` ``, and similar messages about its kind, its arguments or its visibility | An object whose class the compiler did not know was not of the kind expected |
| ``BCPL: the program stopped: line <n>: AS_CLASS wants a `<Class>`, and this is ...`` | `AS_CLASS` was given an object of another class |
| `BCPL: the program stopped: line <n>: DISPOSE of ...` | `DISPOSE` of an object that has been freed, or of something that is not an object |
| `BCPL: the program stopped: FREEVEC: the vector at &<address> was freed already` | A second `FREEVEC` of a vector. See [FREEVEC](../language/07-vectors-and-memory.md#freevec). |
| `BCPL: the program stopped: FREEVEC: &<address> is not a vector that GETVEC gave` | `FREEVEC` of a string, a list, an address inside a vector or any other address the heap did not allocate |
| `BCPL: the program stopped: FREELIST: the list cell at &<address> was freed already (...)` | A list freed twice, or one that shares cells with a list freed before. See [FREELIST](../language/09-lists.md#freelist). |
| `BCPL: the program stopped: FREELIST: &<address> is not a list cell` | `FREELIST` of something that is not a list |
| `BCPL: the program stopped: out of memory (<what>)` | No memory was left for a `VEC`, a list cell or a string. `GETVEC` returns 0 instead. |
| `BCPL: the program stopped: <reason>` | The run-time system met a condition it could not handle |
| `BCPL: internal error: <reason>` | The compiler failed while compiling the program; the command then writes `BCPL: the program could not be started` |
| `GamePane: this program is not in a game pane: drag it onto !GamePane or !GraphTask` | `gamepane_attach` outside a pane; the program continues |
| `The game pane has gone` | The pane closed while the program ran |

## Command messages

The `*BCPL` command writes these on the standard error stream.

| Message | Exit status | Cause |
|---|---|---|
| `Syntax: BCPL [-c] [-t] [-O0..3] <file> [<arguments>]` | 2 | No file named |
| `BCPL: <file> not found` | 1 | The file does not exist |
| `BCPL: the program did not compile` | 1 | Compile or build errors, listed above it |
| `BCPL: the program could not be started` | 1 | An internal error before the program ran |
| `BCPL: the program stopped: <reason> (signal N, address &ADDRESS, pc &PC)` | 1 | A fault. The reason is `it used a zero pointer`, `it used memory it may not use` or `an instruction it may not run`. |
| `BCPL: the program stopped: it ran out of memory, or the runtime gave up (signal 6)` | 1 | The run-time system aborted, most often because memory ran out where it could not report its own error |
| `BCPL: the program stopped with an error` | 1 | A run-time error, written above it |

With `-t` the command also writes `Compiled in N ms (front end M ms)`, and with `-d` it writes lines such as `JIT code .text at &ADDRESS (N bytes)`, `JIT data .data at &ADDRESS (N bytes)` and `START &ADDRESS`.

## IDE messages

See [the IDE](../guide/03-the-ide.md#ide-messages).

## See also

- [Errors](../language/12-errors.md)
- [The *BCPL command](../guide/02-the-bcpl-command.md)
