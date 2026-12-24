# Procedures and programs

BCPL has two kinds of procedure. A function computes a value from an expression. A routine carries out a statement. Both are declared with `LET` at the top level of a program. This chapter describes both, the `START` routine, recursion, and how a whole program is assembled.

## Functions

### Function declaration

```bcpl
LET name(parameter, ...) = expression
LET name() = expression
```

A function's body is an expression, and its value is the function's result. For a body with statements, use `VALOF`:

```bcpl
LET cube(x) = x * x * x

LET gcd(a, b) = VALOF $(
    UNTIL b = 0 DO $( LET t = b; b := a REM b; a := t $)
    RESULTIS a
$)
```

The compiler infers the kind of the result from the body, so a function whose body is a float expression returns a float.

## Routines

### Routine declaration

```bcpl
LET name(parameter, ...) BE statement
LET name() BE statement
```

### BE

`BE` introduces a routine's body, which is a statement, usually a block. A routine returns when its body ends, or at a `RETURN`. When a routine is called in an expression its value is 0.

```bcpl
LET line(n) BE $(
    FOR i = 1 TO n DO WRCH('-')
    NEWLINE()
$)
```

## Parameters

- Parameters are local variables of the procedure, set to the arguments of the call. Each is one word.
- Arguments are passed by value, so assigning to a parameter does not change the caller's variable. A vector, string or list is passed as its address, so the procedure can change the elements the caller sees.
- A parameter may carry an [`AS` annotation](02-values-and-types.md#as-annotations). A parameter that receives a float must be annotated `AS FLOAT`, so that the procedure treats it as a float.
- A call must pass exactly as many arguments as the procedure has parameters.

```bcpl
LET scale(v, n, factor AS FLOAT) BE
    FOR i = 0 TO n - 1 DO v.%i := v.%i *. factor
```

The parameter list may be followed by `AS Type`, as in `LET f(x) AS FLOAT = ...`. The compiler reads that form and ignores it for ordinary procedures.

## START

### START

```bcpl
LET START() BE statement
LET START() = expression
```

Every program has a procedure named `START`, and the program begins by calling it with no arguments. When `START` returns, the program ends.

- A routine `START` ends with exit status 0.
- A function `START` returns its value as the exit status, ANDed with 255.
- A program without `START` compiles but cannot run, and `*BCPL` reports `the program has no START`.

`START` may appear anywhere in the file, before or after the procedures it calls.

## Recursion

A procedure may call itself, directly or through other procedures. Each call has its own parameters and local variables.

```bcpl
LET fib(n) = n < 2 -> n, fib(n - 1) + fib(n - 2)
```

## The AND chain

### AND chain

```bcpl
LET f(params) = expression
AND g(params) BE statement
AND h(params) = expression
```

A `LET` that declares a procedure may continue with `AND` and further procedure declarations. Classic BCPL needed this form for procedures that call each other. In this compiler every procedure is known throughout the program anyway, so the chain is a matter of style. Each part of the chain may be a function or a routine.

```bcpl
LET even(n) = n = 0 -> TRUE, odd(n - 1)
AND odd(n) = n = 0 -> FALSE, even(n - 1)

LET START() BE WRITEF("%d %d*N", even(10), odd(7))
```

Only procedures can be chained with `AND`. A list of variables is declared with commas instead: `LET a, b = 1, 2`.

#### Errors

``expected `=` or `BE` after `AND name(params)`, got `...` ``.

## Rules for procedures

- Procedures are declared only at the top level. A `LET` with a parameter list inside a block is read and then ignored, and calls of it fail with `no such routine`.
- A procedure is called by its name. A procedure's name is not a value that can be stored in a variable and called later, and a call through a variable fails with `no such routine: __newbcpl_indirect`.
- Every procedure is known throughout the program, so the order of declarations does not matter.
- Do not give a procedure the name of a built-in routine, such as `WRITES` or `writes`, or of a library module's routine.
- A name that is called but is not declared anywhere causes the error `no such routine: name` when the program is linked. All the missing names are listed together.

## The structure of a program

A program is one source file. It may include other files with `GET`, and it may use library modules from the application's `lib` directory. The compiler combines these into one program.

```mermaid
flowchart TD
    main["The program's file"] --> get["Files included by GET"]
    main --> mods["Library modules named in the text"]
    mods --> more["Modules those modules name"]
    get --> one["One program, linked"]
    main --> one
    mods --> one
    more --> one
    one --> start["START is called"]
```

A typical layout is:

```bcpl
// Program: what it does
GET "libhdr"

MANIFEST $( size = 100 $)

GLOBAL $( count = 0 $)

LET helper(x) = x * 2

LET START() BE $(
    count := helper(size)
    WRITEF("%d*N", count)
$)
```

## FUNCTION and ROUTINE

### FUNCTION

### ROUTINE

`FUNCTION` and `ROUTINE` are keywords used to declare methods inside a `CLASS`. They are not used at the top level of a program. See [classes and objects](14-classes-and-objects.md#class).

## See also

- [Statements](05-statements.md)
- [Modules and GET](11-modules-and-get.md)
- [STOP](../library/06-time-and-program-control.md#stop)
