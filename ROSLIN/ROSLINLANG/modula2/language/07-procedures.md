# Procedures

A procedure is a named sequence of statements with its own declarations and parameters. A proper procedure is called as a statement. A function procedure returns a value and is called inside an expression. This chapter describes how procedures are declared and called.

### PROCEDURE

```
PROCEDURE name [ ( formalParameters ) ] [ : ResultType ] ;
  declarations
[ BEGIN
  statementSequence
[ EXCEPT
  statementSequence ]
[ FINALLY
  statementSequence ] ]
END name ;
```

Declares a procedure. The name after `END` must be the same as the name in the heading. The declarations may include constants, types, variables and further procedures, which are local to this one.

```modula2
PROCEDURE WriteDay (d: Day);
BEGIN
  CASE d OF
    Mon: WriteString("Mon") | Tue: WriteString("Tue")
  ELSE WriteString("...")
  END
END WriteDay;
```

A procedure may call itself, directly or through other procedures.

```modula2
PROCEDURE Factorial (n: CARDINAL): CARDINAL;
BEGIN
  IF n <= 1 THEN RETURN 1 END;
  RETURN n * Factorial(n - 1)
END Factorial;
```

#### Errors

- `procedure name mismatch: header 'P' vs END 'Q'`

See also: [RETURN](06-statements.md#return), [Exceptions and termination](09-exceptions.md).

## Parameters

```
formalParameters = section { ; section }
section = [ VAR | CONST ] ident { , ident } : FormalType
FormalType = { ARRAY OF } TypeName
```

A procedure's parameters are declared in its heading. A call supplies one argument for each parameter, in the same order. Sections may be separated by `;` or `,`.

| Kind | Declared as | The argument | Inside the procedure |
|---|---|---|---|
| Value | `x: T` | Any expression compatible with `T` | A local copy that may be changed |
| Variable | `VAR x: T` | A variable of type `T` | Another name for the caller's variable |
| Constant | `CONST x: T` | Any expression compatible with `T` | A value that may not be assigned |

`OUT x: T`, `INOUT x: T`, `VAR OUT x: T` and `VAR INOUT x: T` are accepted as other spellings of `VAR`.

```modula2
PROCEDURE Swap (VAR a, b: INTEGER);
VAR t: INTEGER;
BEGIN
  t := a; a := b; b := t
END Swap;

PROCEDURE Show (CONST title: ARRAY OF CHAR; n: INTEGER);
BEGIN
  WriteString(title); WriteInt(n, 6); WriteLn
END Show;
```

A `VAR` argument must be a designator, not an expression. `Swap(a[i], a[j])` is allowed, but `Swap(x + 1, y)` causes the error `VAR parameter requires a designator argument`.

### Open array parameters

A parameter of type `ARRAY OF T` accepts an array of any length with elements of type `T`. Inside the procedure its indexes run from 0, and `HIGH(a)` returns the last index. `LEN(a)` returns the number of elements.

```modula2
PROCEDURE Length (s: ARRAY OF CHAR): CARDINAL;
VAR i: CARDINAL;
BEGIN
  i := 0;
  WHILE (i <= HIGH(s)) AND (s[i] # 0C) DO INC(i) END;
  RETURN i
END Length;
```

An `ARRAY OF CHAR` parameter also accepts a string literal and a single character.

Each index into an open array is checked against `HIGH` when the program runs.

### Variadic parameters

```
PROCEDURE name (fixed parameters; ...) : ResultType;
```

The heading of an external procedure may end with `...`, which accepts any number of further arguments, as a C function such as `printf` does. This is for declaring procedures of the run-time system. See [libc](../library/13-runtime-modules.md#libc).

## Function procedures

A procedure with a result type is a function procedure. Its body must end every path with `RETURN expression`, and a call returns the value.

```modula2
PROCEDURE Area (w, h: CARDINAL): CARDINAL;
BEGIN
  RETURN w * h
END Area;

total := Area(3, 4) + Area(5, 6);
```

A function with no parameters is declared with or without `()`, and always called with `()`: `n := Count()`.

A function may return a record or an array. A function whose result is an array of characters may return a string literal.

## Nested procedures

A procedure declared inside another procedure can use the variables and parameters of the enclosing procedures.

```modula2
PROCEDURE Poll (VAR e: Event): BOOLEAN;
VAR ev: CARDINAL64;
  PROCEDURE Word (i: CARDINAL): CARDINAL32;
  BEGIN
    RETURN Peek(ev, i)            (* ev is Poll's variable *)
  END Word;
BEGIN
  ...
END Poll;
```

## Procedure values

A procedure name without parentheses is a value of a procedure type. It can be assigned to a variable of that type, passed as an argument, and called through the variable.

```modula2
TYPE Action = PROCEDURE (INTEGER);
VAR act: Action;

PROCEDURE Print (n: INTEGER);
BEGIN WriteInt(n, 1); WriteLn END Print;

act := Print;
act(42)
```

Procedure types are described in [Types](03-types.md#procedure-types).

A record larger than 16 bytes cannot be passed by value, or returned, through a procedure variable or a method call. The compiler rejects such a call with a message that begins `cannot call a procedure value (procedure pointer) that takes a record larger than 16 bytes by value`. Pass the record as a `VAR` parameter instead, or call the procedure directly by name.

## Forward declarations

### FORWARD

```
PROCEDURE name [ ( formalParameters ) ] [ : ResultType ] ; FORWARD ;
PROCEDURE name [ ( formalParameters ) ] [ : ResultType ] FORWARD ;
```

Announces a procedure whose full declaration comes later at the same level. The heading of the full declaration must match. A forward declaration is needed only when the order of declarations would otherwise be a problem, because procedures of one level can call each other in any order.

```modula2
PROCEDURE IsOdd (n: CARDINAL): BOOLEAN; FORWARD;

PROCEDURE IsEven (n: CARDINAL): BOOLEAN;
BEGIN IF n = 0 THEN RETURN TRUE END; RETURN IsOdd(n - 1) END IsEven;

PROCEDURE IsOdd (n: CARDINAL): BOOLEAN;
BEGIN IF n = 0 THEN RETURN FALSE END; RETURN IsEven(n - 1) END IsOdd;
```

## External procedures

### EXTERNAL

```
PROCEDURE name [ "linkName" EXTERNAL ] ( formalParameters ) [ : ResultType ] ;
```

Declares a procedure whose body is not in Modula-2 but is provided under the link name. In a definition module this is how the library declares the procedures that the run-time system implements, for example:

```modula2
PROCEDURE Call ["NM2.SWI.Call" EXTERNAL] (swi: CARDINAL32; VAR r: Regs);
```

The link name must be one that the run-time system binds. A program on ROSLIN cannot bind other C functions this way. Instead, it reaches the system through [SWIs](../riscos/01-swis.md).

## Procedure attributes

A heading may have attributes in square brackets after its result type, in the form `[Name(arguments), ...]`. They are accepted for compatibility with other dialects and have no effect on ROSLIN.

## Inline procedures in definition modules

### MACRO

```
PROCEDURE name ( formalParameters ) [ : ResultType ] ; MACRO ;
  body
END name ;
```

A definition module may supply a procedure's body after `MACRO;`. The body is then part of the definition module.

## Assembly-language procedures

A procedure's body may be written in assembly language between `ASM` and `END`. [Low-level programming](12-low-level.md#asm) describes this.

## Errors

| Message | Cause |
|---|---|
| `procedure name mismatch: header 'P' vs END 'Q'` | The names do not match |
| `VAR parameter requires a designator argument` | An expression given for a `VAR` parameter |
| `cannot assign to a CONST parameter` | An assignment to a `CONST` parameter |
| `RETURN requires a result expression` | A bare `RETURN` in a function procedure |
| `RETURN expression only allowed in procedures with a result type` | `RETURN x` in a proper procedure |
| `NIL is not a procedure and cannot be called` | A call of `NIL` |
| `definition exports 'P' but implementation does not declare it` | A procedure in a definition module with no body in the implementation module |

## See also

- [Statements](06-statements.md)
- [Types](03-types.md#procedure-types)
- [Modules](08-modules.md)
