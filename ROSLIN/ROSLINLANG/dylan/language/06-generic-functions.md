# Generic functions and methods

A generic function is a function with several bodies, called its methods. Each method states the classes of arguments to which it applies. A call runs the method that matches its arguments most closely, and all the arguments are considered, not only the first.

## define method

```
define method NAME (PARAMETER :: CLASS, ...) => (VALUES)
  BODY
end method NAME;
```

```dylan
define abstract class <shape> (<object>) end class;
define class <circle> (<shape>) slot radius, init-keyword: radius:; end class;
define class <square> (<shape>) slot side, init-keyword: side:; end class;

define method describe (s :: <shape>)
  "a shape"
end method;

define method describe (s :: <square>)
  format-to-string("a square of %d", s.side)
end method;

describe(make(<square>, side: 4))       // => "a square of 4"
describe(make(<circle>, radius: 1))     // => "a shape"
```

A parameter with no class accepts any object. A method for a class also accepts the objects of its subclasses, unless a more specific method exists for them. A call that no method matches is an error.

Methods can be written in any file, for any class, including the classes of the language itself:

```dylan
define method describe (n :: <integer>) "a whole number" end;
define method describe (s :: <string>) "some text" end;

describe(7)                             // => "a whole number"
describe("seven")                       // => "some text"
```

## More than one argument

```dylan
define class <paper> (<object>) end;
define class <scissors> (<object>) end;
define class <stone> (<object>) end;

define method beats? (a, b) #f end;
define method beats? (a :: <paper>, b :: <stone>) #t end;
define method beats? (a :: <stone>, b :: <scissors>) #t end;
define method beats? (a :: <scissors>, b :: <paper>) #t end;

beats?(make(<paper>), make(<stone>))        // => #t
beats?(make(<stone>), make(<paper>))        // => #f
```

One method is more specific than another if each of its classes is at least as specific, and one of them is more specific. If each of two methods is more specific in a different argument, neither is chosen and the call is an error:

```dylan
define class <a> (<object>) end;
define class <b> (<a>) end;
define method meet (x :: <a>, y :: <b>) 1 end;
define method meet (x :: <b>, y :: <a>) 2 end;

meet(make(<a>), make(<b>))                  // => 1
block () meet(make(<b>), make(<b>)) exception (e :: <error>) "neither" end        // => "neither"
```

## next-method

Inside a method, `next-method()` calls the method that would have run if this one did not exist, with the same arguments. Give it arguments to pass different ones.

```dylan
define class <person> (<object>) slot name, init-keyword: name:; end;
define class <doctor> (<person>) end;

define method greeting (p :: <person>) p.name end;
define method greeting (d :: <doctor>) concatenate("Dr ", next-method()) end;

greeting(make(<doctor>, name: "Jones"))     // => "Dr Jones"
```

It is an error if there is no such method.

## define generic

```
define generic NAME (PARAMETERS) => (VALUES);
```

Declares what all the methods of a generic function have in common: the number of arguments, their types, and the values returned. It may be omitted, in which case the first method creates the generic function. Write it when other people are to add methods, because it is the place to document the purpose of the function.

```dylan
define generic area (shape) => (a :: <number>);
```

Every method must have as many required parameters as the generic function.

## Methods for one object or a type

The class of a parameter may also be one of the [types](07-types.md) that are not classes. `singleton(X)`, which can be written `== X`, restricts a method to one object.

```dylan
define method fib (n :: <integer>) fib(n - 1) + fib(n - 2) end;
define method fib (n == 0) 0 end;
define method fib (n == 1) 1 end;

fib(20)                                     // => 6765
```

## Methods on operators

An operator is a function, and a program can define what `=`, `<`, `+`, `-`, `*`, `/` and `^` do for its own classes. The name has a backslash before it.

```dylan
define class <vec> (<object>)
  constant slot vx = 0, init-keyword: x:;
  constant slot vy = 0, init-keyword: y:;
end class;

define method \+ (a :: <vec>, b :: <vec>)
  make(<vec>, x: a.vx + b.vx, y: a.vy + b.vy)
end method;

define method \= (a :: <vec>, b :: <vec>)
  a.vx = b.vx & a.vy = b.vy
end method;

define method \< (a :: <vec>, b :: <vec>)
  a.vx * a.vx + a.vy * a.vy < b.vx * b.vx + b.vy * b.vy
end method;

let one = make(<vec>, x: 1, y: 2);
let two = make(<vec>, x: 3, y: 4);
(one + two).vx                              // => 4
one + one = make(<vec>, x: 2, y: 4)         // => #t
one < two                                   // => #t
max(one, two) == two                        // => #t
```

`~=`, `>`, `<=` and `>=` are derived from `=` and `<`. So are the library functions that compare, such as `max`, `sort` and `member?` with a `test:`. `==` cannot be redefined.

## Keywords in methods

A method may have `#key`, `#rest` and `#all-keys`, as a function may. If the generic function has `#key`, each method must have it too. Methods for different classes may accept different keywords.

## Sealing

The compiler can choose the method for most calls in advance when it knows that no further methods will be defined. A library can declare this:

```
define sealed class <NAME> ...
define sealed generic NAME (PARAMETERS);
define sealed method NAME (PARAMETERS) ...
define sealed domain NAME (TYPE, TYPE);
```

A program produces the same results with or without them. They are worth writing for small functions that are called very often on the program's own classes. With `open`, or with neither word, a class can have subclasses added and a generic function can have methods added.

## Asking about functions

| Function | Returns |
|---|---|
| `generic-function-methods(F)` | its methods |
| `find-method(F, list(CLASS, ...))` | the method for exactly these classes, or `#f` |
| `applicable-method?(F, X, ...)` | whether a call with these arguments would find a method |
| `function-arguments(F)` | three values: how many required arguments, whether it has `#rest`, and its keywords |
| `add-method(F, M)`, `remove-method(F, M)` | changes the function while the program runs |

`!DylanIDE` shows a generic function's methods, and which of them a call would run (see [The browsers](../guide/06-dylanide-browsers.md)).
