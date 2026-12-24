# Procedures and functions

A procedure is a named group of statements that a program calls with `PROC`. A function is a named group of statements that computes a value, called with `FN` inside an expression. Both can take parameters and have local variables, and both can call themselves. This chapter describes how they are defined, called and ended, how parameters are passed, and how BASIC decides which variable a name refers to.

## Defining and calling

### DEF

```basic
DEF PROCname[(parameter, ...)]
DEF FNname[(parameter, ...)]
DEF FNname[(parameter, ...)] = expression
```

`DEF` starts the definition of a procedure or function. The name follows `PROC` or `FN` immediately, with no space, and obeys the rules for names in [program text](01-program-text.md#names). The name may end in `$` or `%` like a variable, but this does not fix the type of a function's result.

- `DEF` must be the first statement on its line. Spaces before it are allowed.
- The definition runs from the `DEF` to the `ENDPROC` of a procedure, or to the line that starts with `=` in a function.
- BASIC finds a definition the first time the routine is called, by searching the program from the start, and remembers where it is.
- When the program reaches a `DEF` in the normal course of running, BASIC skips that line. It does not skip the lines after it, so put definitions after the program's `END`.

```basic
10 PROCgreet("Ada")
20 PRINT FNsquare(7)
30 END
40 DEF PROCgreet(who$)
50 PRINT "Hello, "; who$
60 ENDPROC
70 DEF FNsquare(n) = n * n
```

The last form defines a function in one line. For example, `DEF FNsquare(n) = n * n` returns `n * n`.

Errors: 29, `No such function/procedure`, when a call names a routine that has no `DEF`.

See also: [PROC](#proc), [FN](#fn), [ENDPROC](#endproc).

### PROC

```basic
PROCname[(argument, ...)]
```

`PROC` calls a procedure. BASIC evaluates the arguments, assigns them to the parameters, runs the procedure's statements and returns to the statement after the call when the procedure runs `ENDPROC`.

```basic
PROCbox(10, 10, 200, 100)
```

The number of arguments must equal the number of parameters, and each must be of a kind the parameter can accept.

Errors:

| Error | Cause |
|---|---|
| 29, `No such function/procedure` | No `DEF PROC` of that name |
| 30, `Bad call of function/procedure` | The call is not well formed, for example `PROC name` with a space |
| 31, `Arguments of function/procedure incorrect` | The wrong number or kind of arguments |
| 37, `No room for function/procedure call` | BASIC's stack is full, usually because of endless recursion |

See also: [DEF](#def), [ENDPROC](#endproc), [ON](06-control-flow.md#on).

### ENDPROC

```basic
ENDPROC
```

`ENDPROC` ends a procedure. BASIC restores the values of the procedure's parameters and local variables, passes back any `RETURN` parameters, and continues after the call. A procedure may contain several `ENDPROC` statements, for example in different branches of an `IF`.

Errors: 13, `Not in a procedure`, when no procedure is running, for example when the program runs into a procedure's body.

See also: [PROC](#proc).

### FN

```basic
FNname[(argument, ...)]
```

`FN` calls a function inside an expression. The function runs, and the value it returns replaces the call.

```basic
area = FNcircle(2.5)
PRINT FNmax(a, b) + 1
```

A function returns a value with a statement that starts with `=`. It may return a number or a string, and may return different kinds from different `=` statements, but the caller must use the result as the kind it is.

A function may print, change global variables and call other routines, as a procedure can.

Errors: as for [PROC](#proc), and 7, `Not in a function`, for a `=` statement when no function is running.

See also: [DEF](#def), [= (function result)](#-function-result).

### = (function result)

```basic
= expression
```

A statement that starts with `=` ends the function that is running and returns the value of the expression. BASIC restores the function's parameters and local variables, as `ENDPROC` does for a procedure.

```basic
DEF FNmax(a, b)
IF a > b THEN = a
= b
```

Errors: 7, `Not in a function`.

## Parameters

A parameter is a variable named in the brackets of a `DEF`. When the routine is called, each parameter receives the value of the matching argument.

### Value parameters

A plain parameter receives a copy of its argument's value. On entry, BASIC saves the parameter's current value and assigns it the argument's value, and on exit it restores the saved value. A change the routine makes to a value parameter is therefore not seen by the caller.

Values are converted as an assignment converts them, so a real passed to an integer parameter is truncated. A string passed to a numeric parameter, or a number to a string parameter, raises error 6.

```basic
DEF PROCtwice(n%)
n% = n% * 2
PRINT n%
ENDPROC
```

### RETURN parameters

```basic
DEF PROCname(RETURN parameter, ...)
```

A parameter after the word `RETURN` passes a value back. The argument must be a variable, an array element or an indirection. On entry the parameter receives the argument's value. When the routine ends normally, BASIC stores the parameter's final value in the argument.

```basic
PROCminmax(3, 9, lo, hi)
PRINT lo, hi
END

DEF PROCminmax(a, b, RETURN low, RETURN high)
IF a < b THEN low = a : high = b ELSE low = b : high = a
ENDPROC
```

The value reaches the argument only when the routine ends, and during the routine the argument keeps its old value.

Errors:

| Error | Cause |
|---|---|
| 31, `Invalid RETURN actual parameter` | The argument is a constant, a function call or a bracketed expression |
| 31, `Arguments of function/procedure incorrect` | The argument is an expression such as `x+1` |

### Array parameters

A parameter written with empty brackets, such as `a()`, takes a whole array. The argument must be a whole array of the same type, written the same way. The parameter refers to the caller's array, so the routine reads and changes the caller's elements directly.

```basic
DEF FNtotal(v())
= SUM v()
```

Errors: 6, `Array type mismatch as parameter`, for an array of another type; 31, `Invalid array actual parameter`, when the argument is not a whole array that exists.

## Local variables

### LOCAL

```basic
LOCAL item [, item ...]
LOCAL array()
```

`LOCAL` makes variables local to the procedure or function that runs it. BASIC saves each item's current value and sets it to 0, or to the empty string. When the routine ends, it restores the saved values.

| Item | Becomes |
|---|---|
| A numeric variable, including a resident integer | 0 |
| A string variable | `""` |
| `?addr`, `!addr` | 0 in that memory |
| `$addr` | `""` in that memory |
| `array()` | A local array with no elements, to be made with `DIM` |

```basic
DEF FNfactorial(n%)
LOCAL f%, i%
f% = 1
FOR i% = 2 TO n% : f% = f% * i% : NEXT
= f%
```

`LOCAL` is allowed only directly in the body of a routine. It is not allowed inside a loop or a `GOSUB` subroutine, or after `LOCAL ERROR`, `LOCAL DATA` or the `DIM` of a local array in the same routine. Anywhere else, including the main program, it raises error 12, `Items can only be made local in a function or procedure`.

`LOCAL ERROR` and `LOCAL DATA` are different statements, described in [errors](09-errors.md#local-error) and [data statements](../library/06-data.md#local-data).

Errors: 12, `Items can only be made local in a function or procedure`.

See also: [Local arrays](#local-arrays), [DIM LOCAL](10-memory-and-indirection.md#dim-local).

### Local arrays

A routine can have its own array. Make the name local with `LOCAL name()`, then give it a size with `DIM`. Each call may give it a different size, and each level of a recursive routine has its own array. When the routine ends, the name refers again to the array it referred to before, if any.

```basic
DEF PROCreverse(n%)
LOCAL buf(), i%
DIM buf(n%)
FOR i% = 0 TO n% : buf(i%) = RND(100) : NEXT
FOR i% = n% TO 0 STEP -1 : PRINT buf(i%); " "; : NEXT
PRINT
ENDPROC
```

Using an element before the `DIM` raises error 14, `Undimensioned array`.

## Scope

BASIC has one set of variables. A name refers to the one current variable of that name, and a routine's parameters and `LOCAL` items replace their global variables only while the routine runs. Any routine called meanwhile sees the replaced values. This rule is called dynamic scope.

```basic
x = 1
PROCouter
PRINT x          : REM prints 1
END

DEF PROCouter
LOCAL x
x = 2
PROCinner        : REM prints 2
ENDPROC

DEF PROCinner
PRINT x
ENDPROC
```

`PROCinner` does not have its own `x`, so it uses the current `x`, which is `PROCouter`'s local one.

A variable that a routine uses without making it local is global. Make every working variable of a routine `LOCAL`, so that the routine does not disturb its callers.

## Recursion

A procedure or function may call itself, directly or through other routines. Each call has its own parameters and locals.

```basic
PRINT FNfib(20)
END

DEF FNfib(n%)
IF n% < 2 THEN = n%
= FNfib(n% - 1) + FNfib(n% - 2)
```

The depth of recursion is limited by memory. When BASIC's stack is full, a call raises error 37, `No room for function/procedure call`.

## How a routine ends after an error

When an error stops a routine and a handler outside it catches the error, the routine is abandoned. Its `LOCAL` variables and parameters keep the values they had inside it, and its `RETURN` parameters are not passed back. A handler set with `ON ERROR LOCAL` inside the routine lets the routine end normally instead, as [errors](09-errors.md#on-error-local) describes.

## See also

- [Libraries](08-libraries.md), for procedures and functions kept in other files.
- [Control flow](06-control-flow.md), for `GOSUB` subroutines.
- [Errors](09-errors.md), for handlers inside routines.
