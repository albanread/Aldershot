# Scheme

Scheme is a small, general-purpose programming language of the Lisp family. Its programs are made of expressions written as lists in parentheses, its procedures are values like any other, and it has first-class continuations and hygienic macros, which let a program define new control structures and new syntax. It is defined by a series of reports. The current standard for this implementation is the Revised^6 Report, R6RS.

ROSLIN provides Scheme as Chez Scheme 10.4.1, a fast, compiling implementation of R6RS with a large library. It runs in the `!Scheme` application, which gives it a RISC OS window with a structured editor and a REPL. Chez Scheme compiles every expression to native machine code for ROSLIN's `aarch64` or `x86_64` processor.

`!Scheme`'s engine is a 64-bit Linux program that contains Chez Scheme and the IDE, with a Scheme tree of start-up file, modules and demonstrations. ROSLIN adds its own front end, the Wimp task that owns the window, its own run targets, and a game pane module.

## A first program

Start `!Scheme`, type this into the editor, and press Ctrl-R:

```scheme
(define (greet name)
  (string-append "Hello, " name "!"))

(display (greet "ROSLIN"))
(newline)

(define (fib n)
  (if (< n 2) n (+ (fib (- n 1)) (fib (- n 2)))))

(printf "fib(30) = ~a~%" (fib 30))
(printf "2^100 = ~a~%" (expt 2 100))
```

The REPL, below the editor, shows `Hello, ROSLIN!`, `fib(30) = 832040` and the 31-digit power of two. [A first session](guide/04-tutorial.md) goes further.

## How this manual is arranged

The manual has five parts. The guide explains how to use `!Scheme`. The language reference describes Scheme's syntax and semantics. The library reference lists every built-in procedure, group by group. The RISC OS part describes how Scheme reaches the desktop. The appendices collect messages, limits and tables. Every keyword, procedure and variable has an entry under its own name, which the Index lists. The [glossary](glossary.md) explains the terms.

### Using Scheme

- [Scheme on ROSLIN](guide/01-scheme-on-roslin.md): the `!Scheme` application, its parts, the file type and the `*Scheme` command.
- [The IDE](guide/02-the-ide.md): the window, its menus and keys, the structural editor and the REPL.
- [Running programs](guide/03-running-programs.md): the REPL, task windows, `!GraphTask`, `!GamePane` and the command.
- [A first session](guide/04-tutorial.md): a guided session.

### Language reference

- [Lexical syntax](language/01-lexical-syntax.md): how numbers, strings, lists and the rest are written.
- [Data types](language/02-data-types.md): the types, truth and equivalence.
- [Expressions and control](language/03-expressions-and-control.md): evaluation, quotation, conditionals and iteration.
- [Binding](language/04-binding.md): definitions, `let` and its relatives, and assignment.
- [Procedures and continuations](language/05-procedures-and-continuations.md): `lambda`, multiple values, continuations and parameters.
- [Macros](language/06-macros.md): `syntax-rules`, `syntax-case` and the tools for writing them.
- [Records](language/07-records.md): defining data types.
- [Libraries and modules](language/08-libraries-and-modules.md): R6RS libraries and Chez Scheme's modules.
- [Errors and conditions](language/09-errors-and-conditions.md): raising and handling exceptions.
- [Condition types](language/10-condition-types.md): the hierarchy of conditions.
- [Evaluation and environments](language/11-evaluation-and-environments.md): `eval`, environments and loading.

### Library reference

- [Numbers](library/01-numbers.md) and [fixnums and flonums](library/02-fixnums-and-flonums.md).
- [Pairs and lists](library/03-pairs-and-lists.md), [symbols](library/04-symbols.md), and [characters and strings](library/05-characters-and-strings.md).
- [Vectors](library/06-vectors.md), [bytevectors](library/07-bytevectors.md), and [boxes, hashtables and enumerations](library/08-boxes-hashtables-and-enumerations.md).
- [Ports and transcoders](library/09-ports-and-transcoders.md), [reading and writing](library/10-reading-and-writing.md), [files and the system](library/11-files-and-the-system.md), and [input and output conditions](library/12-input-output-conditions.md).
- [Time and dates](library/13-time-and-dates.md), [threads, engines and interrupts](library/14-threads-engines-and-interrupts.md), and [storage management](library/15-storage-management.md).
- [Compiling](library/16-compiling.md), [debugging and profiling](library/17-debugging-and-profiling.md), [source objects](library/18-source-objects.md), and [the foreign interface](library/19-foreign-interface.md).
- [The ROSLIN library](library/20-roslin-library.md): the module loader and the engine's own procedures.
- [JSON](library/21-json.md), [CSV](library/22-csv.md), [command-line options](library/23-cli.md) and [cursors](library/24-user-app-cursor.md): the data modules.

### RISC OS and ROSLIN

- [How Scheme reaches RISC OS](riscos/01-how-scheme-reaches-riscos.md): the engine, the front end and the line protocol.
- [Files and RISC OS names](riscos/02-files-and-names.md): paths, file types and character sets.
- [SWIs from Scheme](riscos/03-swis.md): the `riscos` module.
- [Declaritive windows](riscos/04-declaritive-windows.md): windows made and handled in Scheme.
- [The game pane](riscos/05-game-pane.md): drawing in `!GamePane` and `!GraphTask`.

### Appendices

- [Messages](appendix/01-messages.md): the error messages and what they mean.
- [Limits](appendix/02-limits.md): sizes and ranges.
- [Differences](appendix/03-differences.md): from R6RS and from Chez Scheme alone.
- [Keyword table](appendix/04-keyword-table.md): every syntactic keyword.
- [Character set](appendix/05-character-set.md): Unicode, Latin-1 and where text is converted.

## Conventions

In syntax lines, a word in a form stands for an operand: `obj` any object, `z` any number, `x` a real number, `n` a non-negative integer, `int` an exact integer, `fx` a fixnum, `fl` a flonum, `list` a list, `string`, `char`, `symbol`, `vector`, `bytevector`, `procedure` and `port` objects of those types. `...` means the operand before it may be repeated. Several syntax lines show the forms a procedure accepts. In examples, `; =>` shows the value an expression returns.
