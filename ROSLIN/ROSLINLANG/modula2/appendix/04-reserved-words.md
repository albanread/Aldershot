# Reserved words and symbols

This appendix lists the reserved words of the language, the words that have a meaning only in certain places, the predefined identifiers, and the operator and delimiter symbols, each with the chapter that describes it.

## Reserved words

A reserved word is written in capitals and cannot be used as an identifier.

| Word | Use | Described in |
|---|---|---|
| `ABSTRACT` | An abstract class or method | [Classes](../language/10-classes.md#abstract) |
| `AND` | Logical and | [Expressions](../language/05-expressions.md#and) |
| `ARRAY` | An array type | [Types](../language/03-types.md#array-types) |
| `ASM` | An assembly-language body | [Low-level programming](../language/12-low-level.md#asm) |
| `BAND` | Bitwise and | [Expressions](../language/05-expressions.md#band) |
| `BEGIN` | The start of a body | [Procedures](../language/07-procedures.md#procedure) |
| `BNOT` | Bitwise complement | [Expressions](../language/05-expressions.md#bnot) |
| `BOR` | Bitwise or | [Expressions](../language/05-expressions.md#bor) |
| `BXOR` | Bitwise exclusive or | [Expressions](../language/05-expressions.md#bxor) |
| `BY` | The step of a `FOR` loop | [Statements](../language/06-statements.md#for) |
| `CASE` | A `CASE` statement, a variant record | [Statements](../language/06-statements.md#case) |
| `CONST` | Constant declarations, constant parameters | [Declarations](../language/04-declarations.md#const) |
| `DEFINITION` | A definition module | [Modules](../language/08-modules.md#definition) |
| `DIV` | Whole-number division | [Expressions](../language/05-expressions.md#div) |
| `DO` | In `WHILE`, `FOR`, `WITH` and `GUARD` | [Statements](../language/06-statements.md) |
| `ELSE` | In `IF`, `CASE` and `GUARD` | [Statements](../language/06-statements.md#if) |
| `ELSIF` | In `IF` | [Statements](../language/06-statements.md#if) |
| `END` | The end of a construct | |
| `EXCEPT` | An exception handler | [Exceptions](../language/09-exceptions.md#except) |
| `EXIT` | Leaves a loop | [Statements](../language/06-statements.md#exit) |
| `EXPORT` | Exports of a local module | [Modules](../language/08-modules.md#export) |
| `FINALLY` | A finalisation part | [Exceptions](../language/09-exceptions.md#finally) |
| `FOR` | A counted loop | [Statements](../language/06-statements.md#for) |
| `FORWARD` | A forward declaration | [Procedures](../language/07-procedures.md#forward) |
| `FROM` | An unqualified import | [Modules](../language/08-modules.md#from) |
| `GENERIC` | Reserved, not used | |
| `IF` | A conditional statement | [Statements](../language/06-statements.md#if) |
| `IMPLEMENTATION` | An implementation module | [Modules](../language/08-modules.md#implementation) |
| `IMPORT` | An import | [Modules](../language/08-modules.md#import) |
| `IN` | Set membership | [Expressions](../language/05-expressions.md#in) |
| `LOOP` | An endless loop | [Statements](../language/06-statements.md#loop) |
| `MOD` | The remainder of `DIV` | [Expressions](../language/05-expressions.md#mod) |
| `MODULE` | A module | [Modules](../language/08-modules.md#module) |
| `NOT` | Logical negation | [Expressions](../language/05-expressions.md#not) |
| `OF` | In `ARRAY`, `SET`, `CASE` | |
| `OR` | Logical or | [Expressions](../language/05-expressions.md#or) |
| `PACKEDSET` | A packed set type | [Types](../language/03-types.md#set-types) |
| `POINTER` | A pointer type | [Types](../language/03-types.md#pointer-types) |
| `PROCEDURE` | A procedure, a procedure type | [Procedures](../language/07-procedures.md#procedure) |
| `QUALIFIED` | Qualified exports | [Modules](../language/08-modules.md#qualified) |
| `RECORD` | A record type | [Types](../language/03-types.md#record-types) |
| `REM` | The remainder of truncating division | [Expressions](../language/05-expressions.md#rem) |
| `REPEAT` | A loop tested at its end | [Statements](../language/06-statements.md#repeat) |
| `RETRY` | Runs a body again after an exception | [Exceptions](../language/09-exceptions.md#retry) |
| `RETURN` | Ends a procedure | [Statements](../language/06-statements.md#return) |
| `SET` | A set type | [Types](../language/03-types.md#set-types) |
| `SHL` | Shift left | [Expressions](../language/05-expressions.md#shl) |
| `SHR` | Shift right | [Expressions](../language/05-expressions.md#shr) |
| `THEN` | In `IF` | [Statements](../language/06-statements.md#if) |
| `TO` | In `FOR` and `POINTER TO` | [Statements](../language/06-statements.md#for) |
| `TYPE` | Type declarations | [Declarations](../language/04-declarations.md#type) |
| `UNTIL` | The end of `REPEAT` | [Statements](../language/06-statements.md#repeat) |
| `VAR` | Variable declarations, variable parameters | [Declarations](../language/04-declarations.md#var) |
| `WHILE` | A loop tested at its start | [Statements](../language/06-statements.md#while) |
| `WITH` | Opens a record's fields | [Statements](../language/06-statements.md#with) |

## The structural words

These reserved words have no meaning in themselves. They mark the parts of declarations and statements.

### BEGIN

```
BEGIN statementSequence
```

Starts the statements of a module or procedure body, after its declarations. See [Procedures](../language/07-procedures.md#procedure) and [Modules](../language/08-modules.md#module).

### END

```
END [ name ]
```

Ends a construct: a body, a statement, a record, a class or a module. After a module, procedure or class, `END` is followed by its name. A module's `END Name` is followed by a full stop.

### THEN

```
IF condition THEN ...
ELSIF condition THEN ...
```

Separates the condition of `IF` or `ELSIF` from its statements. See [IF](../language/06-statements.md#if).

### ELSIF

```
ELSIF condition THEN statementSequence
```

A further condition of an `IF` statement. See [IF](../language/06-statements.md#if).

### ELSE

```
ELSE statementSequence
```

The last part of `IF`, `CASE` and `GUARD`, which runs when no other part does, and the default arm of a variant record. See [IF](../language/06-statements.md#if) and [CASE](../language/06-statements.md#case).

### DO

```
WHILE condition DO ...
FOR i := a TO b DO ...
WITH record DO ...
```

Introduces the statements of `WHILE`, `FOR`, `WITH` and a `GUARD` arm.

### TO

```
FOR i := first TO last ...
POINTER TO type
```

Separates the start and end values of a `FOR` loop, and follows `POINTER` in a pointer type. See [FOR](../language/06-statements.md#for) and [POINTER](../language/03-types.md#pointer).

### BY

```
FOR i := first TO last BY step DO ...
```

Specifies the step of a `FOR` loop, a constant that may be negative. See [FOR](../language/06-statements.md#for).

### OF

```
ARRAY index OF type
SET OF type
CASE expression OF ...
```

Introduces the element type of an array or set, and the arms of a `CASE` statement or variant part.

### UNTIL

```
REPEAT statementSequence UNTIL condition
```

Ends a `REPEAT` loop with its condition. See [REPEAT](../language/06-statements.md#repeat).

### GENERIC

`GENERIC` is reserved and has no meaning in this implementation. It cannot be used as an identifier.

## Words with a meaning in context

These words are ordinary identifiers except in the places listed.

| Word | Where | Described in |
|---|---|---|
| `CLASS` | A class declaration | [Classes](../language/10-classes.md#class) |
| `INHERIT` | A class's base class | [Classes](../language/10-classes.md#inherit) |
| `OVERRIDE` | A method that replaces an inherited one | [Classes](../language/10-classes.md#override) |
| `REVEAL`, `READONLY` | What others may use of a class | [Classes](../language/10-classes.md#reveal) |
| `TRACED` | A class whose objects the collector takes | [Classes](../language/10-classes.md#the-collector) |
| `INTERFACE`, `IMPLEMENTS` | COM interfaces, not used on ROSLIN | [Classes](../language/10-classes.md#what-is-ours) |
| `GUARD`, `AS` | The `GUARD` statement | [Classes](../language/10-classes.md#guard) |
| `SELF` | The object, in a class's procedure | [Classes](../language/10-classes.md#self) |
| `FUNC` | A function called as a statement | [Statements](../language/06-statements.md#func) |
| `EXTERNAL` | An external procedure | [Procedures](../language/07-procedures.md#external) |
| `MACRO` | A body in a definition module | [Procedures](../language/07-procedures.md#macro) |
| `OUT`, `INOUT` | Parameter modes | [Procedures](../language/07-procedures.md#parameters) |
| `UNSAFEGUARDED` | Before a module heading | [Modules](../language/08-modules.md#unsafeguarded), [Classes](../language/10-classes.md#unsafeguarded-modules) |
| `ASSERT` | A declaration | [Standard identifiers](../library/01-standard-identifiers.md#assert) |
| `VALUE`, `BIG`, `BITFIELDS` | Accepted in declarations without effect | |
| `__BUILTIN__`, `__INLINE__` | Between `PROCEDURE` and the procedure's name, accepted without effect | [Procedures](../language/07-procedures.md#procedure) |

## Predefined identifiers

These names are declared around every module. [Standard identifiers](../library/01-standard-identifiers.md) describes each.

| Kind | Names |
|---|---|
| Constants | `TRUE`, `FALSE`, `NIL`, `EMPTY` |
| Types | `ACHAR`, `ADDRESS`, `ADRCARD`, `ADRINT`, `BITSET`, `BITSET16`, `BOOL8`, `BOOLEAN`, `BYTE`, `BYTEBOOL`, `CARDINAL`, `CARDINAL8`, `CARDINAL16`, `CARDINAL32`, `CARDINAL64`, `CHAR`, `COMPLEX`, `DWORD`, `DWORDBOOL`, `INTEGER`, `INTEGER8`, `INTEGER16`, `INTEGER32`, `INTEGER64`, `LONGCARD`, `LONGCOMPLEX`, `LONGINT`, `LONGREAL`, `PROC`, `PROTECTION`, `QWORD`, `REAL`, `REAL32X4`, `REAL64X2`, `SHORTCARD`, `SHORTCOMPLEX`, `SHORTINT`, `SHORTREAL`, `UCHAR`, `WORD`, `WORDBOOL` |
| Procedures and functions | `ABS`, `ASSERT`, `CAP`, `CHR`, `CMPLX`, `CREATE`, `DEC`, `DESTROY`, `DISPOSE`, `DOT`, `ENTIER`, `EXCL`, `FAILED`, `FLOAT`, `FMA`, `HALT`, `HIGH`, `IM`, `INC`, `INCL`, `INT`, `ISMEMBER`, `LEN`, `LENGTH`, `LFLOAT`, `MAX`, `MIN`, `NEW`, `ODD`, `ORD`, `RE`, `SIZE`, `SUCCEEDED`, `SUM`, `TRUNC`, `TSIZE`, `VAL` |
| Compile-time names | `__LINE__`, `__FILE__`, `__FUNCTION__` |
| Modules provided by the compiler | `SYSTEM`, `COROUTINES` |

## Symbols

| Symbol | Meaning |
|---|---|
| `+` | Addition, union, sign |
| `-` | Subtraction, difference, negation |
| `*` | Multiplication, intersection; after a declared name, an export mark |
| `/` | Real division, symmetric difference |
| `&` | Logical and |
| `~` | Logical negation |
| `=` | Equal; in declarations, "is" |
| `#`, `<>` | Not equal |
| `<`, `<=`, `>`, `>=` | Comparisons |
| `:=` | Assignment |
| `^` | Dereference |
| `.` | Selection, qualification, the end of a module |
| `..` | A range |
| `,` | Separates items of a list |
| `;` | Separates statements and declarations |
| `:` | Separates names from types, labels from statements |
| `\|`, `!` | Separate the arms of `CASE`, `GUARD` and variant records |
| `(` `)` | Grouping, parameters, enumerations |
| `[` `]` | Indexes, subranges, attributes |
| `{` `}` | Constructors |
| `(*` `*)` | A comment |
| `//` | A comment to the end of the line |
| `<*` `*>` | A pragma |
| `%` | A conditional compilation directive |
| `'` `"` | String and character literals |
| `@` | Reserved |

## See also

- [Lexical elements](../language/01-lexical-elements.md)
- [Standard identifiers](../library/01-standard-identifiers.md)
