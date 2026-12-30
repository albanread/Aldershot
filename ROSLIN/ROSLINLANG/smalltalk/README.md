# Smalltalk

Smalltalk is a language in which everything is an object and everything happens by sending messages. For example, `3 + 4` sends the message `+` to the object 3. Classes, blocks of code, `true` and `false`, and the classes' own definitions are objects too, and the whole system can be read and changed while it runs. ROSLIN's Smalltalk is `!Smalltalk`, a desktop application with a Workspace for trying code, a class Browser for reading and changing it, an App editor for small applications, an Inspector and a Transcript, and the `*Smalltalk` command for running programs as Wimp applications, in `!GraphTask` windows or in `!GamePane` windows.

## Where it comes from

The virtual machine is a Smalltalk virtual machine in the line of Self and Strongtalk, written in Rust. It interprets bytecode and compiles the most frequently run methods into native code for the processor, on both the 64-bit Arm and the x86-64 machines that ROSLIN runs on. Its library, the world, is about 23,000 lines of Smalltalk source in 94 files, which the engine compiles each time it starts. A layer links it to the desktop, and ROSLIN adds the panes and the run commands. [Differences](appendix/03-differences.md) describes how it differs from other Smalltalks.

## A first program

Type this in a Workspace, select all three lines, and press Ctrl-P:

```smalltalk
| squares |
squares := (1 to: 10) collect: [ :n | n * n ].
squares inject: 0 into: [ :sum :n | sum + n ]
```

The value, `385`, appears after them. The following program is saved as `Hello` with type &A71 and run by double-clicking it:

```smalltalk
Object subclass: Hello [
    Hello class >> start [
        Transcript showCr: 'Hello from Smalltalk on ROSLIN'.
        Transcript showCr: '2 raisedTo: 100 = ' , (2 raisedTo: 100) printString
    ]
]
```

## How this manual is arranged

The manual has five parts. Using Smalltalk describes the application and how to work with it. The language reference describes the language itself. The library reference describes the classes of MACVM's world, and says which of them MACVM has only on macOS. RISC OS and ROSLIN describes how Smalltalk reaches the desktop. The appendices gather messages, limits and tables. The [glossary](glossary.md) explains the terms.

### Using Smalltalk

- [The !Smalltalk application](guide/01-the-application.md): starting it, the icon bar menu, `*Smalltalk` and file types.
- [The Workspace, the Transcript and the Inspector](guide/02-the-workspace.md): running code, seeing results, and the App editor.
- [The Browser](guide/03-the-browser.md): reading and changing classes, versions, and your changes.
- [Your world](guide/04-your-world.md): what is kept, where, and how to go back to the world as shipped.
- [Running programs](guide/05-running-programs.md): `*Smalltalk`, the main class, arguments, and where a program runs.
- [A tutorial](guide/06-tutorial.md): a program built step by step.

### Language reference

- [Lexical structure](language/01-lexical-structure.md): comments, names, selectors and literals.
- [Expressions and statements](language/02-expressions.md): messages, precedence, cascades, variables and return.
- [Blocks and control](language/03-blocks-and-control.md): blocks, conditionals, loops and inlined messages.
- [Classes and methods](language/04-classes-and-methods.md): class definitions, reopening, pragmas and annotations.
- [Errors and exceptions](language/05-exceptions.md): signalling, handling and cleaning up.

### Library reference

- [Kernel classes](library/01-kernel.md): `Object`, `nil`, Booleans, classes, blocks, `Smalltalk` and `Transcript`.
- [Numbers and magnitudes](library/02-numbers.md): integers, `Double`, fractions, scaled decimals, points and random numbers.
- [Characters, strings and symbols](library/03-characters-and-strings.md).
- [Collections](library/04-collections.md): arrays, ordered and sorted collections, intervals, sets, bags and dictionaries.
- [Streams](library/05-streams.md): reading and writing sequences.
- [Date and time](library/06-date-and-time.md).
- [Exception classes](library/07-exceptions.md).
- [Tests and reflection](library/08-sunit-and-reflection.md): SUnit and `ClassMirror`.
- [AppSpec](library/09-appspec.md): windows described as data.
- [POSIX, files and sockets](library/10-posix-files-and-sockets.md): MACVM's classes on macOS.
- [Vectors and numeric arrays](library/11-vectors-and-numeric-arrays.md).
- [Workers](library/12-workers.md).
- [Game classes](library/13-game-classes.md): frames, sprites, text pages and sound.
- [Text editing model](library/14-text-editing-model.md): ropes and buffers.
- [Demonstrations, benchmarks and macOS classes](library/15-demos-benchmarks-and-mac-classes.md).

### RISC OS and ROSLIN

- [The engine and the front end](riscos/01-engine-and-front-end.md): how `!Smalltalk` is built, its line protocol and the `Box` class.
- [Windows on ROSLIN](riscos/02-windows.md): AppSpec on Declaritive, events and panes.
- [GamePane and GraphTask](riscos/03-gamepane-and-graphtask.md): drawing and games in panes.
- [Files, paths and system variables](riscos/04-files-and-paths.md).
- [The IDE's classes](riscos/05-ide-classes.md).

### Appendices

- [Error messages](appendix/01-error-messages.md).
- [Limits](appendix/02-limits.md).
- [Differences](appendix/03-differences.md): from other Smalltalks, and from MACVM on macOS.
- [Syntax summary](appendix/04-syntax-summary.md).
- [Primitives](appendix/05-primitives.md).
