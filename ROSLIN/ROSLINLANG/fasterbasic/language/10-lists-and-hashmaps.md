# Lists and hashmaps

FasterBASIC has two collection types besides arrays. A **list** is an ordered sequence of values that grows and shrinks. A **hashmap** is a table that finds a value by a string key. Both are held by reference. This chapter describes how to create and use them, and `MATCH TYPE`, which acts on each element of a mixed list by its type. Every list and hashmap routine has its own entry in [list and hashmap routines](../library/07-collection-methods.md).

## Lists

### LIST

```
DIM name AS LIST OF type [= LIST(value, value, ...)]
LIST(value, value, ...)
LIST()
```

A list variable is declared `AS LIST OF type`, where the type is `INTEGER`, `LONG`, `DOUBLE`, `SINGLE`, `STRING`, a class name, or `ANY`. A `LIST OF ANY` holds values of mixed types, and remembers each element's type.

`LIST(...)` creates a new list containing the given values. `LIST()` creates an empty one.

```fasterbasic
DIM numbers AS LIST OF INTEGER = LIST(10, 20, 30)
DIM names AS LIST OF STRING = LIST("Ada", "Alan")
DIM mixed AS LIST OF ANY = LIST(42, "hello", 3.5)
DIM later AS LIST OF DOUBLE = LIST()
```

Errors: `Expected ')' after LIST elements`.

See also: [list routines](../library/07-collection-methods.md#list-routines), [MATCH TYPE](#match-type).

### Positions

List positions count from 1. Position 1 is the head, and the last position is the list's length.

```fasterbasic
DIM d AS LIST OF STRING = LIST("first", "second", "third")
PRINT d.GET(1); " ... "; d.GET(d.LENGTH())   ' first ... third
```

See also: [GET](../library/07-collection-methods.md#get), [INSERT](../library/07-collection-methods.md#insert).

### Using a list

Most work on a list is done with methods, written after a dot.

```fasterbasic
DIM q AS LIST OF STRING = LIST()
q.APPEND("first")
q.APPEND("second")
q.PREPEND("zeroth")
PRINT q.LENGTH()            ' 3
PRINT q.GET(2)              ' first
PRINT q.JOIN(", ")          ' zeroth, first, second
x$ = q.SHIFT()              ' removes and returns "zeroth"
PRINT q.CONTAINS("second")  ' 1
```

Many of the methods can also be written as functions with the list as the first argument: `LENGTH(q)`, `HEAD(q)`, `CONTAINS(q, "first")`.

See also: [list routines](../library/07-collection-methods.md#list-routines).

### Walking a list

[FOR EACH](04-control-flow.md#for-each) visits the elements in order:

```fasterbasic
DIM numbers AS LIST OF INTEGER = LIST(3, 1, 2)
FOR EACH n IN numbers
    PRINT n
NEXT n
```

See also: [FOR EACH](04-control-flow.md#for-each).

### Lists in classes

A class field can be a list, declared `items AS LIST OF type`. It starts empty.

```fasterbasic
CLASS Basket
    Items AS LIST OF STRING
    METHOD Add(item AS STRING)
        ME.Items.APPEND(item)
    END METHOD
END CLASS

DIM b AS Basket = NEW Basket()
b.Add("bread")
b.Add("milk")
PRINT b.Items.JOIN(", ")    ' bread, milk
```

See also: [CLASS](09-classes.md#class), [APPEND](../library/07-collection-methods.md#append).

## Acting on an element's type

A `LIST OF ANY` can hold values of different types. `MATCH TYPE` determines the type of one of them.

### MATCH TYPE

```
MATCH TYPE element
    CASE INTEGER name%
        statements
    CASE LONG name&
        statements
    CASE DOUBLE name#
        statements
    CASE SINGLE name!
        statements
    CASE STRING name$
        statements
    CASE LIST name
        statements
    CASE ClassName name
        statements
    CASE OBJECT name
        statements
    CASE ELSE
        statements
END MATCH
```

`MATCH TYPE` examines the type of an element of a `LIST OF ANY`, or of an object, and runs the first arm whose type matches. The arm's variable is set to the value, with that type, for the arm's statements. Only one arm runs.

- A class arm matches objects of that class and of classes that extend it. Put arms for more specific classes before arms for their parents.
- `CASE OBJECT` matches any object.
- `CASE ELSE` matches anything else, and must be the last arm.
- The variable's suffix must agree with the type, so `CASE INTEGER s$` is an error.
- The block ends with `END MATCH` or `ENDMATCH`.

```fasterbasic
DIM items AS LIST OF ANY = LIST(42, "hello", 3.5)
FOR EACH e IN items
    MATCH TYPE e
        CASE INTEGER n%
            PRINT "integer "; n%
        CASE STRING s$
            PRINT "string "; s$
        CASE DOUBLE d#
            PRINT "double "; d#
    END MATCH
NEXT e
```

Objects of different classes can be distinguished in the same way:

```fasterbasic
CLASS Animal
    Name AS STRING
    CONSTRUCTOR(n AS STRING)
        Name = n
    END CONSTRUCTOR
END CLASS

CLASS Dog EXTENDS Animal
    CONSTRUCTOR(n AS STRING)
        SUPER(n)
    END CONSTRUCTOR
END CLASS

DIM zoo AS LIST OF ANY = LIST(NEW Dog("Rex"), NEW Animal("Generic"))
FOR EACH e IN zoo
    MATCH TYPE e
        CASE Dog d
            PRINT "a dog called "; d.Name
        CASE Animal a
            PRINT "some animal called "; a.Name
    END MATCH
NEXT e
```

An `END` alone in an arm is a statement of that arm, and it ends the program when the arm runs.

Errors: `Expected type name after CASE in MATCH TYPE`, `Expected MATCH after END in a MATCH block, or END alone`.

See also: [MATCH RECEIVE](12-workers.md#match-receive), which dispatches on the type of a message.

## Hashmaps

### HASHMAP

```
DIM name AS HASHMAP
name(key$) = value
value = name(key$)
```

A hashmap variable is declared `AS HASHMAP`. It starts empty. A value is stored and retrieved with the key in brackets, as if the hashmap were an array indexed by strings.

```fasterbasic
DIM ages AS HASHMAP
ages("alice") = 30
ages("bob") = 25
ages("bob") = 26            ' replaces the value
age% = ages("bob")          ' 26
PRINT SIZE(ages)            ' 2
PRINT HASKEY(ages, "carol") ' 0
```

- Keys are strings, compared exactly, so `"Bob"` and `"bob"` are different keys.
- Values are integers or strings. Read a value back into a variable of the type it was stored as. To keep a floating-point number, store `STR$(x)` and read it back with `VAL`.
- A key that has not been stored returns 0, or the empty string.

See also: [hashmap routines](../library/07-collection-methods.md#hashmap-routines), [walking a hashmap](#walking-a-hashmap).

### Walking a hashmap

```fasterbasic
DIM ages AS HASHMAP
ages("alice") = 30
ages("bob") = 25

FOR EACH k IN ages
    PRINT k
NEXT k

FOR k, v IN ages
    PRINT k; " = "; v
NEXT
```

`FOR EACH k IN map` visits each key. `FOR k, v IN map` also sets `v` to its value. The order of the keys is not defined.

[KEYS](../library/07-collection-methods.md#keys) returns a `LIST OF STRING` of the keys, and [REMOVE](../library/07-collection-methods.md#remove) removes a key.

See also: [KEYS](../library/07-collection-methods.md#keys), [FOR EACH](04-control-flow.md#for-each).

## Lists, hashmaps and arrays compared

| Need | Use |
|---|---|
| A fixed number of numbers, fast access by position, whole-array arithmetic | An array |
| A sequence that grows and shrinks, or holds mixed types | A list |
| Values found by a name | A hashmap |

## See also

- [List and hashmap routines](../library/07-collection-methods.md)
- [Arrays and matrices](06-arrays.md)
- [Classes and objects](09-classes.md)
