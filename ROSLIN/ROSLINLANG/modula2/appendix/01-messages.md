# Messages

This appendix lists the messages that a Modula-2 program can produce on ROSLIN, from the `*Modula2` command, the compiler, the run-time system and the IDE. Messages with a variable part show it in angle brackets.

## The command

These messages are written to the standard error stream.

| Message | Exit status | Meaning |
|---|---|---|
| `Syntax: Modula2 [-c] [-t] [-O0..3] <file> [<arguments>]` and the forms for [`-build` and `-app`](../guide/02-the-modula2-command.md) | 2 | No file was given |
| `Modula-2: <file> not found` | 1 | The file does not exist |
| `Modula-2: the program did not compile` | 1 | The compiler reported errors |
| `Modula-2: the program could not be started` | 1 | The compiled program could not be started, or the compiler stopped with an internal error |
| `Modula-2: the program stopped with signal <n> at &<address> (pc &<pc>)` | 1 | A memory fault (signal 11), bus error (7) or illegal instruction (4) |
| `Modula-2: the program stopped with an error` | 1 | An unhandled exception |
| `Escape` | 1 | The program called `HALT(-6)`; on ROSLIN the command has no other way to print this message |
| `Modula-2: internal error: <text>` | 1 | The compiler failed; this is printed before `the program could not be started` |
| `Modula-2: the program's code could not be made` | 1 | `-build` or `-app` could not write the compiled code |
| `Modula-2: the program could not be linked` | 1 | `-build` or `-app` could not make a program of the compiled code |
| `Modula-2: <file> could not be written: <reason>`, and the same with `made` or `copied` | 1 | A file of the program or the application could not be written |
| `Modula-2: an application's name is ! and one to nine letters or digits (!Hello), not <name>` | 1 | `-app` with a name that an application cannot have |
| `Modula-2: -target is wimp, taskwindow, graphtask or gamepane, not <target>` | 1 | `-app` with another word after `-target` |

With `-t` the command prints `Compiled in <n> ms (front end <m> ms)` on the program's output.

## Compile errors

Each error is printed as `<file>:<line>:<column>: error: <message>`, or without the column if it has none. At most 50 are printed, followed by `(more errors not shown)`.

### Errors of reading the file

| Message | Meaning |
|---|---|
| `unterminated %IF directive (missing %END)` | See [Conditional compilation](../language/02-conditional-compilation.md#directive-errors) |
| `unknown directive %<name>` | A `%` that does not start a directive |
| `read failed: <reason>` | The file could not be read |
| `module <name> not found: it is looked for beside the program as <name>/def and <name>/mod (or def.<name> and mod.<name>), then in the library` | No definition module of that name was found |
| `module name mismatch: file declares "<a>" but was imported as "<b>"` | The module's name and its file's name differ |
| `implementation module name mismatch: file declares "<a>" but was imported as "<b>"` | The same, for an implementation module |

### Common syntax errors

These name what was expected and what was found. [Lexical errors](../language/01-lexical-elements.md#lexical-errors) lists those of a token that cannot be read.

| Message | Typical cause |
|---|---|
| `expected MODULE, or DEFINITION or IMPLEMENTATION before it, found ...` | The file does not start with a module heading |
| `expected statement, found ...` | A stray word or symbol where a statement should start |
| `expected expression, found ...` | An operator with a missing operand |
| `expected type expression, found ...` | A type that is not a type |
| `module '<a>' ends with END <a>, and not END <b>` | The name after `END` is wrong |
| `procedure '<a>' ends with END <a>, and not END <b>` | The name after a procedure's `END` is wrong, often because an `END` is missing or one too many before it |
| `class '<a>' ends with END <a>, and not END <b>` | The name after a class's `END` is wrong |
| `INHERIT comes first in a class ...`, `REVEAL comes before ...` | See [CLASS](../language/10-classes.md#class) |
| `procedure '<p>' is ABSTRACT, and so has no body` | A body after an `ABSTRACT` heading |
| `typed CONST declarations ('name: type = value') are not supported: drop the type — it is inferred from the value` | `CONST x: T = v` |
| `VAR initializers ('= expr') are not supported: ...` | `VAR x: T = v` |
| `expected 'AS' after GUARD selector` | A `GUARD` statement without `AS` |
| `unterminated CLASS block` | A class with no `END` |
| `unterminated ASM block — expected END` | An `ASM` body with no `END` |

### Errors of meaning

| Message | Meaning |
|---|---|
| `unknown identifier '<x>'` | A name that is not declared or imported |
| `unknown type '<x>'`, `'<x>' is not a type` | A name used as a type that is not one |
| `unknown module '<m>'`, `'<m>' is not a module` | A qualified name with an unknown module |
| `'<x>' is not exported from module '<m>'` | An import of a name the module does not export |
| `'<x>' is already declared in this scope` | A name declared twice |
| `'<x>' is imported more than once` | A name imported twice |
| `the module '<M>' has no '<x>'` | `M.x` where the definition module of `M` has no `x` |
| `definition exports '<x>' but implementation does not declare it` | A procedure missing from an implementation module |
| `cyclic type definition: '<t>'` | A type that contains itself |
| `assignment types are not compatible` | See [Type compatibility](../language/03-types.md#type-compatibility) |
| `a multi-character string cannot be assigned to a CHAR` | A string assigned to a `CHAR` |
| `cannot assign to a constant` | A constant on the left of `:=` |
| `cannot assign to a CONST parameter` | An assignment to a `CONST` parameter |
| `VAR parameter requires a designator argument` | An expression for a `VAR` parameter |
| `condition must have BOOLEAN type` | An `IF`, `WHILE` or `UNTIL` condition that is not `BOOLEAN` |
| `arithmetic operators require numeric operands` | Arithmetic on a non-number |
| `logical operators require BOOLEAN operands`, `NOT requires a BOOLEAN operand` | Logic on a non-`BOOLEAN` |
| `bitwise operators require integer-family operands` | A bit operator on a non-whole number |
| `set operators require compatible set operands` | Sets of different base types |
| `set element type is incompatible with set base type` | An element of the wrong type in a set constructor |
| `indexing requires ARRAY or open ARRAY` | `[ ]` on a non-array |
| `array index must be ordinal` | An index of a non-ordinal type |
| `array index <k> out of bounds [<lo>..<hi>]` | A constant index outside the array |
| `value <n> is out of range <lo>..<hi> for the target type` | A constant too large for its type |
| `field selection requires RECORD or POINTER TO RECORD` | `.f` on a non-record |
| `record has no field '<f>'` | A field the record does not have |
| `'^' requires POINTER` | `^` on a non-pointer |
| `WITH requires a record or POINTER TO record designator` | `WITH` on a non-record |
| `CASE label type does not match scrutinee` | A label of the wrong type |
| `duplicate or overlapping CASE label` | Two arms with the same value |
| `FOR control variable must have ordinal type` | A `FOR` over a real variable |
| `FOR loop step must be a constant`, `FOR loop step must be non-zero` | A bad `BY` value |
| `RETURN requires a result expression` | A bare `RETURN` in a function |
| `RETURN expression only allowed in procedures with a result type` | `RETURN x` in a proper procedure |
| `RETURN expression type does not match procedure result type` | A result of the wrong type |
| `NIL is not a procedure and cannot be called` | A call of `NIL` |
| `Not yet implemented` | A call of `IOTRANSFER`, `ATTACH`, `DETACH`, `IsATTACHED`, `HANDLER`, `LISTEN`, `PROT`, `COROUTINEDONE` or `GetCurrentCoroutineId` |
| `'<b>' is not a class`, `unknown class '<b>'` | A bad `INHERIT` |
| `class '<c>' has no variable or procedure '<x>'` | A name that the class does not have |
| `'<x>' is not in the REVEAL list of class '<c>', so ...` | A name that is the class's own, used outside it. See [REVEAL](../language/10-classes.md#reveal) |
| `'<x>' is READONLY in class '<c>': ...` | A change to a variable that others may only read |
| `'<x>' belongs to class '<c>' and not to an object: write <c>.<x>` | A class's constant or type reached through an object |
| `'<x>' is a variable of the objects of class '<c>', ...` | A variable reached through the class |
| `class '<c>' is ABSTRACT: it has no objects of its own` | `CREATE` of an abstract class: name a class that inherits it |
| `class '<b>' inherits a procedure '<p>' from '<c>': write OVERRIDE to replace it` | Two procedures of one name |
| `OVERRIDE of '<p>' must have the parameters and result that it has in class '<c>'` | A heading that differs |
| `nothing for '<p>' to OVERRIDE: ...` | No procedure of that name is inherited |
| `class '<b>' inherits the name '<x>' from '<c>', so it is taken` | A variable, constant or type with an inherited name |
| `class '<b>' inherits '<c>', which is declared after it: put '<c>' first` | Classes in the wrong order |
| `class '<b>' is TRACED and class '<c>' is not TRACED: neither can inherit the other` | Neither kind inherits the other |
| `class '<c>' is not TRACED and others in this module are: ...` | See [UNSAFEGUARDED modules](../language/10-classes.md#unsafeguarded-modules) |
| `class '<c>' is TRACED: the collector takes its objects, ...` | `DESTROY` or `DISPOSE` of one |
| `class '<c>' is in a procedure: a class is declared in a module` | A class in the wrong place |
| `an object of class '<c>' may be no '<b>': GUARD finds out` | An assignment from a class to one that inherits it |
| `an object of class '<c>' is no '<b>': ...`, `an object of class '<c>' is never one of class '<b>': ...` | Classes that are not related |
| `a VAR parameter of class '<c>' takes a variable of that class, ...` | See [Comparing and assigning](../language/10-classes.md#comparing-and-assigning) |
| `SELF is the object itself and cannot be changed` | An assignment to `SELF` |
| `'<x>' is a procedure of a class: it is not a value` | A class's procedure for a procedure variable |
| `'<x>' is a procedure of a class: call it, with a list of parameters, which may be ()` | A function of a class without its list |
| `the procedure has no result, so its call is a statement and has no value` | A proper procedure in an expression |
| `'<x>' is a constant, and cannot be assigned to` | Also a type, class or procedure on the left of `:=` |
| `'<x>' is a variable of the object, and cannot control a FOR statement: ...` | Also a field of a `WITH` |
| `'<x>' is declared already: it is a parameter of the procedure` | A variable with a parameter's name |
| `procedure '<p>' of class '<c>' has no body` | A heading alone in a program or implementation module |
| `class '<c>' is not ABSTRACT, and leaves the abstract procedure '<p>' of class '<b>' without a body` | One procedure more to `OVERRIDE` |
| `an open array of open arrays is not supported: ...` | `ARRAY OF ARRAY OF T` as a parameter's type |
| `the heading of procedure '<p>' is not as it is in the definition part of class '<c>'`, `procedure '<p>' of class '<c>' is not in the implementation part` | The two parts of a class differ |
| `GUARD selector must be an object reference` | `GUARD` on a non-object |
| `GUARD arm type must be a class` | A `GUARD` arm with a non-class type |
| `GUARD arm type is unrelated to the selector's class` | A `GUARD` arm of an unrelated class |
| `cannot call a procedure value (procedure pointer) that takes a record larger than 16 bytes by value: ...` | See [Procedure values](../language/07-procedures.md#procedure-values) |

### Errors in calls of standard procedures

| Message | Procedure |
|---|---|
| `ABS expects 1 argument` | `ABS` |
| `INC expects 1 or 2 arguments`, `DEC expects 1 or 2 arguments` | `INC`, `DEC` |
| `INCL expects 2 arguments`, `INCL requires a SET variable designator` | `INCL`, `EXCL` |
| `INCL element type is incompatible with the set's base type` | `INCL`, `EXCL` |
| `NEW requires a pointer argument`, `NEW requires a POINTER or class argument` | `NEW`, `DISPOSE`, `DESTROY` |
| `HALT expects 0 or 1 arguments` | `HALT` |
| `ASSERT expects 1 or 2 arguments` | `ASSERT` |
| `MIN expects 1 argument`, `builtin type argument must name a type` | `MIN`, `MAX` |
| `SIZE requires a type name or a variable` | `SIZE`, `TSIZE`, `TBITSIZE` |
| `CMPLX expects 2 arguments`, `RE/IM expects 1 argument` | `CMPLX`, `RE`, `IM` |
| `ISMEMBER requires two arguments` | `ISMEMBER` |
| `SUM requires a SIMD vector argument`, `DOT requires two vectors of the same type`, `FMA requires three vectors of the same type` | `SUM`, `DOT`, `FMA` |
| `NEWPROCESS expects 4 arguments (proc, workspace, size, VAR cor)` | `NEWPROCESS` |
| `NEWCOROUTINE expects 4 or 5 arguments` | `NEWCOROUTINE` |
| `TRANSFER expects 2 arguments (VAR from, to)` | `TRANSFER` |
| `CURRENT expects no arguments` | `CURRENT` |
| `ADDADR/SUBADR expect 2 arguments`, `DIFADR expects 2 arguments`, `MAKEADR expects at least 1 argument` | Address procedures |
| `SHIFT expects 2 arguments`, `ROTATE expects 2 arguments` | `SHIFT`, `ROTATE` |
| `THROW requires one argument` | `THROW` |

### Warnings

| Message | Meaning |
|---|---|
| `unknown pragma: <*<text>*>` | A pragma that the compiler does not know |

A warning is printed only when the compilation also has an error. It has the form `<file>:<line>: warning: <message>`.

## Run-time messages

An unhandled exception prints one line before the command's message:

```
unhandled exception in <module>: <description>[: <message>]
unhandled exception in <module> (finalization): <description>[: <message>]
```

| Description | Exception |
|---|---|
| `M2EXCEPTION.indexException` | An array index out of range. Message `array index out of range`. |
| `M2EXCEPTION.caseSelectException` | A `CASE` with no matching label. Message `CASE selector matched no label`. |
| `M2EXCEPTION.invalidLocation` | A `NIL` pointer dereferenced. Message `M2 exception`. |
| `M2EXCEPTION.wholeDivException` | A whole number divided by zero. Message `division by zero`. |
| `M2EXCEPTION.<name>` | Another language exception, raised by `SYSTEM.THROW` |
| `failed ASSERT` | An `ASSERT` whose condition was `FALSE` |
| `M2OOEXCEPTION.guardException` | A `GUARD` with no matching arm. Message `GUARD matched no arm, and it has no ELSE`. |
| `M2OOEXCEPTION.emptyException` | An object was needed, and the variable is `EMPTY`. Message `the object is EMPTY`. |
| `M2OOEXCEPTION.abstractException` | An abstract procedure called from a class's `BEGIN` or `FINALLY` part |
| `source <s> number <n>` | An exception from `EXCEPTIONS.RAISE`, a library module or a SWI |

### Library messages

| Message | Raised by |
|---|---|
| `sqrt: negative argument` | `RealMath.sqrt`, `LongMath.sqrt` |
| `ln: negative or zero argument` | `RealMath.ln`, `LongMath.ln` |
| `arcsin: argument is not in range -1.0 .. 1.0` | `RealMath.arcsin`, `LongMath.arcsin` |
| `arccos: argument is not in range -1.0 .. 1.0` | `RealMath.arccos`, `LongMath.arccos` |
| `power: negative or zero base` | `RealMath.power`, `LongMath.power` |
| `round: integer overflow` | `RealMath.round`, `LongMath.round` |
| `ComplexMath.arg: zero argument` | `ComplexMath.arg` |
| `LongComplexMath.arg: zero argument` | `LongComplexMath.arg` |
| `LowReal.lowException`, `LowLong.lowException` | `LowReal.trunc`, `LowLong.trunc` |
| `WholeConv.Exception` | `WholeConv.ValueInt`, `WholeConv.ValueCard` |
| `RealConv.Exception` | `RealConv.ValueReal` |
| `Storage.DEALLOCATE: first argument is NIL` | `Storage.DEALLOCATE` |
| `Semaphores.Claim: would block (no Processes scheduler)` | `Semaphores.Claim` |
| `Semaphores.Create: out of memory` | `Semaphores.Create` |
| `No current exception`, `Not general user exception source` | `GeneralUserExceptions.GeneralException` |
| `SWI name not known: <name>` | `SWI.CallName`, `SWI.XCallName`, `SWI.Number` |
| `SWI: no SWI handler (not in the box)` | A SWI with no SWI layer |
| `SWI.Str: no memory in the dynamic area` | `SWI.Str` |
| The RISC OS error's text | `SWI.Call`, `SWI.CallName` |

### The game pane

| Message | Meaning |
|---|---|
| `GamePane: this program is not in a game pane: drag it onto !GamePane or !GraphTask` | Printed by `GamePane.Attach` outside a pane |

## The IDE

[The Modula-2 IDE](../guide/04-the-ide.md#messages) lists the IDE's status messages.

## See also

- [The Modula2 command](../guide/02-the-modula2-command.md)
- [Exceptions and termination](../language/09-exceptions.md)
