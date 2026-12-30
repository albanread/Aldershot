# Help while you type

## The line of help

The line under the program shows the syntax of the keyword at the caret and what it does, taken from the BBC BASIC manual. The part you are typing is in bold. For example, with the caret after `DRAW 100,` the line reads `DRAW x, y`, with `y` in bold. Inside a function's brackets, such as `LEFT$(`, the line describes that function. On a `PROC` or `FN` of your program, it shows the parameters of its `DEF`.

F1, or **Help on word**, opens the keyword's page of the manual in `!Books`. **BBC BASIC manual** opens the manual at its start. If `!Books` cannot be found, the status line reports it.

## Completion

After two letters of a word, the editor offers possible completions in a list under the caret:

- BBC BASIC's keywords, in capitals, whatever case you type, so `rep` offers `REPEAT`;
- your program's `PROC`s and `FN`s, with their parameters;
- the variables your program uses;
- after `SYS "`, the names of SWIs, from ROSLIN's API database.

Up and Down choose an entry in the list, and Return inserts it. When a `PROC` or `FN` is inserted from the list, the caret is placed between its brackets, ready for its arguments. To ignore the list, carry on typing, or press Escape. Nothing is offered inside a string.

## Keywords in full

BASIC lets you abbreviate a keyword with a dot, for example `P.` for `PRINT` and `REP.` for `REPEAT`. When the caret leaves a line, the editor expands the line's abbreviated keywords, as `LIST` would show them. Undo reverses this. Strings, comments and `DATA` are not changed.

## Notes

Half a second after you stop typing, the editor reads the program as BASIC will, and shows notes under lines that look wrong:

| Note | What it means |
|---|---|
| A `FOR` with no `NEXT` | Also `REPEAT` with no `UNTIL`, `WHILE` with no `ENDWHILE`, `CASE` with no `ENDCASE`, and an `IF ... THEN` over several lines with no `ENDIF`. A closer with no opener is noted too |
| A line that is too long | BASIC cannot take it. Split it into two |
| A string not closed | The line has an odd number of `"` |
| `PROCname is not defined in this program` | There is no `DEF PROCname`. The note is not shown when the program loads a library, which may define it |
| The wrong number of arguments | A `PROC` or `FN` is called with more or fewer than its `DEF` has |
| A keyword in small letters | `print` at the start of a statement is a variable to BASIC, not `PRINT` |
| A variable used only once | Often a mistyped name, such as `totl%` for `total%`. The note is not shown on `DEF` and `LOCAL` lines |
| A keyword at the start of a name | `PRINTER = 1` is `PRINT ER = 1` to BASIC, which finds keywords inside names |

Notes are only advice. BASIC may know better when it runs, and a program with notes still runs unchanged.

## Finding your way

- **Procedures** in the menu lists the program's `PROC`s and `FN`s. Choose one to move to its `DEF`.
- Holding Ctrl and clicking a `PROC` or `FN` name in the program moves to its `DEF`.
- Ctrl-F finds text, Ctrl-G finds it again, and Ctrl-J moves to a line. In a program that shows its numbers, Ctrl-J takes BASIC's number.

## Renumber

**Renumber** is for a program that shows its numbers. It renumbers the lines from 10, in tens, and changes every `GOTO`, `GOSUB`, `RESTORE` and `RESUME` to match. A line that refers to a missing line is left unchanged, and the editor reports which. Undo reverses the renumbering. In a program whose numbers are hidden, there is nothing to renumber, and the status line reports this.
