# Differences

This Smalltalk is MACVM, a virtual machine in the line of Self and Strongtalk, written in Rust, with an adaptive compiler that turns frequently run methods into machine code. Its language is Smalltalk-80's, written in the bracketed file syntax that GNU Smalltalk also uses, and its library follows Squeak, Pharo and Strongtalk in its names. This appendix lists where it differs from those systems, and where `!Smalltalk` on ROSLIN differs from MACVM on macOS.

## The language

### Syntax

| Feature | In this Smalltalk |
|---|---|
| Class definitions | Only `Superclass subclass: Name [ ... ]`. Messages such as `subclass:instanceVariableNames:classVariableNames:package:` do not define classes |
| Class-side methods | `Name class >> selector [ ... ]` inside the class body. There is no `Name class [ ... ]` block |
| Class-side instance variables | None: use class variables |
| Class variables | `<classVars: A B>`, not `A := value.` in the class body |
| Method categories | No categories: `<category: ...>` is accepted and ignored |
| `thisContext` | Not available: it is an undeclared variable |
| `_` for assignment | Not available: `_` is a letter in names |
| Literal arrays | `#(foo bar)` contains the symbols `#foo` and `#bar`. `true`, `false` and `nil` are those values |
| Brace arrays | `{ a. b }` is supported |
| Scaled decimals | `3.14s2` is supported, but not inside a literal array |
| `1e3` | The integer 1000, as in Squeak. `1d3` and `1e-3` are `Double`s |
| Type annotations | Strongtalk's `<Type>` annotations are accepted and ignored |
| Top-level variables | In a file, an undeclared name with a capital letter that is assigned becomes a global. Any other undeclared name is an error |

### Semantics

| Feature | In this Smalltalk |
|---|---|
| Images | None: the world is compiled from source at each start, and your changes are kept in a database (see [your world](../guide/04-your-world.md)) |
| `new` | Does not send `initialize` |
| Changing a class's shape | Refused while the system runs. A change to one of your classes takes effect at the next start |
| Processes | One Smalltalk process. `fork` answers its block without running it, and there are no `Semaphore`, `Delay` or `Process` classes |
| `whileTrue:`, `whileFalse:`, `repeat` | Work only with literal blocks, because `BlockClosure` has no methods for them |
| Literal strings | Created once, when the method is compiled, so changing one changes it for later evaluations |
| Literal characters | Created when the method is compiled, so compare them with `=` |
| `printString` of an object | The class name alone, such as `Object`, not `an Object` |
| Strings | Bytes. UTF-8 text is handled with the `utf8` messages |
| Exceptions | `on:do:`, `ensure:`, `ifCurtailed:`, `signal`, `retry`, `return:`, `pass`, `outer` and `resume:` as ANSI defines them. There is no `ExceptionSet` (`Error, ZeroDivide`), no `signal:with:` and no `ex selector`, and `Error` is not resumable |
| `doesNotUnderstand:` | Signals `MessageNotUnderstood`, which is not resumable |
| `Dictionary at:` of a missing key | Signals a plain `Error`, not `KeyNotFound` |

### Arithmetic

| Expression | In this Smalltalk |
|---|---|
| `5 / 0` | Signals `ZeroDivide` |
| `5 // 0`, `5 \\ 0` | Signal an `Error` with the text `large division unimplemented`, not `ZeroDivide` |
| `5 // aLargeInteger`, `5 \\ aLargeInteger` | Signal the same `Error` |
| `5 \\ 2.5` | Signals an `Error` with the text `not implemented` |
| `1.0 / 0` | Answers an infinity |
| `2 raisedTo: 0.5` | Signals an `Error`: only integer powers |
| `-1 sqrt` | Signals an `Error`: there are no complex numbers |

## !Smalltalk and MACVM on macOS

Both load the same library, but `!Smalltalk` leaves out the files that only macOS can use: the Objective-C bridge, Accelerate, and the POSIX, socket and name lookup classes. The macOS application also has a sound engine and an Objective-C runtime, which the ROSLIN engine does not have.

| Feature | On macOS | In `!Smalltalk` on ROSLIN |
|---|---|---|
| The IDE | Workspace, browsers, debugger and documentation in Cocoa windows | Workspace, App editor, Browser, Inspector, Transcript and version windows in Declaritive windows |
| Windows for programs | AppSpec, realized with AppKit | AppSpec, realized with Declaritive by `DeclRealizer` |
| AppSpec panes | Drawn with `AppPixels` | Drawn with the `Box` slot primitives |
| Game pane | A Metal pane with sprites, a text plane, shaders, scanline palettes and sound | `!GamePane` has all of it but shaders and sound, on a palette screen of 256 colours. `!GraphTask` has rectangles, lines, points, discs, text and the palette |
| Sound and tunes | Played | Silent |
| Worker virtual machines | Available | Not available: `Worker spawn` fails |
| Objective-C bridge | Available | Not available: its classes are not in the world |
| Files and sockets | `PosixFile`, `Socket`, `Dns` and others | `Box query:` reads and writes files. The socket classes are not in the world |
| FFI | Any function `dlsym` finds | Only the functions in the engine's table |
| Accelerate | Apple's framework, through `NativeFloatArray`, `NativeMatrix` and `FftSetup` | The classes are not in the world. The engine's table has plain loops with the same names as the functions |
| Debugger, `halt` | A debugger stops at `halt` | No debugger: `halt` does nothing |
| Your changes | The application's own files | `<Choices$Write>.Smalltalk.Changes` |

## !Smalltalk on ROSLIN and on BOX

`!Smalltalk` on ROSLIN is BOX's build with ROSLIN's front end, `!Run`, `!Boot` and file type sprite, and ROSLIN's additions: `06_roslin.mst`, which makes `GamePane` draw in panes, the App editor, the Workspace's Run items, the pane runner `stpane`, the `-in` option, `Run in:` in a file, World as shipped, the demonstrations in `Demos`, and the example programs `Tally`, `Rosette` and `Bounce`. A program's file is of type &A71, or named with `.mst` or `.st`.
