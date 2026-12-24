# Modules

```
MODULE Name;
  IMPORT A, B := LongName;
  declarations
BEGIN
  statements
CLOSE
  statements
END Name.
```

Everything except the first and last lines may be omitted. The declarations are of constants, types, variables and procedures, and each kind follows its own keyword.

## What others may use

Other modules may use nothing unless it is marked:

| | |
|---|---|
| `name*` | may be used |
| `name-` | may be read, but not changed |
| `name` | is private to the module |

The marks apply to what a module declares, and to the fields of its records. Other modules write `Module.name`, or `B.name` where the import gives the module another name.

```oberon
MODULE Counter;
  VAR count-: INTEGER;

  PROCEDURE Step* (by: INTEGER);
  BEGIN
    ASSERT(by > 0); INC(count, by)
  END Step;

BEGIN
  count := 100
END Counter.
```

```oberon
MODULE UseCounter;
  IMPORT Out, C := Counter;
BEGIN
  C.Step(5); Out.Int(C.count, 0); Out.Ln
END UseCounter.
```

```text
105
```

This is rejected:

```oberon
MODULE Wrong1;
  IMPORT C := Counter;
BEGIN
  C.count := 0
END Wrong1.
```

```error
line 4: this cannot be changed: outside its own module it is read only
```

## Where they are found

A module is in a file with the same name. An imported module is searched for in the directory of the module that imports it, and then in the library. Modules cannot import each other in a circle.

## The order of things

The statements of an imported module run before those of the module that imports it, and only once. The statements after `CLOSE` run when the program ends, and those of the last module run first.

```oberon
MODULE Ends;
  IMPORT Out;
BEGIN
  Out.String("begin"); Out.Ln
CLOSE
  Out.String("close"); Out.Ln
END Ends.
```

```text
begin
close
```
