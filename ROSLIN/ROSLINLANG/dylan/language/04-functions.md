# Functions

## define function

```
define function NAME (PARAMETERS) => (VALUES)
  BODY
end function NAME;
```

Defines a function. Its value is the value of the last expression in the body. Everything between the parameters and the body describes the values, and may be omitted. The words after `end` may also be omitted.

```dylan
define function average (a :: <number>, b :: <number>) => (mean :: <number>)
  (a + b) / 2
end function average;

average(3, 5)               // => 4
average(3, "six")           // error: "six" is not an instance of <number>
```

A type after a parameter is checked on each call, and a type after a value is checked when the function returns. A parameter with no type accepts any object.

A function can be used before the place in the file where it is defined, and may call itself.

## Parameters

### Required

`NAME` or `NAME :: TYPE`. A call supplies a value for each of them, in order. Passing too few or too many arguments is an error.

### #rest

```
define function NAME (PARAMETERS, #rest NAME) ...
```

Receives any remaining arguments as a sequence, which is empty if there are none.

```dylan
define function longest (first-one, #rest others)
  let best = first-one;
  for (s in others)
    if (s.size > best.size) best := s end;
  end;
  best
end function;

longest("fig", "banana", "kiwi")        // => "banana"
longest("fig")                          // => "fig"
```

### #key

```
define function NAME (PARAMETERS, #key NAME, NAME = DEFAULT, NAME :: TYPE = DEFAULT) ...
```

Receives keyword arguments, which a call passes by name in any order after the others. A keyword that is not passed has its default, or `#f` if it has no default.

```dylan
define function box (text, #key corner = "+", width = 10)
  let line = make(<string>, size: width, fill: '-');
  concatenate(corner, line, corner, " ", text)
end function;

box("a")                            // => "+----------+ a"
box("b", width: 3)                  // => "+---+ b"
box("c", width: 2, corner: "o")     // => "o--o c"
```

The keyword may differ from the variable's name, in which case it is written first. For example, `#key end: stop = 10` receives the keyword `end:` in a variable `stop`. This is needed for words such as `end`, which cannot be variables.

`#key` comes after `#rest` if both are present, and the sequence then contains the keywords and their values. `#all-keys` at the end allows a call to pass keywords that are not named.

### Passing arguments on

A function can pass arguments on with `apply`, which takes a sequence as its last argument and passes its elements as arguments:

```dylan
apply(max, #(3, 9, 4))              // => 9
apply(list, 1, 2, #(3, 4))          // => #(1, 2, 3, 4)
```

## Values

A function can return more than one value, or none.

### values

`values(a, b, ...)` returns them all, and `let` with names in parentheses receives them. Where one value is expected, the first is used and the others are discarded.

```dylan
define function range-of (numbers) => (low :: <number>, high :: <number>)
  values(apply(min, numbers), apply(max, numbers))
end function;

let (low, high) = range-of(#(31, 4, 15, 92));
high                                // => 92
range-of(#(31, 4, 15, 92)) + 1      // => 5
```

The values that a function returns can be declared after `=>`. `=> ()` declares that it returns none, and `=> (#rest results)` that it may return any number.

## Functions as values

A function is an object. It can be stored in a variable, passed to another function, and returned from one.

### method

```
method (PARAMETERS) => (VALUES) BODY end method
```

Creates a function without a name at the place where it is written. It can use the surrounding variables, even after the function that created them has returned. It keeps the variables themselves and not copies, so an assignment to one is seen by every function that shares it.

```dylan
define function make-counter ()
  let n = 0;
  method ()
    n := n + 1;
    n
  end method
end function;

let a = make-counter();
let b = make-counter();
a();
a();
a()                                 // => 3
b()                                 // => 1
map(method (x) x * x end, #(1, 2, 3))       // => #(1, 4, 9)
```

### local

```
local method NAME (PARAMETERS) BODY end, method NAME (PARAMETERS) BODY end;
```

Creates named functions inside a body. They can call themselves and one another.

```dylan
define function hanoi (n)
  let moves = 0;
  local method move (n)
          unless (n = 0)
            move(n - 1);
            moves := moves + 1;
            move(n - 1);
          end;
        end method;
  move(n);
  moves
end function;

hanoi(10)                           // => 1023
```

[Functions on functions](../library/06-functions.md) describes the functions that build new functions from others, such as `compose` and `curry`.

## Functions that call themselves

A function may call itself as deeply as the stack allows, which is tens of thousands of calls. A call that is the last action of a function uses the stack like any other. Dylan's definition allows a compiler to reuse the stack there, but ROSLIN's compiler does not. Use a loop for a very large number of repetitions. A program that recurses too deeply receives the error `stack overflow (recursion too deep)`, which it can handle.

```dylan
define function forever (n) 1 + forever(n + 1) end function;
forever(0)                          // error: stack overflow (recursion too deep)
```
