# Glossary

## A

**Alias.** A RISC OS `*` command defined as text in a system variable `Alias$Name`. `*Scheme` is one, set by `!Boot`. See [Scheme on ROSLIN](guide/01-scheme-on-roslin.md#the-scheme-command).

**Annotation.** A datum paired with the source object that records where it was read from. See [Source objects](library/18-source-objects.md#annotations).

**Application directory.** A RISC OS directory whose name starts with `!`, shown by the Filer as a single icon and run when double-clicked. `!Scheme` is one. See [Scheme on ROSLIN](guide/01-scheme-on-roslin.md#the-parts-of-scheme).

**Association list.** A list of pairs, each a key and a value, searched with `assq`, `assv` or `assoc`. Declaritive events and JSON objects are association lists. See [Pairs and lists](library/03-pairs-and-lists.md#association-lists).

## B

**Binding.** The association of an identifier with a variable's location or with a keyword. See [Binding](language/04-binding.md).

**Bignum.** An exact integer too large to be a fixnum. See [Numbers](library/01-numbers.md).

**BOX.** A sister project of ROSLIN that runs RISC OS as one Linux process. `!Scheme`'s engine and Scheme tree come from it. See [Differences](appendix/03-differences.md#from-scheme-on-box).

**Box.** A single mutable cell holding one value. See [Boxes, hashtables and enumerations](library/08-boxes-hashtables-and-enumerations.md#boxes).

**Buffer.** A piece of text open in the `!Scheme` editor, shown as a tab. Each buffer may be tied to a file. See [The IDE](guide/02-the-ide.md#keys-for-buffers-and-focus).

**Bytevector.** A block of bytes, each 0 to 255. See [Bytevectors](library/07-bytevectors.md).

## C

**Café.** Chez Scheme's own REPL. The `!Scheme` IDE does not use it. See [Debugging and profiling](library/17-debugging-and-profiling.md#chez-schemes-own-repl).

**Closure.** A procedure together with the bindings that were visible where it was created. See [Binding](language/04-binding.md#scope).

**Codec.** The part of a transcoder that turns characters into bytes and back, such as UTF-8 or Latin-1. See [Ports and transcoders](library/09-ports-and-transcoders.md#codecs-and-transcoders).

**Collector.** The garbage collector, which reclaims the memory of objects that nothing refers to. See [Storage management](library/15-storage-management.md).

**Condition.** A record that describes an exception: its type, message, the procedure that raised it, and the objects involved. See [Errors and conditions](language/09-errors-and-conditions.md).

**Continuation.** The rest of a computation from some point, which `call/cc` captures as a procedure. See [Procedures and continuations](language/05-procedures-and-continuations.md#continuations).

**Continuation mark.** A key and value attached to a frame of the continuation. See [Procedures and continuations](language/05-procedures-and-continuations.md#continuation-marks).

## D

**Datum.** A piece of data in its written form, as `read` reads it. A program is made of data. See [Lexical syntax](language/01-lexical-syntax.md).

**Declaritive.** ROSLIN's widget library, which lays out windows from JSON descriptions. Scheme reaches it through the `declaritive` module. See [Declaritive windows](riscos/04-declaritive-windows.md).

## E

**Engine.** In `!Scheme`, the Linux program that contains Chez Scheme and the IDE, started by the front end. In Chez Scheme, also a computation that runs for a limited number of ticks, made by `make-engine`. See [How Scheme reaches RISC OS](riscos/01-how-scheme-reaches-riscos.md) and [Threads, engines and interrupts](library/14-threads-engines-and-interrupts.md#engines).

**Environment.** A mapping from identifiers to bindings, in which `eval` evaluates. See [Evaluation and environments](language/11-evaluation-and-environments.md).

**Ephemeron.** A pair whose key is held weakly and whose value is kept only while the key is reachable from elsewhere. See [Storage management](library/15-storage-management.md#weak-and-ephemeron-pairs).

**Exact.** Of a number: held without rounding, as an integer or a ratio. See [Numbers](library/01-numbers.md#exactness).

## F

**Fasl.** Chez Scheme's fast-loading binary form of data and compiled code. See [Reading and writing](library/10-reading-and-writing.md#fasl-data).

**File type.** RISC OS's 12-bit number for the kind of a file, kept on ROSLIN as a `,xxx` suffix of the Linux name. Scheme source is &ED1. See [Files and RISC OS names](riscos/02-files-and-names.md#file-types).

**Filer.** The RISC OS desktop's file manager, which shows directories as windows of icons. See [Scheme on ROSLIN](guide/01-scheme-on-roslin.md#starting-scheme).

**Fixnum.** An exact integer small enough to be held directly in a machine word. On ROSLIN a fixnum has 61 bits. See [Fixnums and flonums](library/02-fixnums-and-flonums.md).

**Flonum.** An inexact real number, held as an IEEE 754 double. See [Fixnums and flonums](library/02-fixnums-and-flonums.md).

**Front end.** `!Scheme`'s `!RunImage`, the RISC OS task that owns the window and passes your actions to the engine. See [How Scheme reaches RISC OS](riscos/01-how-scheme-reaches-riscos.md#the-two-processes).

**Ftype.** A description of a C data layout, used to read and write C data from Scheme. See [The foreign interface](library/19-foreign-interface.md#foreign-types).

## G

**Game pane.** ROSLIN's 640 by 360 indexed-colour picture for games, shown by `!GamePane`. See [The game pane](riscos/05-game-pane.md).

**Gensym.** A symbol created to be distinct from every other symbol. See [Symbols](library/04-symbols.md#gensyms).

**GraphTask.** The ROSLIN application that runs a program and draws its VDU output in a window. Scheme programs can draw there through the game pane module. See [Running programs](guide/03-running-programs.md#run-in-graphtask-or-gamepane).

**Guardian.** A procedure that tells a program when objects registered with it have become unreachable. See [Storage management](library/15-storage-management.md#guardians).

## H

**Hashtable.** A table that maps keys to values, with fast lookup. See [Boxes, hashtables and enumerations](library/08-boxes-hashtables-and-enumerations.md#making-hashtables).

**Hygiene.** The property of Scheme's macros that names a macro introduces cannot capture, or be captured by, names in the code that uses it. See [Macros](language/06-macros.md).

## I

**Icon bar.** The strip along the bottom of the RISC OS desktop that holds an icon for each running application. See [Scheme on ROSLIN](guide/01-scheme-on-roslin.md#starting-scheme).

**Identifier.** A name in a program, which refers to a variable or a keyword. See [Lexical syntax](language/01-lexical-syntax.md#identifiers).

**IDE.** Integrated development environment: the `!Scheme` window's editor and REPL. See [The IDE](guide/02-the-ide.md).

**Inexact.** Of a number: held as a flonum, possibly rounded. See [Numbers](library/01-numbers.md#exactness).

**Interaction environment.** The REPL's top level, where every evaluation in `!Scheme` takes place. See [`interaction-environment`](language/11-evaluation-and-environments.md#interaction-environment).

**Interrupt.** A request, from the timer, the keyboard or the collector, that Chez Scheme handles between steps of a computation. Escape in the IDE stops an evaluation by a keyboard interrupt. See [Threads, engines and interrupts](library/14-threads-engines-and-interrupts.md#timers-and-interrupts).

## K

**Keyword.** An identifier bound to syntax, such as `if` or a macro's name. See [Keyword table](appendix/04-keyword-table.md).

## L

**Latin-1.** The character set ISO 8859-1, in which RISC OS's desktop works. See [Character set](appendix/05-character-set.md).

**Library.** An R6RS unit of code with a name, exports and imports. See [Libraries and modules](language/08-libraries-and-modules.md).

**List.** A chain of pairs ending in the empty list. See [Pairs and lists](library/03-pairs-and-lists.md).

## M

**Macro.** A keyword whose uses are rewritten into other forms before the program runs. See [Macros](language/06-macros.md).

**Module.** In Chez Scheme, a group of definitions with exports, made with `module`. In `!Scheme`, also a file of the Scheme tree's `lib` directory loaded with `load-module`. See [Libraries and modules](language/08-libraries-and-modules.md#modules) and [The ROSLIN library](library/20-roslin-library.md#modules).

**Mouse buttons.** RISC OS names its three mouse buttons SELECT (left), MENU (middle) and ADJUST (right). MENU opens a menu over the window under the pointer. See [The IDE](guide/02-the-ide.md#the-mouse).

## O

**Obey file.** A RISC OS file of `*` commands run in turn, such as `!Boot` and `!Run`. See [Scheme on ROSLIN](guide/01-scheme-on-roslin.md#the-parts-of-scheme).

## P

**Pair.** An object with two fields, the car and the cdr. See [Pairs and lists](library/03-pairs-and-lists.md#pairs).

**Parameter.** A procedure that holds a value, changed temporarily with `parameterize`. See [Procedures and continuations](language/05-procedures-and-continuations.md#parameters).

**Port.** A source or sink of characters or bytes. See [Ports and transcoders](library/09-ports-and-transcoders.md).

**Procedure.** A value that can be called with arguments. Procedures are Scheme's functions. See [Procedures and continuations](language/05-procedures-and-continuations.md).

**Promise.** A delayed computation made by `delay`, run once by `force`. See [Expressions and control](language/03-expressions-and-control.md#promises).

**Property list.** A small table of keys and values attached to a symbol. See [Symbols](library/04-symbols.md#property-lists).

## Q

**Quasiquote.** A form of quotation, written with a back-quote, in which parts marked with `,` or `,@` are evaluated. See [`quasiquote`](language/03-expressions-and-control.md#quasiquote).

## R

**R6RS.** The Revised^6 Report on the Algorithmic Language Scheme, the standard that Chez Scheme implements. See [Differences](appendix/03-differences.md#from-the-r6rs-standard).

**Record.** An object with named fields, of a type the program defines. See [Records](language/07-records.md).

**Record-type descriptor.** The object that describes a record type, its fields and its parent. See [Records](language/07-records.md).

**REPL.** Read-evaluate-print loop: the part of the IDE where you type forms and see their values. See [The IDE](guide/02-the-ide.md#the-repl).

**RISC OS.** The operating system whose desktop ROSLIN rebuilds. See [How Scheme reaches RISC OS](riscos/01-how-scheme-reaches-riscos.md).

**ROSLIN.** The RISC OS desktop built as ordinary Linux programs, on which `!Scheme` runs. See [How Scheme reaches RISC OS](riscos/01-how-scheme-reaches-riscos.md).

**Run target.** One of the places where `!Scheme` can run a program: the REPL, a task window, `!GraphTask` or `!GamePane`. See [Running programs](guide/03-running-programs.md).

## S

**S-expression.** A datum written in Scheme's syntax: an atom, or a list of s-expressions in parentheses. The structural editor works on whole s-expressions. See [The IDE](guide/02-the-ide.md#structural-editing-keys).

**Scheme tree.** The directory `Scheme` inside `!Scheme`, which contains `init.ss`, the modules and the demonstrations. See [Scheme on ROSLIN](guide/01-scheme-on-roslin.md#the-scheme-tree).

**Source object.** A record of where a piece of source text lies in a file. See [Source objects](library/18-source-objects.md).

**Stencil vector.** A small sparse vector whose elements stand for the bits of a mask. See [Vectors](library/06-vectors.md#stencil-vectors).

**SWI.** A RISC OS system call, named by a number. See [SWIs from Scheme](riscos/03-swis.md).

**Symbol.** A name as a value, unique for each spelling. See [Symbols](library/04-symbols.md).

**Syntax object.** The form in which macros see code, which is data with the lexical context of each identifier. See [Macros](language/06-macros.md).

**System variable.** A named string that RISC OS keeps for all programs, such as `Scheme$Dir`. See [Scheme on ROSLIN](guide/01-scheme-on-roslin.md#the-system-variables).

## T

**Tail call.** A call that is the last thing a procedure does, which uses no stack. See [Expressions and control](language/03-expressions-and-control.md#tail-calls).

**Task window.** A RISC OS text window in which a command runs as at a terminal. See [Running programs](guide/03-running-programs.md#run-in-a-task-window).

**Thread.** An operating-system thread running Scheme code at the same time as others. See [Threads, engines and interrupts](library/14-threads-engines-and-interrupts.md#threads).

**Thunk.** A procedure that takes no arguments, passed to another procedure to be called later, as `dynamic-wind` takes its body. See [Procedures and continuations](language/05-procedures-and-continuations.md#making-procedures).

**Top level.** The outermost level of a program or of the REPL, where definitions are not inside any other form. See [Evaluation and environments](language/11-evaluation-and-environments.md#the-top-level).

**Transcoder.** A codec with an end-of-line style and an error-handling mode, which makes a binary port textual. See [Ports and transcoders](library/09-ports-and-transcoders.md#codecs-and-transcoders).

## U

**Unicode.** The universal character set. Scheme's characters and strings hold Unicode characters, which become Latin-1 where text reaches RISC OS. See [Character set](appendix/05-character-set.md#unicode-in-scheme).

**Unspecified value.** The value of a form called for its effect, which the REPL does not show. See [`void`](language/05-procedures-and-continuations.md#void).

## V

**Vector.** A fixed-length sequence of values with constant-time indexing. See [Vectors](library/06-vectors.md).

## W

**Weak pair.** A pair whose car does not keep its object alive. See [Storage management](library/15-storage-management.md#weak-and-ephemeron-pairs).

**Wimp.** The RISC OS window manager, which on ROSLIN is a window server. The front end is a Wimp task. See [How Scheme reaches RISC OS](riscos/01-how-scheme-reaches-riscos.md).
