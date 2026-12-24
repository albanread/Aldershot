# DATA, READ and RESTORE

`DATA` statements hold constant values inside the program. `READ` reads them, one at a time, into variables. `RESTORE` restarts the reading. They are a compact way to write tables of values into a program.

## How the data is gathered

Before the program runs, the compiler collects the values of every `DATA` statement into one list, in the order they appear in the program. A **data pointer** marks the next value to read. It starts at the first value.

`DATA` statements are not run, and the program continues past them wherever they are.

## The statements

Three statements work together: `DATA` holds the values, `READ` reads them in order, and `RESTORE` chooses where reading starts.

### DATA

```
DATA value [, value ...]
```

Each value is a number, a negative number, a string in double quotes, or a single word.

```fasterbasic
DATA 10, 20, -30
DATA 1.5, 2.5e3
DATA "red", "green", blue
```

A word without quotes, such as `blue` above, is read as the text of the word.

See also: [READ](#read).

### READ

```
READ variable [, variable ...]
```

`READ` reads the next value into each variable, and advances the data pointer. The value is converted to the variable's type:

| Variable | The value is read as |
|---|---|
| A string variable | Its text |
| An integer variable | An integer, from the digits at the start of the text |
| A floating-point variable | A number |

```fasterbasic
DATA "Mercury", 0.39, "Venus", 0.72, "Earth", 1.0
FOR i = 1 TO 3
    READ planet$, au
    PRINT planet$; " is "; au; " AU from the Sun"
NEXT i
```

Reading past the last value stops the program with `Runtime error: OUT OF DATA`.

`READ` accepts plain variables. To fill an array, read into a variable and assign the element.

See also: [RESTORE](#restore).

### RESTORE

```
RESTORE
RESTORE label
RESTORE line_number
```

`RESTORE` moves the data pointer back to the first value, so the values can be read again. With a label or a line number, it moves the pointer to the first value at or after that place in the program.

```fasterbasic
DATA 1, 2, 3
READ a, b
RESTORE
READ c
PRINT a; b; c               ' prints 121
```

See also: [DATA](#data), [READ](#read), [labels](01-lexical-structure.md#labels).

## See also

- [Types and variables](02-types-and-variables.md)
- [Control flow](04-control-flow.md)
