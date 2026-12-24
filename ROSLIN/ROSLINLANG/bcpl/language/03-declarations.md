# Declarations

A declaration gives a name a meaning: a local variable, a constant, a global variable or a procedure. This chapter covers the declarations for data. [Procedures and programs](06-procedures-and-programs.md) covers functions and routines, and [modules and GET](11-modules-and-get.md) covers `GET`.

## Where declarations go

A program is a sequence of top-level declarations. At the top level the compiler accepts `LET` and `FLET` (for procedures), `MANIFEST`, `GLOBAL`, `STATIC`, `GET` and `CLASS`. Anything else at the top level is reported as ``expected declaration, got `...` ``. Semicolons between top-level declarations are allowed and ignored.

Inside a block, a `LET` or `FLET` declaration may appear anywhere among the statements. The name is visible from the declaration to the end of the block.

## LET

### LET

```bcpl
LET name = expression
LET name1, name2, ... = expression1, expression2, ...
LET name AS Type = expression
LET name1, name2 = pack
```

Inside a block, `LET` declares local variables and gives each its first value. Each variable is one word on the procedure's stack.

| Form | Meaning |
|---|---|
| `LET x = e` | One variable, set to `e`. |
| `LET a, b, c = e1, e2, e3` | Several variables. The numbers of names and values must match, or the compiler reports ``LET binding has N names but M expressions``. The values are evaluated and stored one at a time, from left to right. |
| `LET x AS FLOAT = e` | A variable with an explicit hint. See [AS annotations](02-values-and-types.md#as-annotations). |
| `LET a, b = p` | Several names and one value. The value is a [pack](10-packs.md), and each name receives one lane, in order. |

The last form needs care, because `LET a, b = 0` does not set both variables to 0 by the usual rule but unpacks the lanes of 0, which happen to be 0 too. Write `LET a, b = 0, 0` to make the meaning plain.

A variable's first value may be `?`, the null word, when it has no meaningful value yet.

```bcpl
LET START() BE $(
    LET count, total = 0, 0
    LET name = "BCPL"
    LET buffer = VEC 9
    LET next = ?
    count := LEN(name)
    WRITEF("%s has %d letters*N", name, count)
$)
```

At the top level, `LET` with a parameter list declares a procedure. A top-level `LET` without a parameter list declares no storage, so a procedure that uses the name fails with the error `no such routine` when the program is linked. Use `GLOBAL` for a variable that several procedures share.

#### Errors

- ``LET binding has N names but M expressions``: the counts differ, and M is not 1.
- ``expected `=` or `BE` after parameter list, got `...` ``: a procedure declaration without a body.

#### See also

[FLET](#flet), [GLOBAL](#global), [procedures and programs](06-procedures-and-programs.md)

## FLET

### FLET

```bcpl
FLET name = expression
FLET name1, name2 = expression1, expression2
```

`FLET` is `LET` for floating-point variables. It marks each variable as a float even when its first value looks like an integer, so `FLET x = 0` makes `x` the float 0.0 for the compiler's purposes. Use it for every variable that holds a float.

```bcpl
LET START() BE $(
    FLET x = 1.0
    FOR i = 1 TO 10 DO x := x *. 1.5
    FWRITE(x); NEWLINE()
$)
```

At the top level, `FLET` with a parameter list declares a procedure, exactly as `LET` does.

#### See also

[LET](#let), [values and types](02-values-and-types.md#floating-point-numbers)

## MANIFEST

### MANIFEST

```bcpl
MANIFEST $( name = constant; name = constant ... $)
```

`MANIFEST` names constants. Wherever the name appears, the compiler substitutes its value, so a manifest constant uses no storage and can be used where a constant is required, as the size of a `VEC` and as a `CASE` label.

- The bindings are separated by semicolons or by new lines. The brackets may be `$( $)` or `{ }`.
- A binding may also be written in the classic form `name : constant`, which means the same as `name = constant`.
- Each value must be an integer constant, written in decimal, octal or hexadecimal, optionally with a minus sign, or `TRUE` or `FALSE`. Put a space between a minus sign and `#`, as in `- #XFF`, because `-#` is an operator.
- A value that is an expression, such as `1 + 2`, a character constant or another manifest name, is not substituted. The name then refers to nothing, and using it causes the error `no such routine: name` when the program is linked.

```bcpl
MANIFEST $(
    width = 80
    height = 25
    escape = 27
    nothing = -1
    mask = #XFF
$)

LET START() BE $(
    LET line = VEC width
    WRITEF("%d by %d*N", width, height)
$)
```

`MANIFEST` may also appear inside a block. Its names are known from that point on.

The compiler also defines these manifest constants itself. A program may redefine them.

| Name | Value | Name | Value |
|---|---|---|---|
| `TYPE_INT` | 1 | `TYPE_LIST` | 4 |
| `TYPE_FLOAT` | 2 | `TYPE_OBJECT` | 5 |
| `TYPE_STRING` | 3 | `TYPE_PAIR` | 6 |

The names `NSRect_x`, `NSRect_y`, `NSRect_width`, `NSRect_height`, `NSPoint_x`, `NSPoint_y`, `NSSize_width`, `NSSize_height`, `NSRange_location` and `NSRange_length` are also defined, with the values 0 to 3, 0, 1, 0, 1, 0 and 1. They belong to the macOS version of the compiler and have no use on ROSLIN.

#### Errors

- ``expected `=` after `name`, got `...` ``: a binding without a value.
- ``unterminated block — expected `$)` ``: the list has no closing bracket.

#### See also

[VEC](07-vectors-and-memory.md#vec), [SWITCHON](05-statements.md#switchon)

## GLOBAL

### GLOBAL

```bcpl
GLOBAL name = constant
GLOBAL $( name = constant; name = constant ... $)
```

`GLOBAL` declares variables that every procedure in the program can read and assign, and that keep their values for the whole run. Each global is one word.

- A global's first value comes from its declaration when that is an integer constant, written in decimal, octal or hexadecimal, optionally with a minus sign, or `TRUE` or `FALSE`. Put a space between a minus sign and `#`, as in `- #XFF`, because `-#` is an operator. Any other value, such as `1 + 2`, a character constant, a float, a string or a manifest name, leaves the global at 0. Assign such values in `START`.
- The value is required, so `GLOBAL name` alone is an error.
- Global names live in one space shared by the program and the library modules it uses, so choose names that do not clash with a module's globals. The `declaritive` module, for example, uses names that start `dk_`.

```bcpl
GLOBAL $(
    score = 0
    lives = 3
    best = -1
    playing = TRUE
$)

LET lose() BE lives := lives - 1

LET START() BE $(
    lose()
    WRITEF("score %d, lives %d*N", score, lives)
$)
```

Classic BCPL fixed each global to a numbered slot with `name : number`. This compiler has no global vector. The slot form produces an error that suggests `name = expr` instead.

#### Errors

- ``expected `=` after `name`, got `...` ``: a global without a value.
- `` `name: K` slot-pinning is the classic GLOBALS form; ... Use `name = expr` instead. ``: a binding written in the classic slot form `name : number`.

#### See also

[GLOBALS](#globals), [LET](#let)

### GLOBALS

```bcpl
GLOBALS $( ... $)
```

`GLOBALS` is reserved for classic BCPL's global vector, which this compiler does not have. Any use produces an error that begins `GLOBALS (the classic slot-pinning global-vector form) is not supported in NewBCPL` and suggests `GLOBAL`.

## STATIC

### STATIC

```bcpl
STATIC name
STATIC $( name = expression; ... $)
```

`STATIC` is accepted by the parser, in both forms, but the compiler allocates no storage for a static. A procedure that uses a static's name fails with `no such routine: name` when the program is linked. Use `GLOBAL` instead.

### FSTATIC

`FSTATIC` is a reserved word with no declaration form. Using it as a declaration is reported as ``expected declaration, got `FSTATIC` ``.

## Scope

- A local variable is known from its declaration to the end of the block that contains it. An inner block may declare the same name again, and the inner declaration hides the outer one until the inner block ends.
- A `FOR` loop's control variable is known only inside the loop.
- Parameters are known in the whole body of their procedure.
- Procedures, globals and manifest constants are known everywhere in the program, before and after their declarations.
- A name that is none of these is taken to be a procedure. If no such procedure exists, the link step reports `no such routine: name`.

```bcpl
LET START() BE $(
    LET x = 1
    $(
        LET x = 2          // hides the outer x
        WRITEF("inner %d*N", x)
    $)
    WRITEF("outer %d*N", x)
$)
```

## See also

- [Values and types](02-values-and-types.md)
- [Statements](05-statements.md)
- [Procedures and programs](06-procedures-and-programs.md)
