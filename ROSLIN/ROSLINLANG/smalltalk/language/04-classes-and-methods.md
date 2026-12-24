# Classes and methods

Every object is an instance of a class, and a class holds the methods its instances understand. A program defines classes in its source, with a bracketed syntax that puts the class, its variables and its methods together in one block. The same syntax reopens an existing class to add or replace methods. This chapter describes that syntax.

## A class definition

### subclass:

```smalltalk
Superclass subclass: ClassName [
    | instanceVariable1 instanceVariable2 |
    <classVars: ClassVariable1 ClassVariable2>

    ClassName class >> classMethod [ ... ]
    ClassName class >> classMethodWith: arg [ ... ]

    unaryMethod [ ... ]
    + other [ ... ]
    keyword: arg1 with: arg2 [ ... ]
]
```

A class definition consists of the superclass, the keyword `subclass:`, the new class's name and then, in square brackets, the class's items in any order:

| Item | Form | Meaning |
|---|---|---|
| Instance variables | `\| a b c \|` | The variables each instance has, in addition to the superclass's |
| Class variables | `<classVars: A B>` | Variables shared by the class, its subclasses and all their instances |
| Indexable | `<indexable: oops>` or `<indexable: bytes>` | Instances have numbered elements, which are objects or bytes |
| Instance method | `pattern [ body ]` | A method for the instances |
| Class method | `ClassName class >> pattern [ body ]` | A method for the class itself |
| Comment | `"..."` | Ignored |

Any other pragma in a class body, such as `<comment: 'text'>`, is accepted and ignored.

```smalltalk
Object subclass: Account [
    | owner balance |
    <classVars: Count>

    Account class >> owner: aString [
        Count := (Count ifNil: [ 0 ]) + 1.
        ^self new setOwner: aString
    ]
    Account class >> count [ ^Count ifNil: [ 0 ] ]

    setOwner: aString [ owner := aString. balance := 0 ]
    balance [ ^balance ]
    deposit: n [ n <= 0 ifTrue: [ ^self error: 'deposit must be positive' ]. balance := balance + n ]
    withdraw: n [ n > balance ifTrue: [ ^self error: 'not enough money' ]. balance := balance - n ]
    printOn: aStream [ aStream nextPutAll: owner; nextPutAll: ': '; print: balance ]
]
```

The class methods are written with the class's own name before `class >>`. Any other name produces the error `'Other class' does not match the class being defined ('Account')`.

A class must be defined before code refers to it, because a method that names a class is compiled when the file is read, and an unknown name is reported as `undeclared variable`. A file with two classes that refer to each other declares both first, with empty bodies, and adds their methods in a second definition of each.

### Message patterns

A method starts with its message pattern, which is the selector with a parameter name for each argument.

| Kind | Pattern | Selector |
|---|---|---|
| Unary | `size` | `size` |
| Binary | `+ other` | `+` |
| Keyword | `at: index put: value` | `at:put:` |

A method has at most 15 parameters. A method whose body is a numbered primitive has at most 7.

### Method body

```smalltalk
pattern [
    <primitive: N>
    | temp1 temp2 |
    statements
]
```

The body consists of optional pragmas, optional temporaries and statements. A method answers `self` unless a `^` returns something else.

## Reopening a class

A definition of a class that already exists reopens it. Its methods are added, or replace the methods with the same selectors, and its class variables are added. The superclass must be the class's existing superclass, and the instance variables, if any are given, must be exactly the class's own, in the same order. Anything else produces the error `cannot change shape of existing class Name`, because existing objects are laid out according to the old definition.

```smalltalk
Object subclass: Account [
    isOverdrawn [ ^balance < 0 ]
]
```

This is how a program adds methods to the world's classes:

```smalltalk
Magnitude subclass: Number [
    double [ ^self * 2 ]
]

nil subclass: Object [
    isAccount [ ^false ]
]
```

`Object`'s superclass is `nil`, so `Object` is reopened with `nil subclass: Object [ ... ]`. The world's files reopen classes in the same way, which is why a class's methods may come from several files.

In the IDE, a change of shape is kept and takes effect when the engine next starts (see [the Browser](../guide/03-the-browser.md#a-classs-variables)).

## Class-side state

A class's class methods are kept in its metaclass. The class definition syntax has no class-side instance variables, so keep class-side state in class variables, as `Account` keeps `Count`. A class variable starts as `nil`, so a class method usually tests it, or uses `ifNil:`.

## Instance creation

`new` answers an instance with every instance variable set to `nil`. The usual way to initialise one is a class method that sends `new` and then an instance method that sets the variables, as `Account owner:` does with `setOwner:`. `new` does not send `initialize`. An indexable class creates instances with `new:`.

## Pragmas

A pragma is written in angle brackets at the start of a method body or in a class body.

### primitive:

```smalltalk
size [ <primitive: 28> ^self primitiveFailed: #size ]
```

`<primitive: N>` makes the method call the virtual machine's primitive N, from 1 to 65535. When the primitive succeeds, its result is the method's answer and the body does not run. When it fails, the body runs, so the body is the method's fallback. A method with a primitive and no body answers its receiver when the primitive fails. [The primitive table](../appendix/05-primitives.md) lists the primitives the world uses.

Errors: `expected an integer after <primitive:`, `primitive id out of range 1..=65535`, `primitive id must not be negative`, `duplicate primitive pragma`.

### FFI

```smalltalk
Posix class >> getpid [ <primitive: FFI function: #getpid ret: #g args: #()> ]
```

`<primitive: FFI function: #name ret: #shape args: #(shapes)>` calls the C function of that name. Each argument's shape is `g`, an integer or address passed as a `SmallInteger`, or `f`, a `Double`. The result's shape is `g`, `f`, or `v` for none. On ROSLIN, only the functions in the engine's table can be called (see [POSIX, files and sockets](../library/10-posix-files-and-sockets.md)). A form with `selector:` and `class:` sends an Objective-C message, which ROSLIN cannot do.

Errors: `FFI pragma needs 'function:' (Tier 1, POSIX) or 'selector:' (Tier 2, Cocoa)`, `FFI pragma must not specify both 'function:' (Tier 1) and 'selector:' (Tier 2)`, `unknown keyword 'k' in <primitive: FFI …>`, `duplicate 'k' in FFI pragma`, `expected a symbol literal (#foo) after 'k'`.

### Other pragmas

Any other method pragma, such as `<category: 'accessing'>`, is accepted and ignored.

## Type annotations

The compiler accepts Strongtalk's type annotations and ignores them, so they never change what a program does. An annotation is a type in angle brackets after an instance variable, a temporary, a parameter or a block parameter, and `^<Type>` after a method pattern for the result.

```smalltalk
Object subclass: Stack [
    | items <OrderedCollection> |
    push: x <Object> ^<Self> [ items addLast: x ]
    size ^<Integer> [ ^items size ]
]
```

The world's own sources use annotations throughout, but a program need not.
