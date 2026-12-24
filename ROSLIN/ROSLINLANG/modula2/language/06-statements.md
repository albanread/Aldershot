# Statements

Statements do the work of a program. A statement sequence is a list of statements separated by semicolons. An empty statement is allowed, so a semicolon before `END` or `ELSE` is harmless.

```
statementSequence = statement { ; statement }
```

This chapter describes every statement. The `GUARD` statement, which tests the class of an object, is described here and in [Classes](10-classes.md#guard).

### Assignment

```
designator := expression
```

Evaluates the expression and stores its value in the variable named by the designator. The value must be [assignment compatible](03-types.md#type-compatibility) with the variable.

```modula2
count := count + 1;
grid[row, col] := " ";
p^.next := NIL;
name := "Modula-2";
```

An array of characters can be assigned a string literal that fits in the array. A whole array or record can be assigned to a variable of the same type in one statement.

#### Errors

- `assignment types are not compatible`
- `a multi-character string cannot be assigned to a CHAR`
- `cannot assign to a constant`
- `cannot assign to a CONST parameter`

See also: [Expressions](05-expressions.md).

### Procedure call

```
designator [ ( [expression {, expression}] ) ]
```

Calls a proper procedure, one that returns no value. The parentheses may be omitted when there are no arguments.

```modula2
WriteLn;
WriteString("Total: ");
Swap(a[i], a[j]);
handler(event)                  (* through a procedure variable *)
```

In standard Modula-2 a function procedure is called only inside an expression, where its result is used. To call one and discard its result, use [`FUNC`](#func).

See also: [Procedures](07-procedures.md).

### FUNC

```
FUNC designator ( [expression {, expression}] )
```

Calls a function procedure and discards its result. This is an extension to standard Modula-2.

```modula2
FUNC Strings.Length(s);
FUNC SWI.XCallName("OS_Byte", r)
```

### IF

```
IF expression THEN statementSequence
{ ELSIF expression THEN statementSequence }
[ ELSE statementSequence ]
END
```

Evaluates the conditions in order and runs the statements of the first one that is `TRUE`. If none is, the `ELSE` part runs, if there is one. Each condition must be `BOOLEAN`.

```modula2
IF guess < secret THEN WriteString("Too low")
ELSIF guess > secret THEN WriteString("Too high")
ELSE WriteString("Right")
END
```

#### Errors

- `condition must have BOOLEAN type`

See also: [CASE](#case).

### CASE

```
CASE expression OF
  [ labels : statementSequence ]
  { | labels : statementSequence }
[ ELSE statementSequence ]
END

labels = label { , label }
label  = constantExpression [ .. constantExpression ]
```

Evaluates the expression, which must be of an ordinal type, and runs the statements of the arm whose labels include its value. A label may be a single value or a range. If no arm matches, the `ELSE` part runs. If there is no `ELSE` part, the language exception `caseSelectException` is raised.

A `|` may also come before the first arm.

```modula2
CASE ch OF
  "0".."9":      kind := digit
| "A".."Z", "a".."z": kind := letter
| " ":           kind := space
ELSE             kind := other
END
```

An `ELSE` with an empty statement sequence ignores values with no arm:

```modula2
CASE e.kind OF
  Declaritive.Click: Clicked(e)
| Declaritive.Close: done := TRUE
ELSE
END
```

#### Errors

- `CASE label type does not match scrutinee`
- `duplicate or overlapping CASE label`
- At run time, `caseSelectException` with the message `CASE selector matched no label`.

See also: [IF](#if), [Exceptions and termination](09-exceptions.md#language-exceptions).

### WHILE

```
WHILE expression DO statementSequence END
```

Evaluates the condition and, while it is `TRUE`, runs the statements and evaluates it again. If the condition is `FALSE` at first, the statements do not run at all.

```modula2
WHILE (i <= HIGH(s)) AND (s[i] # 0C) DO INC(i) END
```

See also: [REPEAT](#repeat), [LOOP](#loop).

### REPEAT

```
REPEAT statementSequence UNTIL expression
```

Runs the statements, then evaluates the condition, and repeats until it is `TRUE`. The statements always run at least once.

```modula2
REPEAT
  SWI.CallName("OS_ReadMonotonicTime", r)
UNTIL r[0] >= t
```

See also: [WHILE](#while).

### FOR

```
FOR ident := expression TO expression [ BY constantExpression ] DO
  statementSequence
END
```

Runs the statements once for each value of the control variable from the first value to the last, in steps of the `BY` value, which is 1 if it is omitted. A negative step counts down. The control variable must be a variable of an ordinal type declared in the enclosing procedure or module. The end value is evaluated once, before the loop starts.

```modula2
FOR i := 1 TO 10 DO WriteInt(i * i, 5) END;
FOR i := 10 TO 0 BY -2 DO ... END;
FOR d := Mon TO Fri DO ... END;
FOR c := "a" TO "z" DO ... END
```

If the start is beyond the end, in the direction of the step, the statements do not run. Do not assign to the control variable inside the loop.

#### Errors

- `FOR control variable must have ordinal type`
- `unknown FOR control variable 'x'`
- `FOR start expression type does not match control variable` and `FOR end expression type does not match control variable`
- `FOR loop step must be a constant`, `FOR step must be an ordinal constant` and `FOR loop step must be non-zero`

See also: [WHILE](#while).

### LOOP

```
LOOP statementSequence END
```

Runs the statements repeatedly. The loop ends only through an `EXIT`, a `RETURN`, an exception or `HALT`.

```modula2
LOOP
  ReadLine(line);
  IF line[0] = 0C THEN EXIT END;
  Process(line)
END
```

See also: [EXIT](#exit).

### EXIT

```
EXIT
```

Ends the innermost enclosing loop immediately, and continues after its `END`. In standard Modula-2, `EXIT` is allowed in `LOOP` only. In this implementation it ends the innermost `LOOP`, `WHILE`, `REPEAT` or `FOR` loop.

```modula2
LOOP
  p := NextPrime();
  IF p >= 100 THEN EXIT END;
  WriteInt(p, 4)
END
```

See also: [LOOP](#loop).

### WITH

```
WITH designator DO statementSequence END
```

Makes the fields of a record directly visible inside the statements. The designator is evaluated once, when the statement starts. It must denote a record, or a pointer to a record.

```modula2
WITH people[i] DO
  name := "Ada"; born := 1815
END;
WITH p^ DO value := 0; next := NIL END
```

A field name inside `WITH` hides a variable of the same name outside it.

#### Errors

- `WITH requires a record or POINTER TO record designator`

### RETURN

```
RETURN [expression]
```

Ends the procedure that contains it. In a function procedure the expression is the result, and it must be compatible with the result type. In a proper procedure or a module body there is no expression.

```modula2
PROCEDURE Max (a, b: INTEGER): INTEGER;
BEGIN
  IF a > b THEN RETURN a END;
  RETURN b
END Max;
```

In an `EXCEPT` part, `RETURN` ends the procedure normally, and the exception is then handled. `RETURN` in a module body ends the body.

#### Errors

- `RETURN requires a result expression`
- `RETURN expression only allowed in procedures with a result type`
- `RETURN expression type does not match procedure result type`

See also: [Procedures](07-procedures.md#function-procedures).

### RETRY

```
RETRY
```

Allowed only in an `EXCEPT` part. Ends the handling of the exception and runs the body of the procedure or module again from its start.

```modula2
VAR tries: CARDINAL;              (* a module variable: RETRY does not reset it *)

PROCEDURE Fetch (): INTEGER;
BEGIN
  RETURN Remote()                 (* may raise an exception *)
EXCEPT
  INC(tries);
  IF tries < 3 THEN RETRY END;
  RETURN -1
END Fetch;
```

See also: [Exceptions and termination](09-exceptions.md#retry).

### GUARD

```
GUARD expression AS
  [ ident ] : ClassName DO statementSequence
  { | [ ident ] : ClassName DO statementSequence }
[ ELSE statementSequence ]
END
```

Tests the class of an object and runs the first arm whose class matches. In that arm, the name before `:` refers to the object as a value of the arm's class. If no arm matches and there is no `ELSE`, `M2OOEXCEPTION.guardException` is raised. [Classes](10-classes.md#guard) describes the statement in full.

```modula2
GUARD shape AS
  c: Circle DO area := c.Area()
| s: Square DO area := s.Area()
ELSE
  area := 0
END
```

### The empty statement

A statement may be empty. The sequences `BEGIN END`, `THEN ; END` and `DO END` are all allowed.

## Statements in EXCEPT and FINALLY parts

The body of a procedure or module may end with an `EXCEPT` part and a `FINALLY` part. They are described in [Exceptions and termination](09-exceptions.md).

## Errors at run time

| Exception | Raised by |
|---|---|
| `indexException` | An array index outside the array |
| `caseSelectException` | `CASE` with no matching label and no `ELSE` |
| `wholeDivException` | `DIV`, `MOD`, `REM` or whole-number `/` by zero |
| `invalidLocation` | Dereferencing `NIL` |
| `GUARD selector matched no arm` | `GUARD` with no matching arm and no `ELSE` |

## See also

- [Expressions](05-expressions.md)
- [Procedures](07-procedures.md)
- [Exceptions and termination](09-exceptions.md)
