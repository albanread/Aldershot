# Classes

A class is a type whose values are references to objects. An object has variables, as a record has fields, and procedures, which run with the object as their own. A class can inherit another class: it then has all that class has, adds to it, and may replace some of its procedures.

Classes here are those of ISO/IEC 10514-3, the object-oriented extension of Modula-2. [What is ours](#what-is-ours) lists the few places where this compiler allows more than the standard or had to choose.

There are two kinds of class. The objects of a `TRACED` class are the collector's: it takes them when nothing refers to them any more. The objects of any other class are the program's to give back, with `DESTROY`.

## Declaring a class

### CLASS

```
[ TRACED ] [ ABSTRACT ] CLASS Name ;
  [ INHERIT ClassName ; ]
  [ REVEAL [ READONLY ] ident { , [ READONLY ] ident } ; ]
  { CONST { constantDeclaration ; }
  | TYPE { typeDeclaration ; }
  | VAR { variableDeclaration ; }
  | [ OVERRIDE | ABSTRACT ] PROCEDURE heading ; [ body ; ] }
  [ BEGIN statementSequence [ EXCEPT statementSequence ] ]
  [ FINALLY statementSequence [ EXCEPT statementSequence ] ]
END Name ;
```

Declares a class. It stands where a `TYPE` or `PROCEDURE` declaration may stand, in a module or a local module, but not in a procedure.

```modula2
TRACED CLASS Animal;
  REVEAL Init, Legs, Speak;
  VAR legs: INTEGER;
  PROCEDURE Init (n: INTEGER); BEGIN legs := n END Init;
  PROCEDURE Legs (): INTEGER; BEGIN RETURN legs END Legs;
  PROCEDURE Speak; BEGIN WriteString("...") END Speak;
BEGIN
  legs := 4
END Animal;
```

- `VAR` declares the variables. Each object has its own.
- `PROCEDURE` declares a procedure of the class. Within it the class's own names are visible as they are. It can call the ones declared after it, and other classes' in the module, without `FORWARD`.
- A class's procedure is called and nothing else: it cannot be put in a procedure variable or passed as a parameter.
- An object's variable cannot control a `FOR`.
- `CONST` and `TYPE` declare names that belong to the class. Outside it they are written with the class's name: `Board.size`.
- The `BEGIN` and `FINALLY` parts are for [making an object and seeing it off](#making-objects).
- No name is declared twice in a class, and a name that is inherited is taken.
- `INHERIT` and `REVEAL` come first, in that order. The rest may come in any order, and more than once.
- `TRACED` comes before `ABSTRACT`.

### SELF

Inside a class's procedure, `SELF` is the object that the procedure was called on. `SELF.legs` is the same as `legs`, and is of use when a parameter has the same name. `SELF` cannot be assigned to.

```modula2
CLASS Box;
  VAR w, h: INTEGER;
  PROCEDURE Set (w, h: INTEGER); BEGIN SELF.w := w; SELF.h := h END Set;
END Box;
```

### FORWARD

```
CLASS Name ; FORWARD ;
```

Says that a class of this name comes later in the module, so that others may have variables of it before then. The words before `CLASS` are the same in both places. A class can always name itself.

## What others see

### REVEAL

```
REVEAL [ READONLY ] ident { , [ READONLY ] ident } ;
```

The names that the rest of the program may use through an object. All the others are the class's own: only its procedures, and those of the classes that inherit it, can use them. `READONLY` before a variable lets others read it and not change it.

```modula2
TRACED CLASS Till;
  REVEAL READONLY total, Take;
  VAR total, turns: INTEGER;
  PROCEDURE Take (n: INTEGER); BEGIN INC(total, n); INC(turns) END Take;
END Till;
...
t.Take(5); n := t.total;      (* allowed *)
t.total := 0;                 (* an error: it is READONLY *)
n := t.turns                  (* an error: it is not revealed *)
```

A list names only what its own class declares. What a class it inherits revealed stays revealed. A procedure that overrides a revealed one is revealed too. An enumeration in the list reveals its values with it.

`READONLY` is for a variable whose value is a record or an array too: no part of it can be changed from outside, through `WITH` or as a `VAR` parameter either. If it refers to an object, the variable is protected and that object is not.

A class with no list reveals nothing if it is `TRACED`, and everything if it is not.

## Objects

A variable of a class holds a reference to an object, or [`EMPTY`](#empty). Assignment copies the reference, and not the object.

### CREATE

```
CREATE ( object [ , ClassName ] )
```

Makes an object and puts its reference in the variable. The object is of the variable's class or, if a class is named, of that one, which must be a class that inherits the variable's. If there is no memory for it the variable is `EMPTY`.

```modula2
VAR a: Animal;
...
CREATE(a);
CREATE(a, Dog);
IF a = EMPTY THEN (* there was no room *) END
```

### DESTROY

```
DESTROY ( object )
```

Gives the object back, and makes the variable `EMPTY`. Other variables that referred to it must not be used after this. It is an error for a `TRACED` class, whose objects the collector takes.

`NEW(object)` and `DISPOSE(object)` do the same as `CREATE` and `DESTROY`, except that `DISPOSE` of `EMPTY` does nothing, where `DESTROY` raises an exception.

### EMPTY

The reference to no object. `NIL` is the same value, and may be written for it. It can be assigned to and compared with a variable of any class. A variable of a class is `EMPTY` before anything is put in it, in a procedure too. To use a variable or procedure of `EMPTY` raises `emptyException`.

### Comparing and assigning

`=` and `#` tell whether two references are to the same object. The two classes must be the same, or one must inherit the other.

A variable of a class takes objects of that class and of any that inherits it. The other way needs [`GUARD`](#guard). A `VAR` parameter takes a variable of exactly its own class, because the procedure may put any object of that class in it.

## Making objects

The statements after `BEGIN` in a class run for each new object, and those after `FINALLY` when it goes.

```modula2
CLASS Log;
  VAR file: SeqFile.ChanId; lines: CARDINAL;
  PROCEDURE Write (s: ARRAY OF CHAR);
  ...
BEGIN
  SeqFile.OpenWrite(file, "Log", SeqFile.write + SeqFile.old, res)
FINALLY
  SeqFile.Close(file)
END Log;
```

- A new object's variables are zero, and its references `EMPTY`, before any of its parts runs.
- The `BEGIN` part of the class that is inherited runs first, and the object's own last. The `FINALLY` parts run the other way.
- A part, and the procedures it calls, see an object of the class whose part it is. So a `BEGIN` part never calls a procedure of a class that has yet to be made.
- Either part may have an `EXCEPT` part, as a procedure may. An exception that leaves the `FINALLY` part of an object that is not `TRACED` goes on to the program after the other `FINALLY` parts have run, and the object is gone. If an exception leaves a `BEGIN` part there is no object: the `FINALLY` parts of the classes already made are run, the variable is `EMPTY`, and the exception goes on to the program.

A definition module's class has no `BEGIN` or `FINALLY`: they are in its implementation.

## Inheriting

### INHERIT

```
INHERIT ClassName ;
```

The class has all that the other class has, and adds its own. A class inherits one class at most, which is declared before it. `ClassName` may be a name from another module, or a `TYPE` that is equal to a class. A `TRACED` class inherits `TRACED` ones, and the rest inherit the rest.

```modula2
TRACED CLASS Dog;
  INHERIT Animal;
  OVERRIDE PROCEDURE Speak; BEGIN WriteString("Woof") END Speak;
END Dog;

VAR a: Animal; d: Dog;
...
CREATE(d);
a := d;
a.Speak          (* Woof: the object's class says which *)
```

### OVERRIDE

```
OVERRIDE PROCEDURE heading ; body ;
```

Replaces a procedure that is inherited. The parameters and the result have exactly the types that they have in the procedure it replaces: a class that inherits the one there will not do. Every call through an object runs the procedure of the object's own class, whatever the class of the variable.

The procedure that was replaced can still be called from the class, by the name of the class it is from:

```modula2
OVERRIDE PROCEDURE Speak; BEGIN Animal.Speak; WriteString("Woof") END Speak;
```

### ABSTRACT

```
ABSTRACT CLASS Name ; ... END Name ;
ABSTRACT PROCEDURE heading ;
```

An abstract class has no objects: it says what the classes that inherit it have in common. An abstract procedure has no body, and each class that is not abstract must override it. A class with an abstract procedure is abstract.

```modula2
ABSTRACT CLASS Shape;
  ABSTRACT PROCEDURE Area (): INTEGER;
END Shape;

CLASS Square;
  INHERIT Shape;
  VAR side: INTEGER;
  OVERRIDE PROCEDURE Area (): INTEGER; BEGIN RETURN side * side END Area;
END Square;
```

## Which class an object is of

### ISMEMBER

```
ISMEMBER ( one , other ) : BOOLEAN
```

`TRUE` if the first is of the second's class or of one that inherits it. Each is an object or the name of a class. `EMPTY` is of no class, so that `ISMEMBER(EMPTY, Dog)` is `FALSE`.

```modula2
IF ISMEMBER(a, Dog) THEN WriteString("a dog") END
```

### GUARD

```
GUARD expression AS
  [ ident ] : ClassName DO statementSequence
  { | [ ident ] : ClassName DO statementSequence }
[ ELSE statementSequence ]
END
```

Runs the first arm whose class the object is of. In that arm the name before the colon is the object as one of that class, so that what the class adds can be used. The name cannot be assigned to.

```modula2
GUARD s AS
  q: Square DO WriteInt(q.side, 1)
| c: Circle DO WriteInt(c.radius, 1)
ELSE
  WriteString("another shape")
END
```

Put a class before the one it inherits, since the first that fits is taken. If none fits, or the object is `EMPTY`, the `ELSE` part runs; with no `ELSE`, `guardException` is raised.

## The collector

The collector finds the objects of `TRACED` classes that nothing refers to and uses their memory again. It runs by itself now and then while a program makes objects, and a program need do nothing about it. Two objects that refer only to each other go too.

It knows the references in module variables, in procedures' variables, in objects, in coroutines, and in what `NEW` and `CREATE` made. It does not look in memory that a program gets from `Storage.ALLOCATE` itself, or that it hands to RISC OS: keep a reference to the object in a variable as well.

It may keep an object a while after the last reference has gone, if the address is still lying in memory that a procedure used. So do not count on the moment when an object goes.

The [`Collector`](../library/08-exceptions-and-storage.md#collector) module runs the collector when asked, and says how much is in use.

### UNSAFEGUARDED modules

```
UNSAFEGUARDED [ IMPLEMENTATION | DEFINITION ] MODULE Name ;
```

A module with `TRACED` classes cannot declare other classes, or turn a `TRACED` object into an `ADDRESS` or back, unless it begins with `UNSAFEGUARDED`. The word tells the reader that this module can break the collector's rules.

## Classes and modules

A class in a definition module says what it has, with procedures' headings only. The implementation module declares it again, with the bodies.

```modula2
DEFINITION MODULE Accounts;
TRACED CLASS Account;
  REVEAL READONLY balance, Pay;
  VAR balance: INTEGER;
  PROCEDURE Pay (pence: INTEGER);
END Account;
END Accounts.

IMPLEMENTATION MODULE Accounts;
TRACED CLASS Account;
  VAR turns: INTEGER;                  (* this module's own *)
  PROCEDURE Pay (pence: INTEGER);
  BEGIN INC(balance, pence); INC(turns) END Pay;
END Account;
END Accounts.
```

- The implementation has the same words before `CLASS`, and every procedure that is not abstract.
- `INHERIT`, `REVEAL` and `ABSTRACT` procedures belong in the definition. The variables, constants and types there are not repeated.
- What the implementation adds, other modules cannot see, and neither can classes elsewhere that inherit this one.

## Exceptions

`M2OOEXCEPTION` has the exceptions of classes.

| Exception | Raised when |
|---|---|
| `emptyException` | A variable or procedure of `EMPTY` is used, or `EMPTY` is destroyed |
| `abstractException` | A `BEGIN` or `FINALLY` part calls an abstract procedure, for which there is no body yet, or no longer |
| `guardException` | No arm of a `GUARD` fits, and it has no `ELSE` |
| `immutableException` | Never here: a change to a `READONLY` variable is found when the program is compiled |

```modula2
FROM M2OOEXCEPTION IMPORT IsM2OOException, M2OOException, emptyException;
...
EXCEPT
  IF IsM2OOException() & (M2OOException() = emptyException) THEN RETURN END
END Try;
```

`M2OOException` raises an exception of its own if the current one is not of classes, so ask `IsM2OOException` first.

## What is ours

- A class that is not `TRACED` and has no `REVEAL` list hides nothing. The standard hides everything.
- A module needs `UNSAFEGUARDED` for such classes only if it has `TRACED` ones too. The standard always asks for it.
- A `TRACED` class may have a `FINALLY` part. It runs after the collector has found that nothing refers to the object: some time later, in no order, and perhaps not at all if the program ends first. If it puts the object in a variable the object lives on, and the part does not run for it again. An exception in it is lost. The standard has none.
- An implementation may repeat the definition's `INHERIT`, variables and `REVEAL`, if they are the same.
- `NEW` and `DISPOSE` work on objects, and `NEW(object, ClassName)` too.
- A local module counts by itself when it is asked whether a module has both kinds of class.
- In a `GUARD`, the colon may be left out when there is no name.
- `IMPLEMENTS`, `INTERFACE` and `CLASS PROCEDURE` are for the compiler's other systems, and are of no use on ROSLIN.

## See also

- [Statements](06-statements.md#guard)
- [Types](03-types.md#class-types)
- [Messages](../appendix/01-messages.md)
- [The example programs](../guide/09-examples.md)
