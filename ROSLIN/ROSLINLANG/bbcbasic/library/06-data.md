# Data statements

`DATA` statements hold values inside the program text, and `READ` reads them in turn. They suit tables of values that a program needs at the start, such as names, scores, coordinates or music. This chapter describes `DATA`, `READ`, `RESTORE`, and the pair `LOCAL DATA` and `RESTORE DATA`, which let a procedure read its own data without disturbing its caller's.

## The DATA pointer

BASIC keeps a pointer to the next item that `READ` will take. When a program starts, the pointer is at the first item of the first `DATA` statement. Each `READ` takes items from the pointer onwards and moves it on. When a `DATA` statement is used up, the pointer moves to the next `DATA` statement in the program, in line order, wherever it is.

## The statements

### DATA

```basic
DATA item [, item ...]
```

`DATA` holds a list of items, separated by commas, for `READ` to take. When the program reaches a `DATA` statement, it skips it.

- `DATA` must be the first statement on its line, otherwise `READ` does not find it. Spaces before it are allowed.
- The items run to the end of the line, so a colon is part of an item.
- The text of the items is not tokenised. A string item may be written with or without quotation marks. Without them, spaces at its start are skipped, and it runs to the next comma or the end of the line. With them, it may contain commas and leading spaces.
- A numeric item is read as an expression, but because the text is not tokenised it may not contain keywords. For example, `2*3` reads as 6, but `PI` reads as a variable called `PI`.

```basic
100 DATA Ann, 71, Bob, 64
110 DATA "Smith, J.", 3.5, &FF
```

See also: [READ](#read), [RESTORE](#restore).

### READ

```basic
READ variable [, variable ...]
```

`READ` takes the next item for each variable, from the `DATA` pointer, and moves the pointer on. A numeric variable takes the item's value as a number. A string variable takes its text. The variables may be array elements or indirections.

```basic
DIM name$(3), score%(3)
FOR i% = 0 TO 3
  READ name$(i%), score%(i%)
NEXT
DATA Ann, 71, Bob, 64, Cara, 88, Dev, 59
```

A common way to mark the end of a list is a final item that cannot be a real value:

```basic
REPEAT
  READ word$
  IF word$ <> "END" THEN PRINT word$
UNTIL word$ = "END"
DATA apple, pear, plum, END
```

An error in a numeric item is reported at the line of the `READ`, not of the `DATA`.

Errors:

| Error | Cause |
|---|---|
| 42, `Out of data` | There are no more items |
| 26, `Unknown or missing variable` | A numeric item that names something with no value |
| 6, `Type mismatch` | An item that cannot be read as the variable's kind |

See also: [DATA](#data), [RESTORE](#restore).

### RESTORE

```basic
RESTORE
RESTORE line
RESTORE +offset
```

`RESTORE` moves the `DATA` pointer, so that `READ` takes items again.

| Form | Moves the pointer to |
|---|---|
| `RESTORE` | The first `DATA` statement of the program |
| `RESTORE line` | The first `DATA` statement at or after the given line |
| `RESTORE +offset` | The first `DATA` statement at or after the line that is `offset` lines after the `RESTORE` statement's own line |

The `+` form needs no line number, so it suits programs written without line numbers, and libraries. `RESTORE +1` starts from the line after the `RESTORE`.

```basic
DIM r%(2), g%(2), b%(2)
PROCload_colours
END

DEF PROCload_colours
LOCAL i%
RESTORE +1
DATA 255,0,0, 0,255,0, 0,0,255
FOR i% = 0 TO 2 : READ r%(i%), g%(i%), b%(i%) : NEXT
ENDPROC
```

`RESTORE ERROR` and `RESTORE DATA` are different statements, described in [errors](../language/09-errors.md#restore-error) and below.

Errors: 41, `No such line`, when the line does not exist.

See also: [LOCAL DATA](#local-data).

### LOCAL DATA

```basic
LOCAL DATA
```

`LOCAL DATA` saves the `DATA` pointer on BASIC's stack, so that `RESTORE DATA` can restore it. A procedure that reads its own data can save the caller's position, read its data, and restore the position before it returns.

The pointer is also restored when the procedure or function that ran `LOCAL DATA` ends.

```basic
DEF PROCtitles
LOCAL DATA
RESTORE +1
DATA "One", "Two", "Three"
READ a$, b$, c$
PRINT a$, b$, c$
RESTORE DATA
ENDPROC
```

In a routine, `LOCAL` statements must come before `LOCAL DATA`.

See also: [RESTORE DATA](#restore-data).

### RESTORE DATA

```basic
RESTORE DATA
```

`RESTORE DATA` restores the `DATA` pointer that the last `LOCAL DATA` saved. The `LOCAL DATA` must be the most recent entry on BASIC's stack.

Errors: 42, `DATA pointer not found on stack for RESTORE DATA`, when there is no such entry.

See also: [LOCAL DATA](#local-data).

## See also

- [Keyboard input](05-keyboard-input.md), for reading values typed at run time.
- [Files](07-files.md), for reading values from files.
- [Arrays](../language/04-arrays.md#lists-of-values), for filling an array from a list of values in one statement.
