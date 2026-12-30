# Modules

A module is the unit from which Modula-2 programs are built. It groups declarations, controls which of them other modules can see, and may have a body that runs once when the program starts. This chapter describes the four kinds of module, imports and exports, and the order in which modules are initialised.

## Kinds of module

| Kind | Starts with | Contains |
|---|---|---|
| Program module | `MODULE Name;` | A main program. Its body runs last. |
| Definition module | `DEFINITION MODULE Name;` | The interface of a library module: what it exports |
| Implementation module | `IMPLEMENTATION MODULE Name;` | The code behind a definition module, and its initialisation |
| Local module | `MODULE Name;` inside another module or procedure | A part of a module with its own scope |

A program is one program module together with the definition and implementation modules that it imports, directly or through other modules.

### MODULE

```
MODULE Name [ [ priority ] ] ;
  { import }
  declarations
[ BEGIN
  statementSequence
[ EXCEPT
  statementSequence ]
[ FINALLY
  statementSequence ] ]
END Name .
```

Declares a program module. The body runs after the bodies of all the modules it imports. A program module has no definition module.

```modula2
MODULE Hello;
FROM STextIO IMPORT WriteString, WriteLn;
BEGIN
  WriteString("Hello"); WriteLn
END Hello.
```

The optional priority in square brackets is accepted and has no effect on ROSLIN.

#### Errors

- `module name mismatch: header 'A' vs END 'B'`
- `expected DEFINITION/IMPLEMENTATION/MODULE, found ...`, when the file does not start with a module heading

See also: [DEFINITION](#definition), [IMPLEMENTATION](#implementation).

### DEFINITION

```
DEFINITION MODULE Name ;
  { import }
  { CONST ... | TYPE ... | VAR ... | procedureHeading ; | classDecl ; }
END Name .
```

Declares the interface of a module. Everything it declares is exported: constants, types, variables, procedure headings and classes. A definition module has no body and no procedure bodies, except procedures marked `MACRO`.

```modula2
DEFINITION MODULE Queues;
TYPE Queue;
PROCEDURE New (): Queue;
PROCEDURE Put (q: Queue; n: INTEGER);
PROCEDURE Take (q: Queue): INTEGER;
PROCEDURE Length (q: Queue): CARDINAL;
END Queues.
```

A type declared as `TYPE Queue;` is opaque, and its details are given only in the implementation module. A variable declared in a definition module is a variable of the implementation module that other modules may read and assign.

Other modules import the module by the name in its heading, which must also be the file's name. [Source files and the search path](../guide/03-source-files.md) describes how the file is found.

See also: [Opaque types](03-types.md#opaque-types).

### IMPLEMENTATION

```
IMPLEMENTATION MODULE Name ;
  { import }
  declarations
[ BEGIN
  statementSequence
[ EXCEPT
  statementSequence ]
[ FINALLY
  statementSequence ] ]
END Name .
```

Provides the code of a module whose interface is in the definition module of the same name. It declares every procedure that the definition module lists, with a matching heading, and the full form of every opaque type. Everything declared in the definition module is visible in the implementation module without an import.

The body, if any, initialises the module. It runs once, before the body of any module that imports this one. The `FINALLY` part runs once when the program ends, and may have an `EXCEPT` part of its own.

```modula2
IMPLEMENTATION MODULE Queues;
TYPE Link = POINTER TO Node;
     Node = RECORD value: INTEGER; next: Link END;
     Queue = POINTER TO RECORD head, tail: Link; length: CARDINAL END;

PROCEDURE New (): Queue;
VAR q: Queue;
BEGIN NEW(q); q^.head := NIL; q^.tail := NIL; q^.length := 0; RETURN q END New;

(* Put, Take and Length follow *)

END Queues.
```

#### Errors

- `definition exports 'P' but implementation does not declare it`
- `implementation module name mismatch: file declares "A" but was imported as "B"`

See also: [DEFINITION](#definition).

### Local modules

```
MODULE Name ;
  { import }
  [ EXPORT [ QUALIFIED ] ident { , ident } ; ]
  declarations
[ BEGIN statementSequence ]
END Name ;
```

A local module is declared inside another module or procedure. It sees only the names that it imports from its surroundings, and its surroundings see only the names it exports. Its body runs when the enclosing module or procedure starts.

```modula2
MODULE Main;
FROM STextIO IMPORT WriteString, WriteLn;

MODULE Counter;
  EXPORT Next;
  VAR n: CARDINAL;
  PROCEDURE Next (): CARDINAL;
  BEGIN INC(n); RETURN n END Next;
BEGIN
  n := 0
END Counter;

BEGIN
  IF Next() = 1 THEN WriteString("first"); WriteLn END
END Main.
```

## Imports

### IMPORT

```
IMPORT Module { , Module } ;
IMPORT LocalName := Module ;
```

Makes the named modules available. Their exported names are then written qualified, as `Module.name`. The second form gives the module a different name in the importing module.

```modula2
IMPORT STextIO, SWholeIO;
IMPORT Str := Strings;
...
STextIO.WriteString("Length: ");
SWholeIO.WriteCard(Str.Length(s), 1)
```

Qualified names make it clear where each name comes from, and avoid clashes between modules that export the same name, such as `TextIO.WriteString` and `STextIO.WriteString`.

### FROM

```
FROM Module IMPORT ident { , ident } ;
FROM Module IMPORT * ;
```

Imports the named items of a module, which are then written without qualification. The form with `*` imports every name the module exports.

```modula2
FROM STextIO IMPORT WriteString, WriteLn;
FROM SYSTEM IMPORT ADR, ADDRESS;
```

A module may use both forms for the same module: `IMPORT Declaritive; FROM Declaritive IMPORT Event, Is;`.

#### Errors

- `module M not found: it is looked for beside the program as M/def and M/mod (or def.M and mod.M), then in the library`, when no definition module is found
- `'x' is not exported from module 'M'`
- `'x' is imported more than once`
- `unknown module 'M'`, when a qualified name uses a module that is not imported

## Exports

### EXPORT

```
EXPORT [ QUALIFIED ] ident { , ident } ;
```

Lists the names that a local module makes visible to its surroundings. With `QUALIFIED`, the names must be written as `Module.name` outside. In a definition module an `EXPORT` list is accepted but not needed, because the definition module exports everything it declares.

### QUALIFIED

The word in `EXPORT QUALIFIED` that makes exported names qualified. See [EXPORT](#export).

## The order of initialisation

When a program starts, the bodies of its modules run in an order that places each module after the modules it imports:

1. The modules that import nothing of the program's own run first.
2. Each module body runs after the bodies of the modules it imports.
3. The program module's body runs last.

If two modules import each other, their order is determined by the order of the imports, and neither should rely on the other's initialisation.

For example, suppose a program module `Main` imports `Log` and `Queues`, and `Queues` also imports `Log`. The arrows in the diagram point from a module to the modules it imports. `Log` initialises first, then `Queues`, then `Main`. The finalisers run in the order `Main`, `Queues`, `Log`.

```mermaid
flowchart LR
    Main["Main, program module"] --> Queues["Queues"]
    Main --> Log["Log"]
    Queues --> Log
    Queues --> Storage["Storage, library"]
```

When the program ends, normally, by `HALT` or by an unhandled exception, the `FINALLY` parts of the modules whose body began run in the reverse order. That of a module whose body was left by an exception runs too, so it cannot be sure that all of the body was done. The local modules of a module finish after it, the last first. `TERMINATION.IsTerminating()` is `TRUE` while they run.

```modula2
IMPLEMENTATION MODULE Log;
IMPORT SeqFile, TextIO;
FROM ChanConsts IMPORT OpenResults;
VAR cid: SeqFile.ChanId; res: OpenResults;
...
BEGIN
  SeqFile.OpenWrite(cid, "<Wimp$ScrapDir>.Log", SeqFile.write, res)
FINALLY
  SeqFile.Close(cid)              (* runs when the program ends *)
END Log.
```

## Other heading words

### UNSAFEGUARDED

```
UNSAFEGUARDED DEFINITION MODULE Name ;
```

May come before any module heading. It matters to a module with `TRACED` classes, which may then have other classes and addresses of `TRACED` objects too. See [Classes](10-classes.md#unsafeguarded-modules).

## See also

- [Source files and the search path](../guide/03-source-files.md)
- [Declarations and scope](04-declarations.md)
- [Exceptions and termination](09-exceptions.md)
