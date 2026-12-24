# Variables

A variable is a name that holds a value. This chapter describes the kinds of variable, how they are made and assigned, the resident integer variables, and the statements `LET`, `SWAP` and `CLEAR`. Arrays are described in [arrays](04-arrays.md), and the variables of procedures and functions in [procedures and functions](07-procedures-and-functions.md).

## Kinds of variable

The last character of a variable's name determines its kind:

| Name | Kind | Holds | Example |
|---|---|---|---|
| ends in `%` | Integer | A 32-bit whole number | `count%`, `X%` |
| ends in `$` | String | 0 to 255 bytes | `name$`, `line$` |
| neither | Real | A 64-bit floating-point number | `x`, `total`, `rate2` |

The same name with different endings names different variables, so `a`, `a%` and `a$` are three separate variables. An array with the same name as a variable is also separate from it, so `a` and `a(3)` do not share storage.

[Program text](01-program-text.md#names) gives the rules for the characters of a name. Remember that a name must not start with a keyword such as `TO` or `PRINT`.

## Making a variable

A variable is created the first time a value is stored in it. Reading a variable that has never been assigned a value raises error 26, `Unknown or missing variable`.

```basic
PRINT total       : REM error 26 if total has not been set
total = 0
PRINT total       : REM prints 0
```

These statements also create the variables they name: `INPUT`, `READ`, `FOR`, `DIM`, `LOCAL`, `MOUSE`, `SYS ... TO` and the parameters of a procedure or function. A variable lasts until `CLEAR`, `RUN`, `NEW`, `LOAD` or `CHAIN` removes it.

BASIC finds a variable by searching for its name. Variables whose names start with different letters are kept in different lists, so a program with many variables runs faster when their names do not all start with the same letter.

## The resident integer variables

The 27 integer variables `@%` and `A%` to `Z%` are called resident integers. They are always present, so reading one never raises an error, and their values survive `RUN`, `CLEAR`, `NEW`, `LOAD` and `CHAIN`. A program can use them to pass values to a program that it chains to.

They are also faster than other variables, because BASIC does not have to search for them.

- `A%` to `H%` supply the values of the processor registers R0 to R7 when a program calls machine code with `CALL` or `USR`. [System statements](../library/12-system.md#call) describes this.
- `@%` sets the format in which `PRINT` and `STR$` show numbers. [Text output](../library/04-text-output.md#-format) describes it.
- `O%`, `P%` and `L%` are used by the inline assembler. [The inline assembler](11-inline-assembler.md) describes them.

Only capital letters are resident, so `a%` is an ordinary variable.

## Assignment

### LET

```basic
[LET] variable = expression
variable += expression
variable -= expression
```

The assignment statement stores the value of the expression in the variable. The keyword `LET` is optional, and BASIC programs usually omit it.

| Form | Effect |
|---|---|
| `v = e` | Stores `e` in `v` |
| `v += e` | Adds `e` to `v`, or joins the string `e` to the end of the string `v` |
| `v -= e` | Subtracts `e` from `v` |

The variable may be a simple variable, an array element, an indirection such as `!addr%` or `$buf%`, or a pseudo-variable such as `TIME` or `PTR#f%`. A whole array can be assigned too, as [arrays](04-arrays.md#whole-array-operations) describes. There are no `*=` or `/=` forms.

The value is converted to the variable's kind as [values and types](02-values-and-types.md#conversions) describes. For example, a real stored in an integer variable is truncated towards zero. A string stored in a numeric variable, or a number stored in a string variable, raises error 6.

`LET` cannot be used with a pseudo-variable, so `LET TIME=0` raises a syntax error, although `TIME=0` works.

```basic
LET a = 1
b% = a * 2.7      : REM b% is 2
name$ = "Ada"
name$ += " Lovelace"
count% += 1
```

Errors:

| Error | Cause |
|---|---|
| 4, `Mistake` | A statement that starts with a name that is not followed by `=` |
| 6, `Type mismatch: number needed` | A string stored in a numeric variable |
| 6, `Type mismatch: string needed` | A number stored in a string variable |
| 55, `Invalid arithmetic operation` | A real outside the integer range stored in an integer variable |

See also: [SWAP](#swap), [DIM](04-arrays.md#dim).

### SWAP

```basic
SWAP a, b
SWAP a(), b()
```

`SWAP` exchanges the values of two variables, two array elements, two indirections, or two whole arrays.

- Two numeric variables may be of different kinds. The values are converted as they are exchanged, so swapping a real with an integer truncates the real.
- Two strings exchange their contents.
- Two whole arrays exchange their names, so after the swap each name refers to the other's elements and dimensions. The arrays must be of the same type: both real, both integer or both string.

```basic
x = 1 : y = 2
SWAP x, y
PRINT x, y        : REM prints 2 and 1
```

Errors:

| Error | Cause |
|---|---|
| 6, `Type mismatch` | A string with a number |
| 6, `Can't SWAP arrays of different types` | Two arrays of different types |

See also: [LET](#let).

### CLEAR

```basic
CLEAR
```

`CLEAR` forgets every variable, array, procedure and function name that BASIC has found, and every memory block made by `DIM`. The resident integers keep their values. It also empties BASIC's stack of loops and calls, resets the `DATA` pointer to the start of the program, and restores `LOMEM` to its original value.

`RUN` does the same as `CLEAR` before it runs the program.

Use `CLEAR` at the prompt to start afresh without removing the program. In a program, `CLEAR` inside a procedure or a loop leaves BASIC with no record of the call or the loop, so the `ENDPROC` or `NEXT` that follows raises an error.

```basic
>x = 5
>CLEAR
>PRINT x
Unknown or missing variable
```

See also: [RUN](../library/01-program-commands.md#run), [LOMEM](10-memory-and-indirection.md#lomem).

## Pseudo-variables

A pseudo-variable looks like a variable but reads or sets something outside the program's own variables. Each can be read in an expression and assigned with `=`.

| Pseudo-variable | What it holds | Described in |
|---|---|---|
| `TIME` | The time in centiseconds | [System statements](../library/12-system.md#time) |
| `TIME$` | The date and time as a string | [System statements](../library/12-system.md#time-1) |
| `PAGE` | The address of the program | [Memory](10-memory-and-indirection.md#page) |
| `LOMEM` | The address where variables start | [Memory](10-memory-and-indirection.md#lomem) |
| `HIMEM` | The top of BASIC's memory | [Memory](10-memory-and-indirection.md#himem) |
| `PTR#` | A file's position | [Files](../library/07-files.md#ptr) |
| `EXT#` | A file's length | [Files](../library/07-files.md#ext) |

`TOP` and `END` can be read but are set only indirectly. `END=` changes the amount of memory BASIC has, as [memory](10-memory-and-indirection.md#end) describes.

## Scope

Every variable is global unless a procedure or function makes it local. A variable made local with `LOCAL`, or as a parameter, has its outer value saved until the routine ends, and any routine called meanwhile sees the local value. [Procedures and functions](07-procedures-and-functions.md#scope) describes this rule, which is called dynamic scope.

## See also

- [Arrays](04-arrays.md), for variables with subscripts.
- [Values and types](02-values-and-types.md), for the kinds of value.
- [Memory and indirection](10-memory-and-indirection.md), for reading and writing memory directly.
