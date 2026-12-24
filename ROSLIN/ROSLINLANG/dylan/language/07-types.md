# Types

A type states which objects a variable, a parameter, a value or a slot may hold, and is written after `::`. Every class is a type. A few other types are built from classes and objects. They are objects too, so a program can name one with a constant.

Types are optional. A program without them works, but an error is then detected where the wrong object is used, rather than where it originated. The compiler also generates faster code where it knows that a value is an `<integer>` or a `<float>`.

## The classes of the language

| Class | Its objects |
|---|---|
| `<object>` | everything |
| `<boolean>` | `#t` and `#f` |
| `<number>`, `<real>` | all numbers |
| `<integer>` | whole numbers |
| `<float>`, `<double-float>`, `<single-float>` | floats, which are all stored in 64 bits |
| `<character>`, `<string>`, `<byte-string>`, `<symbol>` | text |
| `<collection>`, `<sequence>`, `<list>`, `<vector>`, `<table>` and others | see [Kinds of collection](../library/05-kinds-of-collection.md) |
| `<function>`, `<generic-function>`, `<method>` | functions |
| `<type>`, `<class>` | types themselves |
| `<condition>`, `<error>` and others | see [Conditions](08-conditions.md) |

```dylan
instance?(3, <number>)              // => #t
instance?(3, <float>)               // => #f
subtype?(<integer>, <number>)       // => #t
instance?(<integer>, <class>)       // => #t
```

## Types made of others

### type-union

`type-union(A, B, ...)` is any object that belongs to one of them.

### false-or

`false-or(A)` is an A, or `#f`. It is used for a value that may be absent.

### one-of

`one-of(X, Y, ...)` is one of these objects.

### singleton

`singleton(X)` is X and nothing else.

### limited

`limited(<integer>, min: A, max: B)` is an integer from A to B. Either limit may be omitted. `limited(<vector>, of: T)` and similar types can be written for other collections, but the elements of the collection are not checked.

### subclass

`subclass(C)` is the class C or one of its subclasses. It means the class itself and not its instances.

```dylan
define constant <cup> = one-of(#"small", #"large");
define constant <percent> = limited(<integer>, min: 0, max: 100);

instance?(#"small", <cup>)                         // => #t
instance?(#"huge", <cup>)                          // => #f
instance?(101, <percent>)                           // => #f
instance?("a", type-union(<string>, <symbol>))      // => #t
instance?(#f, false-or(<string>))                   // => #t
instance?(<integer>, subclass(<number>))            // => #t
```

```dylan more
define function order (n :: <percent>, cup :: <cup>) list(n, cup) end function;

order(50, #"large")                                 // => #(50, #"large")
block () order(500, #"large") exception (e :: <error>) "refused" end        // => "refused"
```

## What is checked

| Declared on | Checked |
|---|---|
| a parameter, a function's value, a `let` variable | always |
| a slot | if the type is a class. A slot declared with one of the types above accepts anything |
| a `define variable` | no |

A slot or a parameter declared `<float>` also accepts an integer, but a `let` variable does not.

No type describes the arguments and values of a function. `<function>` covers all functions.
