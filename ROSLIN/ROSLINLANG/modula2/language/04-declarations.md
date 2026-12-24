# Declarations and scope

A declaration introduces a name: a constant, a type, a variable, a procedure, a class or a local module. Declarations appear in the declaration part of a module or a procedure, before its `BEGIN`. This chapter describes constant, type and variable declarations and the rules that determine where a name can be used. [Procedures](07-procedures.md), [Modules](08-modules.md) and [Classes](10-classes.md) describe the other declarations.

## The declaration part

A declaration part is a sequence of sections, in any order and repeated as often as needed:

```
declarations = { CONST {constDecl ;}
               | TYPE {typeDecl ;}
               | VAR {varDecl ;}
               | procedureDecl ;
               | classDecl ;
               | moduleDecl ; }
```

```modula2
MODULE Shapes;
CONST Max = 100;
TYPE Index = [1..Max];
VAR count: CARDINAL;
CONST Twice = 2 * Max;          (* a second CONST section *)
PROCEDURE Reset; BEGIN count := 0 END Reset;
BEGIN
  Reset
END Shapes.
```

### CONST

```
CONST name = constantExpression;
```

Declares a constant. Its value is computed when the program is compiled, and its type is the type of the expression.

```modula2
CONST
  Size    = 64;
  Mask    = Size - 1;
  Pi      = 3.14159265358979;
  Title   = "Modula-2";
  Vowels  = Chars{ORD("a"), ORD("e"), ORD("i"), ORD("o"), ORD("u")};
  Newline = 12C;
```

A constant expression may use literals, other constants, the arithmetic, logical, set and relational operators, set constructors, and these standard functions: `ABS`, `CAP`, `CHR`, `MAX`, `MIN`, `ODD`, `ORD`, `SIZE`, `TSIZE` and `VAL`.

A constant cannot be given a type in its declaration. `CONST x: REAL = 1.0;` causes the error `typed CONST declarations ('name: type = value') are not supported: drop the type — it is inferred from the value`. Write a literal of the type you want instead, such as `1.0` for a real number.

#### Errors

- `cannot assign to a constant`: a constant on the left of `:=`.
- `value N is out of range LO..HI for the target type`: a constant too large for the type it is used as.

See also: [TYPE](#type), [VAR](#var).

### TYPE

```
TYPE name = type;
TYPE name;
```

Declares a named type. The second form, in a definition module, declares an [opaque type](03-types.md#opaque-types). [Types](03-types.md) describes the forms a type can take.

```modula2
TYPE
  Name  = ARRAY [0..31] OF CHAR;
  Shape = (Circle, Square, Triangle);
```

#### Errors

- `cyclic type definition: 'T'`: a type that contains itself other than through a pointer.
- `unknown type 'T'` and `'T' is not a type`: a name that is not a type.

See also: [Types](03-types.md).

### VAR

```
VAR name {, name} : type;
```

Declares variables. Variables declared in a module exist for the whole run of the program. Variables declared in a procedure exist while the procedure runs, and each call has its own.

```modula2
VAR
  i, j: INTEGER;
  line: ARRAY [0..79] OF CHAR;
  head: List;
```

A variable cannot be given an initial value in its declaration. `VAR n: INTEGER = 0;` causes the error `VAR initializers ('= expr') are not supported`. Assign the value at the start of the body.

Do not rely on the value of a variable before the program assigns one. Memory from `NEW` and `Storage.ALLOCATE` is set to zero.

A variable can be placed at a fixed address with `VAR name [address]: type;`, as on machines where devices are at fixed addresses. This is not useful on ROSLIN.

#### Errors

- `'x' is already declared in this scope`: the same name declared twice in one declaration part.

See also: [CONST](#const), [Types](03-types.md).

## Export marks

A declared name may be followed by `*`, as in `VAR count*: CARDINAL;`. The mark is accepted for compatibility with other dialects and has no effect. What a module exports is determined by its definition module. See [Modules](08-modules.md#definition).

## Scope

The scope of a name is the part of the program where the name can be used:

- A name declared in a module can be used anywhere in that module, including inside its procedures.
- A name declared in a procedure can be used in that procedure and in the procedures declared inside it.
- A name declared inside a procedure hides a name of the same spelling declared outside it.
- A name imported into a module can be used anywhere in that module.
- A local module has its own scope, and sees only the names it imports from the enclosing module.
- The standard identifiers, such as `INTEGER`, `TRUE` and `NEW`, are declared in a scope around every module. Your own declaration can hide one of them, though it is better to avoid this.

```modula2
MODULE Scopes;
FROM STextIO IMPORT WriteString, WriteLn;
VAR x: INTEGER;                 (* the module's x *)

PROCEDURE P;
VAR x: INTEGER;                 (* hides the module's x inside P *)
BEGIN
  x := 2
END P;

BEGIN
  x := 1; P;                    (* the module's x is still 1 *)
END Scopes.
```

## Order of declarations

A name must be declared before it is used in another declaration, with two exceptions:

- A pointer type may refer to a type declared later in the same declaration part.
- A procedure may call a procedure declared later at the same level.

A `FORWARD` declaration announces a procedure before its full declaration. See [Procedures](07-procedures.md#forward-declarations).

## Errors

| Message | Cause |
|---|---|
| `unknown identifier 'x'` | A name that is not declared, imported or standard |
| `'x' is already declared in this scope` | A name declared twice at one level |
| `'x' is imported more than once` | The same name imported twice into one module |
| `cannot assign to a constant` | A constant used as a variable |

## See also

- [Types](03-types.md)
- [Procedures](07-procedures.md)
- [Modules](08-modules.md)
