# The debugger

The debugger stops the program at a line, before BASIC runs that line, so that you can see what the program has done so far.

## Breakpoints

Click in the margin at the left of a line. A red mark appears there to show a breakpoint, and the program will stop when it reaches that line. Click the mark again to remove it. **Debug**, **Breakpoint here** does the same for the caret's line. The status line reports each change.

Breakpoints move with their lines as you insert and delete lines above them, and you can set and remove them while the program runs.

## Running in the debugger

Press Ctrl-F5, or choose **Debug**, **Debug**. The program runs, and stops at the first line with a breakpoint. An arrow marks that line, and the caret moves to it. If there are no breakpoints, the program stops at the first line.

When nothing is running, F10, or **Debug**, **Step**, also starts the program and stops at its first line.

## The variables

While the program is stopped, a line under the line of help shows the variables of the `PROC` or `FN` it stopped in, or of the program's main part, with their current values in BASIC:

| You see | It means |
|---|---|
| `count% = 3` | An integer, or a real number |
| `name$ = "Cara"` | A string, in quotes |
| `total% = (not yet)` | The program has not set it yet |
| `(an array)` | An array. To see its elements, press Escape and print them at the prompt |

In a `PROC`, a `LOCAL` variable or a parameter shows the `PROC`'s own value, not the one outside it. The line is removed when the program continues.

## The calls

Above the variables, a line shows where the program is: the `PROC` or `FN` it stopped in, the line that called it, and the calls before that, with the innermost first.

| You see | It means |
|---|---|
| `In FNtwice, called at line 6; from PROCshow, called at line 2` | The program stopped in `FNtwice`, which `PROCshow` called at line 6, and the program called `PROCshow` at line 2 |
| `In the program, not in a PROC or FN` | The program stopped in its main part |

A call is removed from the line as soon as it returns, whether by `ENDPROC`, by `=`, or by an error.

## Watching a variable

Put the caret in a variable and choose **Debug**, **Watch the variable here**. The debugger then stops at the line after any line that changes it, and the status line reports what happened, for example `total% changed from 0 to 1 at line 3`. When the program creates the variable, that counts as a change from `(not yet)`. A watched variable is always shown first on the line of variables. Choose the entry again, with the caret in the variable, to stop watching it. Up to 16 variables can be watched.

## A breakpoint with a condition

Choose **Debug**, **Condition for the breakpoint here...** to give the caret's line a breakpoint that stops only when a condition is true. A condition is one variable, one of `=` `<>` `<` `>` `<=` `>=`, and a number, or a string in double quotes for a `$` variable, for example `i% = 3`, `x > 1.5` or `name$ = "Ada"`. A condition on a variable that the program has not yet created is never true. An empty condition makes the breakpoint stop every time. Clicking the mark in the margin removes the breakpoint and its condition.

## Setting a variable

While the program is stopped, **Debug**, **Set a variable...** changes a variable that the program has created. Type `total% = 100`, `x = 2.25` or `name$ = "Al"` and click **Set**. The line of variables shows the new value, and the program continues with it. An integer variable takes a whole number. A string can be made shorter, but not longer. An array cannot be set here.

## Going on

| Key | What it does |
|---|---|
| F10 | Runs one line, and stops at the next line BASIC reaches, whether inside a `PROC` or outside it |
| F11 | The same as F10 |
| F5 | Continues to the next breakpoint |
| Escape | Stops the program, as Escape does. The `>` prompt has its variables |

F11 is the same as F10 because BASIC cannot step over a line without running what it calls. A program's own `TRACE` still works while you debug.

## An example

Type this program into a new editor:

```basic
total% = 0
FOR i% = 1 TO 3
  total% = total% + i%
NEXT
PRINT total%
```

1. Click in the margin beside line 3. A red mark appears.
2. Press Ctrl-F5. The program stops at line 3, and the line of variables reads `total% = 0    i% = 1`.
3. Press F5. The program stops there again, with `total% = 1    i% = 2`.
4. Press F10. The program runs line 3 and stops at line 4, with `total% = 3    i% = 2`.
5. Click the mark to remove it, and press F5. The program runs to its end and prints `6`.

Now try the rest:

1. Put the caret in `total%` on line 3 and choose **Debug**, **Watch the variable here**.
2. Press Ctrl-F5. Because there are no breakpoints, the program stops at line 1. Press F5, and it stops at line 2 and reports `total% changed from (not yet) to 0 at line 1`.
3. Press F5 again. It stops at line 4 and reports `total% changed from 0 to 1 at line 3`.
4. Choose **Debug**, **Set a variable...**, type `total% = 100` and click **Set**. Choose the watch entry again with the caret in `total%`, to stop watching it, and press F5. The program prints `105`.
