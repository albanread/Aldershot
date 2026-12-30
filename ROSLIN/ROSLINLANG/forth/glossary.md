# Glossary

## A

**Address.** A number that names a byte of memory. An address takes one cell, and the Forth's own are all below 2 GB. See [Memory and data space](library/04-memory.md).

**Alias.** A system variable named `Alias$NAME`, whose value is the command that `*NAME` runs. `!Forth.!Boot` sets `Alias$Forth`. See [The Forth command](guide/02-the-forth-command.md#the-commands-settings).

**Application directory.** A directory whose name starts with `!`, which the Filer shows as an application. `!Forth` is one. See [The !Forth application](guide/01-the-application.md).

## B

**Base.** The radix in which numbers are printed and read, 10 at the start. See [Numbers in and out](library/06-numbers-in-and-out.md#the-number-base).

**BOX.** ROSLIN's sister project, a 64-bit RISC OS over Linux, from which the `!Forth` application comes. See [Differences](appendix/03-differences.md#from-box).

## C

**Cell.** The unit of the stacks and of memory, 64 bits on Forth. See [Cells and stacks](language/02-cells-and-stacks.md#the-cell).

**Class.** A kind of object: a set of instance variables and methods, with a parent class. See [Objects](language/08-objects.md).

**Colon definition.** A new word defined with `:` and `;` from words that exist already. See [Interpreting and compiling](language/03-interpreting-and-compiling.md#colon-definitions).

**Compiling.** The state of the outer interpreter between `:` and `;`, in which words are added to a definition instead of being run. See [Interpreting and compiling](language/03-interpreting-and-compiling.md).

**Counted string.** A string whose first byte holds its length. See [Strings and characters](library/05-strings-and-characters.md#counted-strings).

## D

**Data space.** The memory in which variables, `create`d data and string literals are kept, whose next free byte is returned by `here`. See [Memory and data space](library/04-memory.md#data-space).

**Data stack.** The stack on which words take their arguments and leave their results. See [Cells and stacks](language/02-cells-and-stacks.md#the-data-stack).

**Declaritive.** A ROSLIN module that creates desktop windows from a description in JSON. See [Desktop windows with Declaritive](riscos/03-declaritive-windows.md).

**Defining word.** A word that creates a new word, such as `:`, `variable`, `constant` or a word made with `create` and `does>`. See [Defining words](language/05-defining-words.md).

**Deferred word.** A word whose action is set, and can be changed, after it is defined. See [Defining words](language/05-defining-words.md#deferred-words).

**Dictionary.** The Forth's record of the words it knows, searched by name. See [System words](library/10-system-words.md#the-dictionary).

**Double number.** A number of two cells, 128 bits, with the high cell on top, written with a point at its end, as in `1.`. See [Arithmetic](library/02-arithmetic.md#double-numbers).

## E

**Error block.** The result of a SWI that failed: an error number followed by its text. See [SWI calls](riscos/01-swi-calls.md#how-a-call-works-on-roslin).

**Escape.** The key that stops a running word in the Forth shell, and that ends the `f66` program in a task window. See [Errors and exceptions](language/07-exceptions-and-errors.md#escape).

**Exception.** A non-zero throw code raised by `throw`, by a program or by the Forth itself, which returns control to the most recent `catch`. See [Errors and exceptions](language/07-exceptions-and-errors.md#exceptions).

**Execution token.** A number that stands for a word, which `execute` runs. On Forth it is the address of the word's code. See [System words](library/10-system-words.md#execution-tokens).

## F

**Fault.** A stop of Forth code by the processor, such as a read of a bad address, which Forth reports as `Forth: Forth code stopped with signal N`. See [Errors and exceptions](language/07-exceptions-and-errors.md#faults).

**File type.** RISC OS's 12-bit number for the kind of a file, such as &A74 for Forth source, carried on ROSLIN in a `,xxx` suffix of the Linux name. See [Files and names](riscos/02-files-and-names.md).

**Filer.** The desktop application that shows directories and files as icons. See [The !Forth application](guide/01-the-application.md).

**Flag.** A cell that is false when it is 0 and true otherwise. The true flag that Forth's words return is -1. See [Comparison and logic](library/03-comparison-and-logic.md).

**Float stack.** The stack that holds floating-point numbers. See [Floating point](library/07-floating-point.md).

**Forth shell.** The desktop window in which to try and write Forth, opened by double-clicking `!Forth`. See [The Forth shell](guide/03-the-forth-shell.md).

## G

**Game pane.** A picture of 640 by 360 pixels for games, shown by `!GamePane`, drawn with the `GamePane_` SWIs. See [Graphics and the game pane](riscos/05-graphics-and-the-game-pane.md#the-game-pane).

**Garbage collector.** The part of Forth that reclaims the memory of managed values that nothing refers to any more. See [Managed strings and vectors](library/12-managed-data.md#what-is-kept).

**GraphTask.** The application that gives a program its own RISC OS screen in a window and draws its VDU codes. See [Running programs](guide/04-running-programs.md#under-graphtask).

## H

**Heap slot.** A cell for a managed value, made with `HEAPPTR`. See [Managed strings and vectors](library/12-managed-data.md#heapptr).

## I

**Immediate word.** A word that runs while a definition is being compiled, instead of being compiled into it. See [Compiling and word lists](library/11-compiling-and-word-lists.md#compiling-and-immediate-words).

**Instance variable.** A field of an object, declared with `ivar:`. See [Objects](language/08-objects.md#instance-variables).

**ior.** An input/output result: 0 for success, or a negative error code, returned by the file and memory words. See [Files](library/08-files.md#error-codes).

## L

**libriscos.** The library that provides every ROSLIN program with RISC OS's SWIs, file names and system variables. See [SWI calls](riscos/01-swi-calls.md).

**Literal.** A number compiled into a definition, which the definition pushes when it runs. See [Interpreting and compiling](language/03-interpreting-and-compiling.md).

**Local variable.** A named value that belongs to one call of a definition, declared with `{: ... :}`. See [Local variables](language/06-locals.md).

## M

**Managed string.** A string that is one cell on the stack, and whose memory is reclaimed automatically. See [Managed strings and vectors](library/12-managed-data.md#making-and-reading-strings).

**Message.** A request sent to an object with `->`, answered by the method of the object's class. See [Objects](language/08-objects.md#objects-and-messages).

**Method.** The code that a class runs for a message, defined with `:m` and `;m`. See [Objects](language/08-objects.md#methods).

## N

**Name token.** A number that stands for a word's entry in the dictionary, returned by `find-name`. See [System words](library/10-system-words.md#the-dictionary).

## O

**Obey file.** A text file of `*` commands, run one after another, such as `!Boot` and `!Run`. See [The !Forth application](guide/01-the-application.md).

**Object.** A block of data space whose first cell points to its class, made with `new`. See [Objects](language/08-objects.md).

**Outer interpreter.** The part of the Forth that reads the input word by word and runs or compiles each. See [Interpreting and compiling](language/03-interpreting-and-compiling.md#the-outer-interpreter).

## P

**Parsing word.** A word that reads the text after it in the source, such as `:`, `s"` or `'`. See [Compiling and word lists](library/11-compiling-and-word-lists.md#the-input-source).

**Pictured numeric output.** Building the text of a number digit by digit with `<#`, `#`, `#s` and `#>`. See [Numbers in and out](library/06-numbers-in-and-out.md#pictured-numeric-output).

**Prompt.** The state in which Forth waits for lines typed by the user, printing ` ok` after each. See [The Forth command](guide/02-the-forth-command.md#the-prompt).

## R

**Register block.** The eleven cells `regs`, which hold R0 to R9 and the flags for SWI calls. See [SWI calls](riscos/01-swi-calls.md#the-register-block).

**Return stack.** The stack that holds return addresses, loop values and `catch` frames. See [Cells and stacks](language/02-cells-and-stacks.md#the-return-stack).

**RISC OS.** The operating system whose desktop ROSLIN rebuilds. See [Files and names](riscos/02-files-and-names.md).

**ROSLIN.** A desktop inspired by RISC OS, made of ordinary Linux programs, on which this Forth runs. See [README](README.md).

## S

**Search order.** The list of word lists that the interpreter looks through, in turn, to find a word by name. See [Compiling and word lists](library/11-compiling-and-word-lists.md#word-lists).

**Stack comment.** A comment of the form `( before -- after )` that gives a word's stack effect. See [Cells and stacks](language/02-cells-and-stacks.md#stack-notation).

**String.** A run of bytes in memory, given on the stack by its address and length. See [Strings and characters](library/05-strings-and-characters.md).

**String builder.** A managed buffer of fixed capacity that collects text and then turns it into a managed string. See [Managed strings and vectors](library/12-managed-data.md#string-builders).

**Structure.** A named layout of fields in data space, defined with `begin-structure` and `end-structure`. See [Defining words](language/05-defining-words.md#structures).

**Subroutine threading.** A way of building a Forth in which each compiled word is machine code that calls the words it uses as subroutines. Forth also copies small words into their callers. See [Interpreting and compiling](language/03-interpreting-and-compiling.md#how-definitions-are-compiled).

**SWI.** A software interrupt, a RISC OS system call with a name and a number. See [SWI calls](riscos/01-swi-calls.md).

**System variable.** A named string that RISC OS keeps for every program, such as `Forth$Dir`. See [System services](riscos/04-system-services.md#system-variables).

## T

**Task window.** A desktop window that runs a command-line program, such as `*Forth`. See [The Forth command](guide/02-the-forth-command.md).

**Throw code.** The number given to `throw`, which names an exception. See [Errors and exceptions](language/07-exceptions-and-errors.md#throw-codes).

## U

**User area.** The block of memory that holds the Forth's own variables, such as the base, and `pad`. See [Cells and stacks](language/02-cells-and-stacks.md#where-things-are-kept).

## V

**Value.** A word that returns a number which `to` can change. See [Defining words](language/05-defining-words.md#constants-and-values).

**Variable.** A word that returns the address of a cell of data space. See [Defining words](language/05-defining-words.md#variables).

**Vector.** A managed array of floats or of references, kept in a heap slot. See [Managed strings and vectors](library/12-managed-data.md#vectors).

**VDU codes.** The byte stream of RISC OS's text and graphics output, in which control codes are commands. See [Graphics and the game pane](riscos/05-graphics-and-the-game-pane.md#vdu-codes).

## W

**Wimp.** RISC OS's window manager. See [Desktop windows with Declaritive](riscos/03-declaritive-windows.md).

**Wimp task.** A program that the Wimp knows by name and sends events to. The Forth shell is one. See [Desktop windows with Declaritive](riscos/03-declaritive-windows.md#running-a-desktop-program).

**Word.** A named piece of Forth: a built-in operation or a definition. See [Lexical rules](language/01-lexical-rules.md#words-and-spaces).

**Word list.** A set of words in the dictionary, with a number by which it is known. See [Compiling and word lists](library/11-compiling-and-word-lists.md#word-lists).

## X

**X form.** The form of a SWI that returns an error instead of stopping the program. Forth on ROSLIN always calls SWIs in this form. See [SWI calls](riscos/01-swi-calls.md#how-a-call-works-on-roslin).

## Z

**Zero-terminated string.** A string ended by a byte of 0, the form SWIs use, made by `z"`. See [Strings and characters](library/05-strings-and-characters.md#zero-terminated-strings).
