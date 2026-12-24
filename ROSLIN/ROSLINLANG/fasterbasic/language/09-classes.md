# Classes and objects

A **class** describes a kind of **object**: its fields, the code that creates it (the constructor), the code that destroys it (the destructor) and its **methods**, which are procedures and functions that belong to it. Objects are created with `NEW` and are used by reference, so two variables can refer to the same object. Classes can extend other classes and replace their methods.

## Declaring a class

A class is declared with one `CLASS` block, which contains all its fields and methods.

### CLASS

```
[ABSTRACT] CLASS Name [EXTENDS Parent]
    [PRIVATE | READONLY] field AS type
    ...
    CONSTRUCTOR(parameters)
        statements
    END CONSTRUCTOR
    DESTRUCTOR()
        statements
    END DESTRUCTOR
    [PRIVATE] METHOD Name(parameters) [AS type]
        statements
    END METHOD
    ABSTRACT METHOD Name(parameters) [AS type]
    ...
END CLASS
```

`CLASS` declares a class. Its body contains field declarations, at most one constructor, at most one destructor and any number of methods, in any order. No two fields may have the same name, and no two methods. A `CLASS` stands at the top level of the program, not in a procedure.

- A **field** is declared as `name AS type`, without `DIM`. Its type can be a number type, `STRING`, a `LIST`, a `HASHMAP`, a user-defined type or another class.
- Every field starts as 0, an empty string, or `NOTHING`.
- Class, field and method names are matched without regard to case.

```fasterbasic
CLASS Counter
    Count AS INTEGER

    CONSTRUCTOR()
        ME.Count = 0
    END CONSTRUCTOR

    METHOD Increment()
        ME.Count = ME.Count + 1
    END METHOD

    METHOD Value() AS INTEGER
        RETURN ME.Count
    END METHOD
END CLASS

DIM c AS Counter = NEW Counter()
c.Increment()
c.Increment()
PRINT c.Value()             ' prints 2
```

A field without a type, or any other line that is not a declaration, is an error.

Errors: `Expected class name after CLASS`, `Expected class name after EXTENDS`, `Expected AS after field name in CLASS declaration`, `Expected a field, METHOD, CONSTRUCTOR, DESTRUCTOR or END CLASS in a CLASS`, `Duplicate CLASS declaration`, `Parent CLASS not defined`, `This CLASS has a field of that name already`, `This CLASS has a METHOD of that name already`, `A CLASS has one CONSTRUCTOR: this is a second`, `A CLASS has one DESTRUCTOR: this is a second`.

See also: [CONSTRUCTOR](#constructor), [METHOD](#method), [NEW](#new), [TYPE](08-user-defined-types.md#type).

### CONSTRUCTOR

```
CONSTRUCTOR(parameters)
    statements
END CONSTRUCTOR
```

The constructor runs when an object is created with `NEW`. Its parameters are written as for a [procedure](05-procedures.md#parameters), `BYREF` and array parameters included. A class without a constructor is made as its parent is, with the arguments of the parent's constructor. When no parent has one either, `NEW` takes no arguments, and the fields are all zero or empty.

`END` in a constructor ends the program, as [END](04-control-flow.md#end) describes.

```fasterbasic
CLASS Account
    Owner AS STRING
    Balance AS DOUBLE
    CONSTRUCTOR(who AS STRING, opening AS DOUBLE)
        ME.Owner = who
        ME.Balance = opening
    END CONSTRUCTOR
END CLASS

DIM acc AS Account = NEW Account("Ada", 100)
PRINT acc.Owner; " has "; acc.Balance     ' Ada has 100
```

See also: [NEW](#new), [SUPER](#super).

### DESTRUCTOR

```
DESTRUCTOR()
    statements
END DESTRUCTOR
```

The destructor runs when an object is deleted with `DELETE`, or when the last reference to the object is removed. That happens when a variable is given another value, or when the procedure that the variable belongs to returns. Objects that still exist when the program ends have their destructors run then. A destructor runs once for each object, on the thread that removed the last reference. When the class extends another, its own destructor runs first and then its parent's, and so on up.

The variable of a `FOR EACH` still refers to the last object after the loop ends. Set it to `NOTHING` if that object should go.

`END` cannot be used in a destructor, and the compiler rejects it with `END cannot be used in a DESTRUCTOR`. If a destructor calls a procedure that contains `END`, the program stops with `Runtime error: END cannot be used in a DESTRUCTOR` and exit status 1.

```fasterbasic
CLASS Resource
    Name AS STRING
    CONSTRUCTOR(n AS STRING)
        ME.Name = n
    END CONSTRUCTOR
    DESTRUCTOR()
        PRINT "Releasing "; ME.Name
    END DESTRUCTOR
END CLASS

DIM r AS Resource = NEW Resource("buffer")
DELETE r                    ' prints Releasing buffer
```

Errors: `END cannot be used in a DESTRUCTOR`, `Expected DESTRUCTOR after END in a DESTRUCTOR`.

See also: [DELETE](#delete).

### METHOD

```
METHOD Name(parameters) [AS type]
    statements
END METHOD
```

A method is a procedure or function that belongs to the class. A method with `AS type` must return a value with `RETURN`, and a method without it must not. The empty brackets are needed even when there are no parameters.

`END` in a method ends the program, as [END](04-control-flow.md#end) describes. `RETURN` may appear in the middle of a method with statements after it, which never run.

The labels of a method are its own, as those of a [SUB](05-procedures.md#sub) are. `GOTO`, `GOSUB` and `ON` in it can name them, and a label outside the method gives the error `Undefined label in GOTO` or `Undefined label in GOSUB`.

The parameters of a method are written as for a [procedure](05-procedures.md#parameters), `BYREF` and array parameters included.

```fasterbasic
CLASS Rect
    W AS DOUBLE
    H AS DOUBLE
    METHOD Area() AS DOUBLE
        RETURN ME.W * ME.H
    END METHOD
    METHOD Grow(by AS DOUBLE)
        ME.W = ME.W + by
        ME.H = ME.H + by
    END METHOD
END CLASS

DIM r AS Rect = NEW Rect()
r.W = 2 : r.H = 3
r.Grow(1)
PRINT r.Area()              ' prints 12
```

Errors: `Expected method name after METHOD`, `METHOD must RETURN a value`, `METHOD cannot RETURN a value`, `RETURN value type is incompatible with method return type`.

See also: [ME](#me), [CLASS](#class), [SUPER](#super).

### ME

`ME` stands for the object whose method or constructor is running. Fields and other methods of the same object are accessed through it: `ME.Count`, `ME.Describe()`.

```fasterbasic
CLASS Greeter
    Name AS STRING
    METHOD Hello()
        PRINT "Hello from "; ME.Name
    END METHOD
    METHOD Twice()
        ME.Hello()
        ME.Hello()
    END METHOD
END CLASS

DIM g AS Greeter = NEW Greeter()
g.Name = "Ada"
g.Twice()
```

Errors: `Expected '=' in assignment`, `Expected field name after ME.`.

See also: [METHOD](#method), [CONSTRUCTOR](#constructor).

## Private and read-only parts

The whole program can use every field and method of an object, unless the class says otherwise with one of two words.

### PRIVATE

```
PRIVATE field AS type
PRIVATE METHOD Name(parameters) [AS type]
```

Only the constructor, the destructor and the methods of the class can use a private part, and those of the classes that [extend](#extends) it. They can use it in any object of the class, not only in `ME`. For all other code it is an error when the program is compiled: for the program itself, its procedures and workers, and the methods of other classes.

```fasterbasic
CLASS Safe
    PRIVATE Code AS INTEGER
    PRIVATE Tries AS INTEGER
    CONSTRUCTOR(n AS INTEGER)
        ME.Code = n
    END CONSTRUCTOR
    METHOD Opens(n AS INTEGER) AS INTEGER
        IF ME.TooMany() THEN RETURN 0
        ME.Tries = ME.Tries + 1
        RETURN n = ME.Code
    END METHOD
    PRIVATE METHOD TooMany() AS INTEGER
        RETURN ME.Tries >= 3
    END METHOD
END CLASS

DIM box AS Safe = NEW Safe(4711)
PRINT box.Opens(1); " "; box.Opens(4711)     ' prints 0 1
```

Here `PRINT box.Code` would give the error `'Code' is PRIVATE in CLASS Safe: only its METHODs, and those of a class that EXTENDS it, use it`.

A method that overrides a private one is private too, with or without the word. A child class cannot make private what its parent shows.

BCPL has the same word for a narrower rule: there, a private part is not for the classes that extend the class. What BASIC calls `PRIVATE` is `PROTECTED` in BCPL, and in Modula-2 it is a name that the class does not reveal.

Errors: `A part of a CLASS is PRIVATE or READONLY, and is marked once`, `PRIVATE, READONLY and ABSTRACT are not for a CONSTRUCTOR or a DESTRUCTOR`, `PRIVATE and READONLY are written before each part: PRIVATE name AS type`.

See also: [READONLY](#readonly), [METHOD](#method).

### READONLY

```
READONLY field AS type
```

The whole program can read a read-only field. Only the code that could use a private part can change it.

```fasterbasic
CLASS Till
    READONLY Total AS DOUBLE
    METHOD Take(amount AS DOUBLE)
        IF amount > 0 THEN ME.Total = ME.Total + amount
    END METHOD
END CLASS

DIM t AS Till
t.Take(2.5)
t.Take(4)
PRINT t.Total               ' prints 6.5
```

Outside the class `t.Total = 0` is an error, and so are `INC`, `SWAP`, `READ`, `INPUT` and every other statement that changes the field. It cannot be given to a `BYREF` parameter either.

An array, a list, a hashmap or a value of a `TYPE` in a read-only field cannot be changed through the field: `s.Items(1) = 5` and `s.Items.APPEND(5)` are errors. A list and a hashmap are references, though. After `l = s.Items`, the variable `l` has the same list, and `l.APPEND(5)` changes it. An object in a read-only field is always the same object, but its own fields can be changed as their class allows.

Errors: `READONLY is for a field: a METHOD cannot be given a value`.

See also: [PRIVATE](#private).

## Making objects

### NEW

```
NEW ClassName(arguments)
```

`NEW` creates an object of a class, runs its constructor with the arguments, and returns a reference to it. The brackets are needed even when there are no arguments.

```fasterbasic
DIM r AS Counter
r = NEW Counter()
DIM g AS Counter = NEW Counter()
DIM h AS Counter()                  ' the same as = NEW Counter()
```

Errors: `Expected class name after NEW`, `Expected ')' after NEW arguments`.

See also: [CONSTRUCTOR](#constructor), [NOTHING](#nothing), [DELETE](#delete).

### NOTHING

`NOTHING` is the reference to no object. Test for it with `IS NOTHING`.

`DIM a AS ClassName` creates an object at once if the class has no constructor, or one with no parameters, and is not [abstract](#abstract). If the constructor has parameters, the variable is `NOTHING` until an object is assigned to it. A variable declared with `GLOBAL` or `LOCAL` also starts as `NOTHING`.

```fasterbasic
GLOBAL a AS Counter
IF a IS NOTHING THEN PRINT "no counter yet"
```

Calling a method of `NOTHING`, or reading one of its fields, stops the program with a runtime error.

See also: [IS](03-expressions.md#is), [NEW](#new).

### DELETE

```
DELETE variable
```

`DELETE` destroys an object immediately. It runs the destructor, frees the object, and sets the variable to `NOTHING`. If another variable still refers to the object, reading a field or calling a method through it stops the program with an error such as `Runtime error: Field access on a deleted object at line 12 (field: Name)`.

You rarely need `DELETE`, because an object is freed when the last reference to it is removed. The exception is a group of objects that refer to each other. They are not freed until the program ends, unless you delete them or set one of the references to `NOTHING`.

```fasterbasic
DIM c AS Counter = NEW Counter()
c.Increment()
DELETE c
IF c IS NOTHING THEN PRINT "deleted"
```

Errors: `Expected variable name after DELETE`.

See also: [DESTRUCTOR](#destructor), [NOTHING](#nothing).

## References

Object variables hold references. Assigning one to another makes both refer to the same object.

```fasterbasic
DIM a AS Counter = NEW Counter()
DIM b AS Counter
b = a
b.Increment()
PRINT a.Value()             ' prints 1: a and b are one object
```

A parameter of a class type also receives a reference, so a procedure can change the caller's object.

## Inheritance

### EXTENDS

```
CLASS Child EXTENDS Parent
```

A class that **extends** another inherits all of its fields and methods, and may add more. A method of the same name as one in the parent **overrides** it, so calls go to the child's version, even through a variable declared as the parent class. This is called virtual dispatch. The child's version must have the same number of parameters as the parent's, each of the same type and `BYREF` where the parent's is, and must give a result of the same type.

```fasterbasic
CLASS Animal
    Name AS STRING
    CONSTRUCTOR(n AS STRING)
        ME.Name = n
    END CONSTRUCTOR
    METHOD Speak() AS STRING
        RETURN "..."
    END METHOD
END CLASS

CLASS Dog EXTENDS Animal
    CONSTRUCTOR(n AS STRING)
        SUPER(n)
    END CONSTRUCTOR
    METHOD Speak() AS STRING
        RETURN "Woof"
    END METHOD
END CLASS

DIM a AS Animal
a = NEW Dog("Rex")
PRINT a.Name; " says "; a.Speak()     ' Rex says Woof
```

A class may extend a class that itself extends another. The parent must be declared before the child in the program.

A child may declare a field of its parent's again with the same type, and it is the same field. With another type it is an error.

A variable of the parent class can be assigned to a variable of the child class, as in `DIM d AS Dog = a`. The program looks at the object when it does this. If it is not a `Dog`, or of a class that extends `Dog`, the program stops:

```
Runtime error: A Cat is not a Dog at line 12
```

The same is true wherever an object goes to a place of a child's class: an argument, the result of a function, a field, an element of an array or of a list, and a value out of a `LIST OF ANY` or a hashmap. A list is looked at when an element is read from it. `NOTHING` can go anywhere.

`TRY` does not catch this error. When the object may be of another class, test it with [IS](#testing-an-objects-class) first, or use `MATCH TYPE`, whose arms do both.

The diagram shows how a call of `a.Speak()` is resolved when `a` is declared as `Animal` but refers to a `Dog`.

```mermaid
flowchart TD
    call["a.Speak() is called"] --> obj["Find the object that a refers to"]
    obj --> cls["Its class is Dog"]
    cls --> has{"Does Dog define Speak?"}
    has -->|"yes"| dog["Run Dog's Speak"]
    has -->|"no"| parent["Look in the parent class, Animal"]
    parent --> animal["Run Animal's Speak"]
```

See also: [SUPER](#super), [MATCH TYPE](10-lists-and-hashmaps.md#match-type).

### ABSTRACT

```
ABSTRACT CLASS Name [EXTENDS Parent]
    ABSTRACT METHOD Name(parameters) [AS type]
    ...
END CLASS
```

An abstract class says what the classes that extend it have in common, and has no objects of its own. An abstract method is one line, with no statements and no `END METHOD`. Each class that extends the abstract one must have a method of that name, with the same parameters and result, unless it is abstract itself.

```fasterbasic
ABSTRACT CLASS Shape
    ABSTRACT METHOD Area() AS DOUBLE
    METHOD Describe() AS STRING
        RETURN "an area of " + STR$(ME.Area())
    END METHOD
END CLASS

CLASS Square EXTENDS Shape
    Side AS DOUBLE
    CONSTRUCTOR(s AS DOUBLE)
        ME.Side = s
    END CONSTRUCTOR
    METHOD Area() AS DOUBLE
        RETURN ME.Side * ME.Side
    END METHOD
END CLASS

DIM s AS Shape = NEW Square(3)
PRINT s.Describe()          ' prints an area of 9
```

`NEW Shape()` is an error. A variable, a field or an element of an array can be of an abstract class. It starts as `NOTHING`, and refers to an object of one of the other classes. An abstract class can have fields, a constructor, which the others call with `SUPER`, and methods with bodies, which can call the abstract ones. `IS` and `MATCH TYPE` can name it.

Errors: `CLASS C is ABSTRACT: it has no objects of its own, only those of the classes that EXTEND it`, `CLASS C has no METHOD NAME, which is ABSTRACT in CLASS P: write it, or make this an ABSTRACT CLASS`, `CLASS C has an ABSTRACT METHOD, NAME: it must be an ABSTRACT CLASS`, `An ABSTRACT METHOD is one line: it has no body and no END METHOD`, `SUPER.NAME is ABSTRACT in CLASS P: it has no body to call`.

See also: [EXTENDS](#extends), [NEW](#new).

### SUPER

```
SUPER(arguments)
SUPER.Method(arguments)
```

Inside a constructor, `SUPER(arguments)` runs the parent's constructor. It may only be the constructor's first statement; only comments may stand before it. A constructor without it does not run the parent's, even when the parent's has no parameters, and the parent's fields then stay 0, empty or `NOTHING`. Inside a method, `SUPER.Method(arguments)` calls the parent's version of a method that this class overrides.

```fasterbasic
CLASS Base
    METHOD Describe() AS STRING
        RETURN "a base object"
    END METHOD
END CLASS

CLASS Special EXTENDS Base
    METHOD Describe() AS STRING
        RETURN "a special version of " + SUPER.Describe()
    END METHOD
END CLASS

DIM s AS Special = NEW Special()
PRINT s.Describe()          ' a special version of a base object
```

Errors: `SUPER(...) may only be the first statement of a CONSTRUCTOR`, `Expected SUPER.Method(...)`.

See also: [EXTENDS](#extends), [CONSTRUCTOR](#constructor).

## Initialising with WITH

A `DIM` of one object can carry a `WITH` block, which sets fields and calls methods immediately after the object is created:

```fasterbasic
CLASS Engine
    Power AS INTEGER
    CONSTRUCTOR(p AS INTEGER)
        ME.Power = p
    END CONSTRUCTOR
END CLASS

CLASS Car
    Brand AS STRING
    Motor AS Engine
    CONSTRUCTOR(b AS STRING)
        ME.Brand = b
    END CONSTRUCTOR
END CLASS

DIM c AS Car("Volvo") WITH
    .Motor = NEW Engine(250)
END WITH
PRINT c.Brand; " "; c.Motor.Power
```

See [WITH](08-user-defined-types.md#with) for the full form.

## Testing an object's class

`object IS ClassName` gives 1 when the object is of that class, or of a class that extends it at any depth, and 0 otherwise. `NOTHING` is of no class.

```fasterbasic
CLASS Vehicle
END CLASS
CLASS Bicycle EXTENDS Vehicle
END CLASS
CLASS Tandem EXTENDS Bicycle
END CLASS

DIM v AS Vehicle = NEW Tandem()
PRINT v IS Vehicle; v IS Bicycle; v IS Tandem       ' prints 111
v = NEW Bicycle()
PRINT v IS Vehicle; v IS Bicycle; v IS Tandem       ' prints 110
IF NOT (v IS Tandem) THEN PRINT "One seat"
```

What stands before `IS` can be a variable, a field, an element of an array or a list, `ME`, or the result of a function. An element of a `LIST OF ANY` that is not an object gives 0.

To act on an object as its own class, use [MATCH TYPE](10-lists-and-hashmaps.md#match-type). Its `CASE ClassName` arms follow inheritance in the same way, and give the arm a variable of that class.

Errors: `IS works on an object, not on ...`, `IS needs the name of a CLASS or NOTHING: 'NAME' is not one`, `'NAME' is not a TYPE or a CLASS`.

See also: [IS](03-expressions.md#is).

## Arrays and lists of objects

```fasterbasic
DIM team(3) AS Animal
team(1) = NEW Dog("Rex")
team(2) = NEW Animal("Cat")
FOR i = 1 TO 2
    PRINT team(i).Speak()
NEXT i
```

`DIM team(3) AS Animal` makes no objects here, because the constructor of `Animal` has a parameter: each element is `NOTHING` until it is given one. For a class that needs no arguments, `DIM` makes an object in every element, as it does for a single variable.

A field of a class can be an array, declared in the constructor with `DIM ME.field(size)`, or a list declared as `field AS LIST OF type`.

## Objects and workers

A [worker](12-workers.md) can make objects of its own and use them as the program does. An object cannot be passed to a worker, sent in a message or returned from one, because two threads never share a value. Send its numbers and strings, or a [TYPE](08-user-defined-types.md#type) without objects in it, and make an object from them on the other side.

```fasterbasic
CLASS Tally
    Sum AS DOUBLE
    METHOD Add(n AS DOUBLE)
        ME.Sum = ME.Sum + n
    END METHOD
END CLASS

WORKER SumTo(last AS INTEGER) AS DOUBLE
    DIM t AS Tally              ' the worker's own object
    FOR i = 1 TO last
        t.Add(i)
    NEXT i
    RETURN t.Sum
END WORKER

f = SPAWN SumTo(100)
PRINT AWAIT f                   ' 5050
```

Errors: `A WORKER is given and gives numbers, strings and values of a TYPE`, `SEND sends numbers, strings and values of a TYPE`, `Runtime error: an object, a list or a hashmap cannot be copied for a worker`.

## See also

- [User-defined types](08-user-defined-types.md)
- [Lists and hashmaps](10-lists-and-hashmaps.md)
- [Procedures and functions](05-procedures.md)
