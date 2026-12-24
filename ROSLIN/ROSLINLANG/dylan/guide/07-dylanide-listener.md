# !DylanIDE: the listener

The listener runs the project's program and keeps it loaded. You type an expression and press Return, and it is evaluated in the program, with its classes, functions and variables.

![The listener, after Restart and replay](../pictures/listener.jpg)

F6 opens it. The program is compiled when the first expression needs it.

- The program's output appears after the expression, followed by its value, which is given a name: `$r1`, `$r2` and so on. Use the name in later expressions.
- `let x = 3` by itself creates a variable that persists.
- A `define` form adds to the program, or changes it. It is not written to a file.
- Up and Down step through the earlier entries.

`main()` runs the program from its start. It is not run until you ask for it.

| Button | |
|---|---|
| Inspect | Shows the contents of the last value |
| Stop | Ends what is running. `cleanup` clauses are run |
| Restart | Starts again from the files. What was compiled and not saved is lost |
| Restart and replay | Does the same, and then evaluates again what you had typed, in order, as far as the first entry that now fails. Anything an entry did outside the program, such as writing a file, is done again |

## Changing a program while it runs

Compile a definition (F8 in its window), and the next call uses it. This is the quickest way to get something right: evaluate a call, change the function, press F8, go back to the listener, and press Up and Return.

This also works while a desktop program's windows are open. Evaluate `main()`, and continue typing expressions and compiling definitions. The windows use the new definitions from the next event onwards. The program must use `run-desktop()`, as those in [Windows](../riscos/02-windows.md) do. Any other program responds only when what it is doing has finished.

## The inspector

Inspect shows the contents of an object. These are the slots, if the program defines its class, or the elements of a collection, fifty at a time.

![The slot side of a square](../pictures/inspector.jpg)

Double-click a part to inspect it, and use Back to return. To change a slot, click it, type an expression below, and press Return. The program has the new value immediately. Refresh reads the object again. No part of the program is run to show a slot.

## When an error stops the program

An unhandled error ends the entry that was typed, and its message is shown in red. With Stop at errors on, the program is instead held where it is, and a window opens:

![The program held in the method area, by the error "no area: 3"](../pictures/debugger.jpg)

The window shows the error, and the calls that were in progress, starting with the one in which it happened. Click a call to see its source, and double-click it to change it. The listener and the inspector continue to work meanwhile. Abort, or closing the window, ends the evaluation in which the error happened.

The values of a function's variables are not shown, and there are no breakpoints. `format-out` is still the way to see them.
