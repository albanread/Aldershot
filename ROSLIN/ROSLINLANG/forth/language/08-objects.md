# Objects

Forth has a small object system with classes, single inheritance, instance variables and methods. An object is a block of data space whose first cell points to its class. A message is sent to an object with `->`, and the method that runs is chosen by the object's class at the time of the call.

```forth
class animal
  cell ivar: legs
  :m init ( n -- ) to legs ;m
  :m speak ( -- ) ." ..." ;m
  :m describe ( -- ) ." I have " legs . ." legs and say " self -> speak ;m
end-class

animal subclass dog
  :m speak ( -- ) ." Woof" ;m
end-class

dog new rex
4 rex -> init
rex -> describe   \ prints I have 4 legs and say Woof
```

Classes and objects are dictionary words like any others. Their names can be used in definitions, they remain when an error ends a run, and `marker` and `forget` remove them. A marker also removes the message names that were first used after it.

```mermaid
flowchart LR
    S["rex -> speak"] --> C["class of rex: dog"]
    C --> V["dog's method table"]
    V -->|"speak found"| M["dog's speak runs, self = rex"]
    V -->|"not found"| D["throw -2058"]
```

## Classes

### class

```forth
class name ( -- )
```

Starts the definition of a class called `name`, whose parent is `object`. The instance variables and methods up to `end-class` belong to it. After `end-class`, `name` returns the address of the class.

```forth
class point2
  cell ivar: px
  cell ivar: py
  :m set ( x y -- ) to py to px ;m
  :m sum ( -- n ) px py + ;m
end-class
point2 new p
3 4 p -> set  p -> sum .    \ prints 7
```

See also: [`subclass`](#subclass), [`end-class`](#end-class).

### subclass

```forth
subclass name ( parent -- )
```

Starts the definition of a class called `name` whose parent is the class `parent`. The new class starts with a copy of its parent's instance variables and methods. A method defined again in the subclass replaces the parent's for objects of the subclass.

```forth
animal subclass cat
  :m speak ( -- ) ." Miaow" ;m
end-class    \ prints nothing
```

Errors: a `parent` that is not a class reports `subclass: the parent is not a class`.

See also: [`class`](#class), [`super`](#super).

### end-class

```forth
end-class ( -- )
```

Ends a class definition. The names of its instance variables are not visible after it.

```forth
class greeter
  :m hello ( -- ) ." hello" ;m
end-class
greeter new g
g -> hello    \ prints hello
```

Errors: `end-class` without `class` reports `not inside a class`.

See also: [`class`](#class).

### object

```forth
object ( -- class )
```

The root class. It has no instance variables and no methods, and every class descends from it.

```forth
object subclass thing
end-class
thing new it
it object is-a? .    \ prints -1
```

See also: [`class`](#class).

## Instance variables

### ivar:

```forth
ivar: name ( size -- )
```

Inside a class definition, adds an instance variable called `name` of `size` bytes to every object of the class. Use `cell` for an instance variable of one cell. In a method of the class or of a subclass, the bare `name` returns the cell's value, `to name` stores a new value in it, and `+to name` adds to it. The name is known only inside the class and its subclasses.

```forth
class counter
  cell ivar: n
  :m bump ( -- ) 1 +to n ;m
  :m value@ ( -- n ) n ;m
end-class
counter new taps
taps -> bump  taps -> bump  taps -> value@ .    \ prints 2
```

The name of an instance variable larger than a cell returns its first cell. Use `addr-of` to reach the rest. Variables are laid out one after another with no gaps, so give each a size that is a multiple of 8.

Errors: `ivar:` outside a class reports `not inside a class`.

See also: [`to`](05-defining-words.md#to).

### addr-of

```forth
addr-of name ( -- addr )
```

In a method, returns the address of the instance variable `name` of the receiver, for words that need an address.

```forth
class label
  32 ivar: text
  :m set-text ( c-addr u -- ) 31 min addr-of text place ;m
  :m show ( -- ) addr-of text count type ;m
end-class
label new l1
s" RISC OS" l1 -> set-text  l1 -> show    \ prints RISC OS
```

See also: [`ivar:`](#ivar), [`self`](#self).

## Methods

### :m

```forth
:m selector ( -- )
```

Inside a class definition, starts a method for the message `selector`. The method body is compiled like a colon definition, up to `;m`. It runs with the receiving object as `self`, and with the arguments of the message on the stack.

```forth
class tally
  cell ivar: total
  :m add ( n -- ) total + to total ;m
  :m total@ ( -- n ) total ;m
end-class
tally new t
5 t -> add  7 t -> add  t -> total@ .    \ prints 12
```

Errors: `:m` outside a class reports `not inside a class`. The 257th different message name in a session reports `more than 256 messages`.

See also: [`;m`](#m-1), [`self`](#self).

### ;m

```forth
;m ( -- )
```

Ends a method.

```forth
class bell
  :m ring ( -- ) ." ding" ;m
end-class
bell new b
b -> ring    \ prints ding
```

See also: [`:m`](#m).

### self

```forth
self ( -- obj )
```

In a method, returns the address of the object that received the message. Outside a method it returns 0.

```forth
class parrot
  :m speak ( -- ) ." hello" ;m
  :m twice ( -- ) self -> speak space self -> speak ;m
end-class
parrot new polly
polly -> twice    \ prints hello hello
```

See also: [`->`](#-).

### super

```forth
super ( -- )
```

In a method, used as `super -> selector`. It sends `selector` to `self`, but runs the parent class's method instead of the class's own. It lets a method extend the one it replaces. The parent's method is chosen when the method is compiled.

```forth
dog subclass puppy
  :m speak ( -- ) super -> speak ." !" ;m
end-class
puppy new bit  3 bit -> init  bit -> speak   \ prints Woof!
```

Errors: `super` without `->` after it reports `super: -> and a message are wanted`, and outside a class it reports `not inside a class`.

See also: [`subclass`](#subclass).

## Objects and messages

### new

```forth
new name ( class -- )
name ( -- obj )
```

Creates an object of `class` called `name`, in data space. Like `create`, it can be used in a definition, and then reads the name when the definition runs. Its instance variables start as 0. `name` returns the object's address.

```forth
dog new fido
4 fido -> init  fido -> speak    \ prints Woof
```

Errors: a value that is not a class reports `new: not a class`.

See also: [`class`](#class).

### ->

```forth
-> selector ( i*x obj -- j*x )
```

Sends the message `selector` to the object `obj`, which is on top of the message's arguments. The method that the object's class has for `selector` runs, with `self` set to `obj`.

```forth
4 rex -> init
: talk ( obj -- ) -> speak ;
rex talk   \ prints Woof
```

The method is chosen when the message is sent, from the class that the object has then.

When a program defines its own word named `->`, as some test frameworks do, that word is used instead, and messages cannot be sent with `->`.

Errors: an object whose class has no method for `selector` throws -2058, `the object does not understand the message`. `obj` must be an object. It is not checked, and any other value causes a fault.

See also: [`self`](#self), [`super`](#super).

## Asking about objects

### object?

```forth
object? ( x -- flag )
```

True when `x` is the address of an object. `x` can be any number, because only an address in data space is read.

```forth
class crate-class end-class
crate-class new crate
crate object? .  5 object? .    \ prints -1 0
```

See also: [`class?`](#class-1), [`class-of`](#class-of).

### class?

```forth
class? ( x -- flag )
```

True when `x` is the address of a class.

```forth
dog class? .   \ prints -1
5 class? .     \ prints 0
```

See also: [`object?`](#object-1).

### is-a?

```forth
is-a? ( obj class -- flag )
```

True when `obj` is an object of `class` or of a class descended from it. A value that is not an object returns false.

```forth
rex dog is-a? .      \ prints -1
rex animal is-a? .   \ prints -1
5 animal is-a? .     \ prints 0
```

See also: [`object?`](#object-1), [`class-of`](#class-of).

### .class

```forth
.class ( obj -- )
```

Prints the name of the object's class, with no space after it. It prints nothing for a value that is not an object.

```forth
rex .class   \ prints dog
```

See also: [`is-a?`](#is-a).

### class-of

```forth
class-of ( obj -- class | 0 )
```

Returns the class of an object, or 0 for a value that is not an object.

```forth
rex class-of dog = .    \ prints -1
```

See also: [`.class`](#class-2), [`is-a?`](#is-a).

### class-name

```forth
class-name ( class -- c-addr u )
```

Returns the name of a class.

```forth
rex class-of class-name type    \ prints dog
```

See also: [`class-of`](#class-of), [`.class`](#class-2).

## How messages are sent

Each class has a table with a place for each message name, of which a session can have 256. A message name is assigned the next free place the first time it is used, in any class. Sending a message looks in the table of the receiver's class and calls the method found there, which costs little more than an ordinary call.

A subclass starts with a copy of its parent's table, so a method that is added to a parent after the subclass was defined is not available in the subclass.

## Errors

An object that receives a message its class has no method for throws -2058, and if it is not caught Forth prints `the object does not understand the message`. After an error the classes and objects remain. A class whose definition was cut short by the error has the methods that were finished, so start it again from `class`.
