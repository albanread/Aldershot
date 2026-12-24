# Kernel classes

The kernel classes are the ones every other class rests on: `Object`, the root of the hierarchy; `nil`, `true` and `false` and their classes; classes themselves; blocks; the system object `Smalltalk`; and the `Transcript`. This chapter describes each of them. The tables list every method the world defines for a class. A method a class inherits is described under the class that defines it.

The world is the set of class sources that the engine compiles each time it starts (see [the world and your changes](../guide/04-your-world.md)). The file named under each class is the world file that defines it.

```mermaid
flowchart TD
    O["Object"] --> U["UndefinedObject"]
    O --> B["Boolean"]
    B --> T["True"]
    B --> F["False"]
    O --> BE["Behavior"]
    BE --> C["Class"]
    BE --> M["Metaclass"]
    O --> BC["BlockClosure"]
    O --> MS["Message"]
    O --> SD["SystemDictionary"]
    O --> TS["TranscriptStream"]
```

## Global objects

A global is a name bound in the system dictionary. Every class is a global. Two other globals are objects that programs use all the time.

### Smalltalk

```smalltalk
Smalltalk microsecondClock
```

`Smalltalk` is the only instance of [`SystemDictionary`](#systemdictionary). It represents the running system: its clocks, its garbage collector and its exit. The virtual machine binds it when it starts.

```smalltalk
| t |
t := Smalltalk microsecondClock.
1 to: 1000000 do: [ :i | ].
Transcript showCr: (Smalltalk microsecondClock - t) printString , ' us'
```

See also: [`SystemDictionary`](#systemdictionary), [`Time`](06-date-and-time.md#time).

### Transcript

```smalltalk
Transcript showCr: 'Hello'
```

`Transcript` is the only instance of [`TranscriptStream`](#transcriptstream). The world file `04_transcript.mst` binds it. Where the text that a program sends to it appears depends on where the program runs:

| Where the program runs | Where the text appears |
|---|---|
| The IDE | The Transcript window, opened when it first has something to show |
| A program run as a Wimp application | The program's own Transcript window |
| A program in a GraphTask window or a game pane | The window's text, through the pane runner |

See also: [`TranscriptStream`](#transcriptstream), [where a program runs](../guide/05-running-programs.md#where-a-program-runs).

## Object

### Object

- Superclass: `nil`.
- Defined in: `01_object.mst`, `02_nil_boolean.mst`, `03_behavior.mst`, `19_printing.mst`, `23_fraction.mst`, `23a_scaleddecimal.mst`, `28_point.mst`, `32_object_protocol_gaps.mst`, `54_object_ext.mst`, `59_reflection.mst`, `80_numeric_completion.mst`, `82_vm_errors.mst`, `84_object_stream_completion.mst`.

`Object` is the root class. Every object understands its methods. They cover identity and equality, copying, printing, class membership, reflective sends and the raising of errors. `Object`'s superclass is `nil`, so a class definition that reopens it is written `nil subclass: Object [ ... ]`.

#### =

```smalltalk
anObject = anotherObject
```

Answers true when the two objects are equal. `Object` compares identity, whereas numbers, strings, collections, points, dates and other value-like classes compare their contents. A class that redefines `=` must redefine `hash` so that equal objects have equal hashes, because `Set` and `Dictionary` depend on it.

```smalltalk
'abc' = 'abc'.          "true"
#(1 2) = #(1 2).        "true"
(3 @ 4) = (3 @ 4).      "true"
Object new = Object new "false"
```

See also: `==`, [`hash`](#hash).

#### ==

```smalltalk
anObject == anotherObject
```

Answers true when both expressions name the same object. It is primitive 22, and the compiler treats it as fixed, so a class cannot redefine it. Symbols, small integers, characters with codes below 256, `nil`, `true` and `false` are unique, so `==` works on them as equality does.

```smalltalk
#red == #red.       "true"
'red' == 'red'.     "false: two strings"
```

See also: `=`, and `~~` in the table below.

#### hash

```smalltalk
anObject hash
```

Answers an integer for hashed collections. The default is the identity hash. Equal objects must answer equal hashes.

#### printString

```smalltalk
anObject printString
```

Answers a `String` that describes the object for a programmer. It creates a `WriteStream`, sends `printOn:` to the receiver with it, and answers the contents. Override `printOn:`, not `printString`, to change how a class prints.

```smalltalk
42 printString.            "'42'"
'abc' printString size.    "5: the quotes are part of it"
#(1 $a #c) printString     "the text #(1 $a #c)"
```

See also: [`printOn:`](#printon), [`displayString`](#displaystring).

#### printOn:

```smalltalk
printOn: aStream
```

Writes the receiver's printed form on a stream. `Object`'s version writes the class name, so a plain `Object new` prints as `Object`. A class that wants a better description defines its own.

```smalltalk
Object subclass: Money [
    | pence |
    pence: n [ pence := n ]
    printOn: aStream [
        aStream nextPutAll: 'GBP '; print: pence // 100; nextPut: $.;
            nextPutAll: (pence \\ 100 printPaddedWith: $0 to: 2)
    ]
]
```

See also: [`printString`](#printstring), [`WriteStream`](05-streams.md#writestream).

#### displayString

```smalltalk
anObject displayString
```

Answers the text used to show an object to a person. For most objects it is `printString`. A string answers itself, without quotes, so `'abc' displayString` is `abc`, whereas `'abc' printString` is `'abc'` with its quotes.

#### printNl

```smalltalk
anObject printNl
```

Writes `printString` and a new line to the Transcript and answers the receiver. `displayNl` does the same with `displayString`.

```smalltalk
(3/4) printNl.        "shows 3/4"
'done' displayNl.     "shows done"
```

#### copy

```smalltalk
anObject copy
```

Answers a copy, made by `shallowCopy` (a new object whose variables hold the same objects as the original's) followed by `postCopy`, which a class redefines so that the copy does not share what it must own. `OrderedCollection`, `Set`, `Dictionary` and `Bag` copy their internal storage this way.

See also: [`deepCopy`](#deepcopy).

#### deepCopy

```smalltalk
anObject deepCopy
```

Answers a copy whose whole structure is copied. Every object it reaches is copied once, so shared parts stay shared within the copy and cycles are safe. Numbers, characters, symbols, `nil`, the Booleans and classes are not copied, and they answer true to `isDeepCopyAtom`. A dictionary's keys are not copied.

#### isKindOf:

```smalltalk
anObject isKindOf: aClass
```

Answers true when the receiver is an instance of the class or of one of its subclasses. `isMemberOf:` answers true only for the class itself.

```smalltalk
3 isKindOf: Integer.     "true"
3 isKindOf: Number.      "true"
3 isMemberOf: Integer.   "false: 3 is a SmallInteger"
```

#### respondsTo:

```smalltalk
anObject respondsTo: aSymbol
```

Answers true when the receiver's class or a superclass has a method for the selector. *Smalltalk uses it to choose between `start:` and `start` (see [running programs](../guide/05-running-programs.md#the-main-class)).

```smalltalk
3 respondsTo: #printString.   "true"
3 respondsTo: #size.          "false"
```

#### perform:

```smalltalk
anObject perform: aSymbol
anObject perform: aSymbol with: arg
anObject perform: aSymbol withArguments: anArray
```

Sends the message that the symbol names, with the arguments given, and answers the result. There are forms for up to three arguments, and `perform:withArguments:` for any number.

```smalltalk
3 perform: #+ with: 4.                         "7"
'abc' perform: #copyFrom:to: withArguments: #(2 3)   "'bc'"
```

Errors: a symbol whose number of arguments does not match signals an error, and a selector the receiver does not understand signals `MessageNotUnderstood`.

#### error:

```smalltalk
self error: aString
```

Signals an [`Error`](07-exceptions.md#error) whose message text is the string. A handler set with `on:do:` can catch it. With no handler, the computation ends and the text is reported as `Error: ` and the string, with the place it came from (see [errors and exceptions](../language/05-exceptions.md)).

```smalltalk
withdraw: n [
    n > balance ifTrue: [ ^self error: 'not enough money' ].
    balance := balance - n
]
```

#### doesNotUnderstand:

```smalltalk
doesNotUnderstand: aMessage
```

The virtual machine sends this when an object has no method for a message. The argument is a [`Message`](#message). `Object`'s method signals [`MessageNotUnderstood`](07-exceptions.md#messagenotunderstood) with the text `does not understand` and the selector. A class can redefine it to forward messages.

#### yourself

```smalltalk
anObject yourself
```

Answers the receiver. It is used at the end of a cascade, so that the cascade's value is the object that received the messages rather than the last message's result.

```smalltalk
(OrderedCollection new) add: 1; add: 2; yourself    "an OrderedCollection, not 2"
```

#### ifNil:

```smalltalk
anObject ifNil: [ ... ]
anObject ifNil: [ ... ] ifNotNil: [ :it | ... ]
anObject ifNotNil: [ :it | ... ]
```

Tests for `nil`. With literal blocks, the compiler inlines these messages as a test and a jump (see [blocks and control](../language/03-blocks-and-control.md#nil-tests)). The `ifNotNil:` block may take the receiver as its argument.

```smalltalk
(dict at: #name ifAbsent: [ nil ]) ifNil: [ 'nobody' ] ifNotNil: [ :n | n asUppercase ]
```

Instance side of `Object`:

| Message | What it does |
|---|---|
| `-> v` | Answers an `Association` whose key is the receiver and whose value is the argument. |
| `= anObject` | Answers true when the argument is equal to the receiver. The default is identity, but many classes redefine it. |
| `== anObject` | Answers true when the argument is the same object as the receiver. It is a primitive and cannot be redefined. |
| `assert: aBooleanOrBlock` | Signals an `Error` with the text `assertion failed` unless the argument, a Boolean or a block that answers one, is true. |
| `assert: aBooleanOrBlock description: aString` | As `assert:`, with the text `assertion failed: ` followed by the description. |
| `asString` | Answers a plain-text form of the receiver, which is its `displayString`. |
| `basicNew` | Answers a new instance of a non-indexable class, with every variable `nil`. Primitive 23. |
| `basicNew: n` | Answers a new instance of an indexable class with the given number of elements. Primitive 24. |
| `class` | Answers the receiver's class. Primitive 21. |
| `copy` | Answers `shallowCopy` followed by `postCopy`, the standard two-step copy. |
| `deepCopy` | Answers a copy whose whole reachable structure is copied too. Shared and cyclic structure is copied once. |
| `deepCopyWith: seen` | Answers a deep copy, using the `IdentityDictionary` argument to record objects already copied. |
| `displayNl` | Writes `displayString` and a newline to the Transcript. Answers the receiver. |
| `displayString` | Answers the text used to show the receiver to a person. The default is `printString`, but strings answer themselves without quotes. |
| `doesNotUnderstand: aMessage` | Sent by the virtual machine when the receiver has no method for a message. It signals `MessageNotUnderstood`, whose text is `does not understand` and the selector. |
| `error: aString` | Signals an `Error` with the argument as its text. |
| `halt` | Stops at a debugger where one is armed. On ROSLIN there is none, so it does nothing and answers the receiver. |
| `hash` | Answers an integer for hashed collections. Objects that are `=` must answer the same hash. The default is `identityHash`. |
| `identityHash` | Answers the receiver's identity hash. Primitive 20. |
| `ifNil: aBlock` | Answers the receiver, but `nil` answers the block's value. The compiler inlines a literal block. |
| `ifNil: nilBlock ifNotNil: notNilBlock` | Evaluates the second block, with the receiver as its argument if it takes one, but `nil` evaluates the first. |
| `ifNotNil: aBlock` | Evaluates the block, with the receiver as its argument if it takes one, and answers its value. `nil` answers `nil`. |
| `ifNotNil: notNilBlock ifNil: nilBlock` | As `ifNil:ifNotNil:` with the blocks the other way round. |
| `inspect` | Writes the receiver's class and each named instance variable with its value to the Transcript. The IDE's Inspector is a separate tool. |
| `instVarAt: i` | Answers the value of the receiver's named instance variable at the 1-based index. Primitive 25. |
| `instVarAt: i put: v` | Stores into the named instance variable at the 1-based index. Primitive 265. |
| `isArray` | Answers false; `Array` answers true. |
| `isBlock` | Answers false; `BlockClosure` answers true. |
| `isBoolean` | Answers false; `true` and `false` answer true. |
| `isCharacter` | Answers false; `Character` answers true. |
| `isClass` | Answers false; classes answer true. |
| `isCollection` | Answers false; collections answer true. |
| `isDeepCopyAtom` | Answers true for objects that `deepCopy` does not copy: `nil`, Booleans, numbers, characters, symbols and classes. |
| `isDictionary` | Answers false; `Dictionary` answers true. |
| `isDouble` | Answers false; `Double` answers true. |
| `isFraction` | Answers false; `Fraction` answers true. |
| `isInteger` | Answers false; integers answer true. |
| `isKindOf: aClass` | Answers true when the receiver's class is the argument or inherits from it. |
| `isMemberOf: aClass` | Answers true when the receiver's class is exactly the argument. |
| `isNil` | Answers false; `nil` answers true. |
| `isNumber` | Answers false; numbers answer true. |
| `isPoint` | Answers false; `Point` answers true. |
| `isScaledDecimal` | Answers false; `ScaledDecimal` answers true. |
| `isString` | Answers false; strings and symbols answer true. |
| `isSymbol` | Answers false; symbols answer true. |
| `notNil` | Answers true; `nil` answers false. |
| `perform: aSymbol` | Sends the receiver the unary message named by the symbol and answers the result. |
| `perform: aSymbol with: a` | Sends a one-argument message named by the symbol. |
| `perform: aSymbol with: a with: b` | Sends a two-argument message named by the symbol. |
| `perform: aSymbol with: a with: b with: c` | Sends a three-argument message named by the symbol. |
| `perform: aSymbol withArguments: anArray` | Sends the message named by the symbol with the elements of the `Array` as its arguments. Primitive 64. |
| `postCopy` | Adjusts a fresh shallow copy so that it does not share internal state with the original. The default does nothing and answers the receiver. |
| `primError: aString` | Reports the text and ends the computation, without signalling. Primitive 95. Unhandled exceptions end here. |
| `primitiveFailed: aSelector` | Signals an `Error` saying that the primitive behind the named method failed. |
| `printNl` | Writes `printString` and a newline to the Transcript. Answers the receiver. |
| `printOn: s` | Writes the receiver's printed form on a stream. The default writes the class name. |
| `printString` | Answers the printed form, made by `printOn:` on a `WriteStream`. |
| `respondsTo: aSymbol` | Answers true when the receiver's class, or a superclass, has a method for the selector. Primitive 246. |
| `shallowCopy` | Answers a new object of the same class whose variables and elements are the receiver's. Primitive 247. |
| `signalIndexOutOfBounds: anIndex` | Signals `IndexOutOfBounds` for the index, with the text `index out of range: ` and the index. |
| `signalKeyNotFound: aKey` | Signals `KeyNotFound` for the key, with the text `key not found: ` and the key. |
| `signalZeroDivide: aString` | Signals `ZeroDivide` with the given text. |
| `species` | Answers the class that a copy of the receiver should have. The default is the receiver's class. |
| `storeOn: aStream` | Writes Smalltalk source that rebuilds the receiver. The default writes a comment saying that the object cannot be stored. |
| `storeString` | Answers the text that `storeOn:` writes. |
| `subclassResponsibility` | Signals an `Error` with the text `subclass responsibility`. An abstract method sends it. |
| `yourself` | Answers the receiver. It ends a cascade so that the cascade's value is the receiver. |
| `~= anObject` | Answers the negation of `=`. |
| `~~ anObject` | Answers the negation of `==`. |

Internal methods, used by the class itself: `deepCopyStructureWith:`.

## nil, true and false

### UndefinedObject

- Superclass: `Object`.
- Defined in: `02_nil_boolean.mst`, `19_printing.mst`, `59_reflection.mst`, `80_numeric_completion.mst`, `84_object_stream_completion.mst`, `01_box.mst`.

`nil` is the only instance of `UndefinedObject`. Every variable starts as `nil`, and a method that has nothing else to answer answers its receiver, not `nil`. `nil` prints as `nil`. Pressing Escape in a Smalltalk window makes the virtual machine send `boxInterrupt` to `nil` at the next backward jump, which raises the error `Interrupted (Escape)`.

Instance side of `UndefinedObject`:

| Message | What it does |
|---|---|
| `boxInterrupt` | Sent by the virtual machine at a backward jump after Escape is pressed in a Smalltalk window. It signals an `Error` with the text `Interrupted (Escape)`. |
| `ifNil: aBlock` | Answers the value of the block. |
| `ifNil: nilBlock ifNotNil: notNilBlock` | Answers the value of the first block. |
| `ifNotNil: aBlock` | Answers `nil`. |
| `ifNotNil: notNilBlock ifNil: nilBlock` | Answers the value of the second block. |
| `isNil` | Answers true. |
| `notNil` | Answers false. |
| `printOn: s` | Writes `nil`. |
| `shallowCopy` | Answers `nil` itself. |
| `storeOn: aStream` | Writes `nil`. |

### Boolean

- Superclass: `Object`.
- Defined in: `02_nil_boolean.mst`, `54_object_ext.mst`, `59_reflection.mst`, `84_object_stream_completion.mst`.

`Boolean` is the abstract class of the two truth values. `True` and `False` carry the real behaviour, and each has one instance, `true` and `false`.

Instance side of `Boolean`:

| Message | What it does |
|---|---|
| `eqv: aBoolean` | Answers true when the receiver and the argument are the same truth value. |
| `isBoolean` | Answers true. |
| `shallowCopy` | Answers the receiver itself. |
| `storeOn: aStream` | Writes `true` or `false`. |
| `xor: aBoolean` | Answers true when exactly one of the receiver and the argument is true. |

### True

- Superclass: `Boolean`.
- Defined in: `02_nil_boolean.mst`, `19_printing.mst`.

The class of `true`. Its methods evaluate the true branch of each conditional.

#### ifTrue:ifFalse:

```smalltalk
aBoolean ifTrue: [ ... ] ifFalse: [ ... ]
aBoolean ifTrue: [ ... ]
aBoolean ifFalse: [ ... ]
aBoolean ifFalse: [ ... ] ifTrue: [ ... ]
```

Evaluates the block for the receiver's value and answers its value. A one-branch form answers `nil` when its block does not run. With literal blocks, the compiler inlines all four forms. The receiver must be a Boolean, because no other object understands the message.

```smalltalk
x > 0 ifTrue: [ 'positive' ] ifFalse: [ 'not positive' ]
```

See also: [conditionals](../language/03-blocks-and-control.md#conditionals).

#### and:

```smalltalk
aBoolean and: [ ... ]
aBoolean or: [ ... ]
```

These messages provide short-circuit logic. `and:` evaluates its block only when the receiver is true, and `or:` only when it is false. `&` and `|` take an already evaluated Boolean.

```smalltalk
(i <= s size and: [ (s at: i) isDigit ]) ifTrue: [ ... ]
```

Instance side of `True`:

| Message | What it does |
|---|---|
| `& aBoolean` | Answers the argument (both operands are already evaluated). |
| `and: aBlock` | Answers the value of the block. |
| `ifFalse: aBlock` | Answers `nil`. |
| `ifFalse: aBlock ifTrue: cBlock` | Answers the value of the second block. |
| `ifTrue: aBlock` | Answers the value of the block. |
| `ifTrue: aBlock ifFalse: cBlock` | Answers the value of the first block. |
| `not` | Answers `false`. |
| `or: aBlock` | Answers `true` without evaluating the block. |
| `printOn: s` | Writes `true`. |
| `\| aBoolean` | Answers `true`. |

### False

- Superclass: `Boolean`.
- Defined in: `02_nil_boolean.mst`, `19_printing.mst`.

The class of `false`. Its methods evaluate the false branch of each conditional.

Instance side of `False`:

| Message | What it does |
|---|---|
| `& aBoolean` | Answers `false`. |
| `and: aBlock` | Answers `false` without evaluating the block. |
| `ifFalse: aBlock` | Answers the value of the block. |
| `ifFalse: aBlock ifTrue: cBlock` | Answers the value of the first block. |
| `ifTrue: aBlock` | Answers `nil`. |
| `ifTrue: aBlock ifFalse: cBlock` | Answers the value of the second block. |
| `not` | Answers `true`. |
| `or: aBlock` | Answers the value of the block. |
| `printOn: s` | Writes `false`. |
| `\| aBoolean` | Answers the argument. |

## Messages and classes

### Message

- Superclass: `Object`.
- Defined in: `01_object.mst`.

A `Message` is a selector with its arguments. The virtual machine creates one when a send finds no method, and passes it to `doesNotUnderstand:`.

Instance side of `Message`:

| Message | What it does |
|---|---|
| `arguments` | Answers the `Array` of the message's arguments. |
| `selector` | Answers the message's selector, a `Symbol`. |

### Behavior

- Superclass: `Object`.
- Defined in: `03_behavior.mst`, `19_printing.mst`, `84_object_stream_completion.mst`.

`Behavior` is the abstract class of objects that describe other objects: classes and metaclasses. Every class answers its name, its superclass and its instance variable names, and creates instances.

Instance side of `Behavior`:

| Message | What it does |
|---|---|
| `inheritsFrom: aClass` | Answers true when the argument is a superclass of the receiver, at any distance. |
| `instVarNames` | Answers an `Array` of the names of the instance variables the class itself declares. |
| `isClass` | Answers true. |
| `name` | Answers the class name, a `Symbol`. |
| `new` | Answers a new instance, as `basicNew` does. Many classes redefine it to initialise the instance. |
| `new: n` | Answers a new indexable instance with the given number of elements, as `basicNew:` does. |
| `printOn: s` | Writes the class name. |
| `species` | Answers the receiver. A class is its own copy. |
| `superclass` | Answers the superclass, or `nil` for `Object`. |

### Class

- Superclass: `Behavior`.
- Defined in: `03_behavior.mst`.

`Class` is the class of ordinary classes. `Object`, `String` and every class a program defines are instances of their own metaclasses, which inherit from `Class`'s side of the hierarchy. `Class` adds no methods to `Behavior`.

### Metaclass

- Superclass: `Behavior`.
- Defined in: `03_behavior.mst`.

Each class has a metaclass, which holds its class-side methods, which are the methods written `Name class >> selector [ ... ]`. `anObject class class` is a metaclass. `Metaclass` adds no methods to `Behavior`.

```smalltalk
3 class.          "SmallInteger"
3 class class     "the metaclass of SmallInteger"
```

### SystemDictionary

- Superclass: `Object`.
- Defined in: `20_system.mst`.

The class of [`Smalltalk`](#smalltalk).

#### microsecondClock

```smalltalk
Smalltalk microsecondClock
Smalltalk millisecondClock
```

Answers the time since the virtual machine started, in microseconds or milliseconds, from a clock that only goes forward. Use it to time code. For the time of day, see [`Time`](06-date-and-time.md#time).

#### quit:

```smalltalk
Smalltalk quit: anInteger
Smalltalk quit
```

Ends the engine immediately with the exit code. In the IDE the front end detects that the engine has ended and restarts it (see [the application](../guide/01-the-application.md#when-the-engine-stops)), whereas in a program the run ends. A program ends by itself when it has no window open, so it seldom needs this.

Instance side of `SystemDictionary`:

| Message | What it does |
|---|---|
| `gcFull` | Runs a full, compacting garbage collection. Primitive 94. |
| `gcScavenge` | Runs a collection of the young generation. Primitive 93. |
| `gcStats` | Answers an `Array` of the collector's counters. Primitive 97. |
| `microsecondClock` | Answers the microseconds since the virtual machine started, from a monotonic clock. Primitive 252. |
| `millisecondClock` | Answers the milliseconds since the virtual machine started. Primitive 92. |
| `quit` | Ends the engine with exit code 0. |
| `quit: code` | Ends the engine with the given exit code. Primitive 96. |
| `startUp` | Does nothing and answers the receiver. |

## Blocks

### BlockClosure

- Superclass: `Object`.
- Defined in: `04a_blockclosure.mst`, `59_reflection.mst`, `78_exceptions.mst`, `84_object_stream_completion.mst`.

A block is code in square brackets that runs when it is sent `value` (see [blocks and control](../language/03-blocks-and-control.md)). It may take arguments, declare temporaries, and use the variables of the method or block it is written in. Every block is a `BlockClosure`.

#### value

```smalltalk
aBlock value
aBlock value: a
aBlock value: a value: b
aBlock value: a value: b value: c
aBlock valueWithArguments: anArray
```

Evaluates the block with the arguments and answers the value of its last statement. The number of arguments must be the block's `numArgs`.

```smalltalk
[ :x :y | x * y ] value: 6 value: 7     "42"
[ :a :b :c :d | a + b + c + d ] valueWithArguments: #(1 2 3 4)   "10"
```

Errors: the wrong number of arguments makes the primitive fail.

#### numArgs

```smalltalk
aBlock numArgs
```

Answers how many arguments the block takes. `GamePane>>runStep` uses it to decide whether to pass the frame to a step block.

#### ensure:

```smalltalk
aBlock ensure: cleanupBlock
```

Evaluates the receiver, then the cleanup block, however the receiver ends: by finishing, by a `^` return out of it, or by an error that unwinds it. Answers the receiver's value.

```smalltalk
f := PosixFile openForRead: '/etc/hostname'.
[ text := f readAll ] ensure: [ f close ]
```

See also: [`ifCurtailed:`](#blockclosure), [errors and exceptions](../language/05-exceptions.md#cleaning-up).

#### on:do:

```smalltalk
aBlock on: anExceptionClass do: [ :ex | ... ]
```

Evaluates the receiver with a handler in place for the exception class and its subclasses. When one is signalled inside, the handler block runs with the exception and its value becomes the value of `on:do:`. The handler may instead send the exception `return:`, `retry`, `pass`, `outer` or `resume:`. [Errors and exceptions](../language/05-exceptions.md) describes the whole mechanism.

```smalltalk
[ 10 / 0 ] on: ZeroDivide do: [ :e | 0 ]     "0"
```

Instance side of `BlockClosure`:

| Message | What it does |
|---|---|
| `ensure: aBlock` | Evaluates the receiver, then the argument block however the receiver ends: normally, by a return out of it, or by an error. Answers the receiver's value. Primitive 60. |
| `fork` | Answers the receiver without evaluating it. The virtual machine runs one Smalltalk process. |
| `ifCurtailed: aBlock` | Evaluates the receiver. The argument block runs only if the receiver does not finish normally. Primitive 61. |
| `isBlock` | Answers true. |
| `numArgs` | Answers the number of arguments the block takes. Primitive 248. |
| `on: anExceptionClass do: aHandlerBlock` | Evaluates the receiver. When an exception that is a kind of the first argument is signalled inside it, evaluates the handler block with the exception and answers the handler's value. |
| `value` | Evaluates a block of no arguments and answers its value. Primitive 50. |
| `value: a1` | Evaluates a block of one argument. Primitive 51. |
| `value: a1 value: a2` | Evaluates a block of two arguments. Primitive 52. |
| `value: a1 value: a2 value: a3` | Evaluates a block of three arguments. Primitive 53. |
| `valueWithArguments: anArray` | Evaluates the block with the elements of the `Array` as its arguments. Primitive 54. |

Internal methods, used by the class itself: `protect:handler:`.

## The Transcript

### TranscriptStream

- Superclass: `Object`.
- Defined in: `04_transcript.mst`, `19_printing.mst`, `04_tools.mst`, `06_roslin.mst`.

The class of [`Transcript`](#transcript). Text sent with `show:` is held and appears when the engine next has nothing to do, or when a line ends.

#### show:

```smalltalk
Transcript show: aString
Transcript showCr: aString
Transcript cr
Transcript << anObject
```

`show:` writes a string unchanged, or any other object's `printString`. `showCr:` writes the string and ends the line. `cr` ends the line. `<<` writes a string, a character or an object's `printString` and answers the Transcript, so that sends can be chained.

```smalltalk
Transcript show: 'Total: '; show: 42 printString; cr.
Transcript << 'Total: ' << 42; cr
```

Instance side of `TranscriptStream`:

| Message | What it does |
|---|---|
| `<< anObject` | Shows a string, a character, or any other object's `printString`. Answers the receiver, so that sends can be chained. |
| `cr` | Ends the line. |
| `show: anObject` | Shows a string unchanged, or any other object's `printString`. |
| `showCr: aString` | Shows the string and ends the line. |

Internal methods, used by the class itself: `basicPrint:`, `primPrint:`.
