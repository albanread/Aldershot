# Procedures and functions

A **procedure** (`SUB`) is a named block of statements that you call. A **function** (`FUNCTION`) is the same, but returns a value and is used in expressions. This chapter describes how to define and call them, how parameters are passed and how a function returns its value. Methods of classes are described with [classes](09-classes.md), and workers in [their own chapter](12-workers.md).

## Where definitions go

A `SUB` or `FUNCTION` can be defined anywhere at the top level of the program, before or after the code that calls it. The compiler reads all the definitions before it compiles the calls. A definition is not run where it appears, and the program continues past it.

Definitions cannot be nested inside one another, nor inside `IF` or loop blocks.

## Procedures

A **procedure** is a named block of statements that performs a task and returns no value. It is declared with `SUB` and run with its name or with `CALL`.

### SUB

```
SUB name [(parameter [, parameter ...])]
    statements
END SUB
```

`SUB` defines a procedure. It ends with `END SUB` or `ENDSUB`. A procedure returns no value. `EXIT SUB` leaves it early.

`END` in a procedure ends the program, as [END](04-control-flow.md#end) describes, whereas `END SUB` or `ENDSUB` closes the procedure. When a [worker](12-workers.md#worker) or a [destructor](09-classes.md#destructor) calls the procedure, the `END` cannot end the program, so the program stops with a run-time error instead.

```fasterbasic
SUB Banner(msg AS STRING, width AS INTEGER)
    PRINT STRING$(width, 42)
    PRINT msg
    PRINT STRING$(width, 42)
END SUB

Banner "Results", 20
```

Errors: `Expected sub name after SUB`, `Duplicate SUB declaration`, `Expected SUB after END in a SUB, or END alone`.

See also: [CALL](#call), [FUNCTION](#function), [SHARED](02-types-and-variables.md#shared).

### CALL

```
CALL name [(arguments)]
name arguments
name(arguments)
```

There are three ways to call a procedure.

1. `CALL Banner("Results", 20)`
2. `Banner "Results", 20`, with the arguments separated by commas and no brackets.
3. `Banner("Results", 20)`

A call without `CALL` must start a statement, and the procedure must be defined somewhere in the program. The name may be written in any case, and another statement may follow after a colon: `Banner : PRINT "done"`. When the first argument of a call without brackets itself starts with a bracket, use `CALL` to avoid confusion.

```fasterbasic
SUB Banner(title AS STRING, width AS INTEGER)
    PRINT STRING$(width, 61)
    PRINT title
    PRINT STRING$(width, 61)
END SUB

CALL Banner("Results", 20)
Banner "Results", 20
Banner("Results", 20)
```

Errors: `Expected sub name after CALL`, `Expected ')' after CALL arguments`.

See also: [SUB](#sub), [FUNCTION](#function).

## Functions

A **function** is a named block of statements that returns a value. It is declared with `FUNCTION` and called inside an expression.

### FUNCTION

```
FUNCTION name [(parameter [, parameter ...])] [AS type]
    statements
END FUNCTION
```

`FUNCTION` defines a function. It ends with `END FUNCTION` or `ENDFUNCTION`. The type after `AS` is the type of its result. Without `AS`, a suffix on the name gives the type, as in `FUNCTION Name$(...)`, or the compiler works it out from the `RETURN` statements.

`END` in a function ends the program, as [END](04-control-flow.md#end) describes, even in the middle of an expression, and the statement that was being evaluated is left unfinished.

A function sets its result in either of two ways:

- assigning to its own name, `Twice = n * 2`, which may be done several times, and the last value is returned at the end;
- `RETURN expression`, which returns immediately.

```fasterbasic
FUNCTION Twice(n AS INTEGER) AS INTEGER
    Twice = n * 2
END FUNCTION

FUNCTION Greet(name AS STRING) AS STRING
    RETURN "Hello, " & name & "!"
END FUNCTION

PRINT Twice(21)
PRINT Greet("World")
```

A function is called in an expression by its name and its arguments in brackets. A function with no parameters is called with empty brackets: `Total()`.

Errors: `Expected function name after FUNCTION`, `Duplicate FUNCTION declaration`, `RETURN value type is incompatible with function return type`, `Untyped FUNCTION has inconsistent RETURN value types`, `Expected FUNCTION after END in a FUNCTION, or END alone`.

See also: [RETURN in functions](#return-in-functions), [SUB](#sub), [DEF FN](#def-fn).

### RETURN in functions

```
RETURN expression
```

Inside a `FUNCTION`, `RETURN` ends the function and returns its value. The value must suit the function's type: a number for a numeric function and a string for a string function.

```fasterbasic
FUNCTION Larger(a AS DOUBLE, b AS DOUBLE) AS DOUBLE
    IF a > b THEN RETURN a
    RETURN b
END FUNCTION

PRINT Larger(3, 9)          ' prints 9
```

See also: [RETURN after GOSUB](04-control-flow.md#return), [EXIT](04-control-flow.md#exit).

## Parameters

```
[BYVAL | BYREF] name [()] [suffix] [AS type]
```

| Part | Meaning |
|---|---|
| `BYVAL` | The parameter is a copy of the argument. This is the default. |
| `BYREF` | The parameter refers to the caller's variable, so assigning to it changes that variable. |
| `name` | The parameter's name. |
| `()` | The parameter is an array. |
| `suffix` or `AS type` | The parameter's type. Without either, it is a `DOUBLE`. |

### BYVAL

```fasterbasic
SUB AddTen(n AS DOUBLE)
    n = n + 10
END SUB

x = 10
AddTen x
PRINT x                 ' prints 10: the procedure changed its own copy
```

See also: [BYREF](#byref), [parameters](#parameters).

### BYREF

```fasterbasic
SUB Exchange(BYREF a AS DOUBLE, BYREF b AS DOUBLE)
    DIM t AS DOUBLE
    t = a : a = b : b = t
END SUB

p = 1 : q = 2
Exchange p, q
PRINT p; " "; q         ' prints 2 1
```

A `BYREF` argument should be a variable. When it is an expression, the procedure receives a temporary copy, and changes to it are lost.

See also: [BYVAL](#byval), [array parameters](#array-parameters).

### Array parameters

Declare an array parameter with `BYREF` and empty brackets, and pass the array by its name.

```fasterbasic
FUNCTION SumOf(BYREF a() AS INTEGER, n AS INTEGER) AS INTEGER
    DIM i AS INTEGER, s AS INTEGER
    FOR i = 1 TO n
        s = s + a(i)
    NEXT i
    SumOf = s
END FUNCTION

DIM v(3) AS INTEGER
v(1) = 4 : v(2) = 5 : v(3) = 6
PRINT SumOf(v, 3)       ' prints 15
```

See also: [BYREF](#byref), [UBOUND](../library/05-array-functions.md#ubound).

### Structures and objects as parameters

A parameter whose type is a [user-defined type](08-user-defined-types.md) refers to the caller's value, so changes to its fields are seen by the caller. A parameter whose type is a [class](09-classes.md) receives a reference to the same object.

```fasterbasic
TYPE TPoint
    x AS DOUBLE
    y AS DOUBLE
END TYPE

SUB MoveRight(p AS TPoint)
    p.x = p.x + 10
END SUB

DIM pt AS TPoint
pt.x = 5
MoveRight pt
PRINT pt.x                  ' prints 15
```

See also: [user-defined types](08-user-defined-types.md), [references](09-classes.md#references).

## Local variables and recursion

Variables created inside a procedure are local to it, and each call has its own. A procedure can therefore call itself.

```fasterbasic
FUNCTION Fib(n AS INTEGER) AS INTEGER
    IF n < 2 THEN
        Fib = n
    ELSE
        Fib = Fib(n - 1) + Fib(n - 2)
    END IF
END FUNCTION

PRINT Fib(20)           ' prints 6765
```

A procedure that uses a global variable must name it with [SHARED](02-types-and-variables.md#shared). [LOCAL](02-types-and-variables.md#local) declares a local variable that hides a global one of the same name.

## Other definitions

Two further forms declare routines. `DEF FN` defines a one-line function, and `EXTERN` declares a routine written in another language.

### DEF FN

```
DEF FN name [(parameter [, parameter ...])] = expression
```

`DEF FN` defines a one-line function, as in older BASICs. The parameters are names, with optional suffixes. Call it with `FN` before its name.

```fasterbasic
DEF FN area(r) = 3.14159265 * r * r
PRINT FN area(2)
```

The word `FN` in the definition is optional.

Errors: `Expected function name after DEF`, `Expected ')' after DEF parameters`, `Expected '=' after DEF parameter list`, `Expected function name after FN`, `Expected '(' after FN function name`.

See also: [FUNCTION](#function).

### EXTERN

```
EXTERN FUNCTION name ...
EXTERN SUB name ...
```

`EXTERN` declares a routine written in another language. The rest of the line is read and ignored, and the declaration has no effect. A call to such a routine is compiled as a call to an external routine of that name, which this build cannot provide, so the program does not compile.

```fasterbasic
' Declares a C routine; a call to it does not compile in this build
EXTERN FUNCTION getpid AS INTEGER
```

Errors: `Expected FUNCTION or SUB after EXTERN`, `Expected function name after EXTERN FUNCTION`, `Expected sub name after EXTERN SUB`.

See also: [FUNCTION](#function), [SYS](../riscos/01-sys.md#sys).

## See also

- [Types and variables](02-types-and-variables.md)
- [Classes and objects](09-classes.md)
- [Workers](12-workers.md)
