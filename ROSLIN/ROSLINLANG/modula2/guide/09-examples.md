# The example programs

`!Modula2` provides example programs in its `Examples` directory. Each is a program module of type &A7B. Double-click one to run it in a task window, or open it in the IDE and press F5. The examples are written for both ROSLIN and BOX, so a few of them mention the BOX in their output.

## The programs

| Example | What it shows |
|---|---|
| `Hello` | Printing text and numbers with `STextIO` and `SWholeIO`. |
| `SWIs` | Calling SWIs by name, with registers in and out, and reading the error of an X form SWI. |
| `Machine` | The time and date, the operating system's version, memory, system variables and the screen mode, all read through SWIs. |
| `Files` | A text file written and read back with `SeqFile` and `TextIO`. |
| `Catalogue` | `OS_File` to save a file, read its information and load it, and `OS_GBPB` to list a directory. |
| `Guess` | A number guessing game. It reads whole numbers with `SWholeIO.ReadInt` and one key with `OS_Byte` 129. |
| `Figures` | A hierarchy of classes that draw themselves with `OS_Plot`. Run it in GraphTask. |
| `Bounce` | An animation, with text placed by VDU 31 and coloured by VDU 17. Run it in GraphTask. |
| `Life` | Conway's Game of Life in text, redrawn in place. |
| `Classes` | A class and a subclass, with a method overridden. |
| `Modules` | Its own module, `Queues`, in `def.Queues` and `mod.Queues`, with an opaque type and an exception that the program handles. |
| `Sets` | Enumerations and sets: union, intersection, difference, `IN`, `INCL` and `EXCL`. |
| `Exceptions` | `RAISE`, an `EXCEPT` part and a `FINALLY` part, and an exception that is not handled. |
| `Coroutines` | `NEWPROCESS` and `TRANSFER` from `SYSTEM`. |
| `Generators` | Two coroutines from `COROUTINES`, used as generators of primes and of Fibonacci numbers. |
| `Bench` | A small benchmark, timed with `OS_ReadMonotonicTime`. |
| `Greeter` | A desktop window from JSON through `Declaritive`: a field, a greeting and a clock. |
| `Calc` | A calculator form: two fields, a button for each operation and an answer. Real numbers are read and written with `RealStr`. |
| `ToDo` | A to-do list with a list box, buttons and a clock. |

## Running the graphical examples

`Figures` and `Bounce` draw with VDU codes. In a task window their drawing is not shown. Run them in GraphTask in one of these ways:

1. Open the example in the IDE, press F7 until the status shows `F5 runs it in: GraphTask`, and press F5.
2. Drag the example's file onto `!GraphTask`.

`Greeter`, `Calc` and `ToDo` open desktop windows. They run from a double-click like the others, but the task window stays empty while the window is open.

## The module example

`Modules` imports `Queues`, whose definition module is `Examples.def.Queues` (type &A7C) and whose implementation module is `Examples.mod.Queues` (type &A7B). This is the usual RISC OS layout for a program's own modules. [Source files and the search path](03-source-files.md) describes it.

## See also

- [A tutorial](08-tutorial.md)
- [Run targets and bundles](06-run-targets-and-bundles.md)
