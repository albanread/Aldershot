# Variables and expressions

A Dylan program consists of definitions and expressions. Nearly everything inside a function is an expression and has a value, including `if`, `for` and `begin`.

## Local variables

### let

```
let NAME = EXPRESSION;
let NAME :: TYPE = EXPRESSION;
let (NAME, NAME, ...) = EXPRESSION;
let (NAME, #rest NAME) = EXPRESSION;
```

`let` creates a variable, which exists from the next line to the end of the body that contains the `let`. No word marks the end of a `let`, and a second `let` with the same name creates a new variable that hides the first.

```dylan
let width = 6;
let height :: <integer> = 7;
width * height              // => 42
let width = "wide";
width                       // => "wide"
```

If a type is given, the variable accepts only values of that type. Assigning any other value is an error when the program runs:

```dylan
define function f ()
  let n :: <integer> = 3;
  n := "three";
  n
end function;
f()                         // error: "three" is not an instance of <integer>
```

The form with names in parentheses receives the several values of a function, one for each name. A name for which there is no value is `#f`. `#rest` receives the remaining values as a sequence.

```dylan
let (quotient, remainder) = truncate/(17, 5);
quotient                    // => 3
remainder                   // => 2
let (first-one, #rest others) = values(1, 2, 3);
others                      // => #[2, 3]
```

### Assignment

`:=` assigns a new value to a variable. The value of the assignment is the value assigned.

```dylan
let n = 1;
n := n + 1;
n                           // => 2
```

The left-hand side may also be a slot, an element, or any call `f(x)`. In that case the function with `-setter` added to its name is called, with the new value as its first argument. `v[0] := 5` calls `element-setter(5, v, 0)`, and `p.x := 5` calls `x-setter(5, p)`. A program can define such functions itself:

```dylan
define class <thermometer> (<object>)
  slot celsius = 0;
end class;

define function fahrenheit (t :: <thermometer>)
  t.celsius * 9 / 5 + 32
end function;

define function fahrenheit-setter (f, t :: <thermometer>)
  t.celsius := (f - 32) * 5 / 9;
  f
end function;

let t = make(<thermometer>);
t.fahrenheit := 212;
t.celsius                   // => 100
```

## Variables and constants of the module

### define variable

```
define variable *NAME* = EXPRESSION;
define variable *NAME* :: TYPE = EXPRESSION;
```

Creates a variable that the whole program can use. Its value is calculated when the program starts, in the order in which the definitions are written.

### define constant

```
define constant $NAME = EXPRESSION;
define constant $NAME :: TYPE = EXPRESSION;
```

Gives a name to a value. The name cannot be assigned to, but the object it names can still be changed if it is mutable. For example, a constant may name a table, and the program may add to it.

```dylan
define constant $days = #("Mon", "Tue", "Wed");
define variable *count* :: <integer> = 0;
*count* := *count* + $days.size;
*count*                     // => 3
```

## Calls

`f(a, b)` calls the function `f`. The arguments are evaluated from left to right before the call.

`x.f` is the same as `f(x)`, for any function that takes one argument. It is mostly used for slots, but reads well for other functions. Several can be chained, so `line.start.x` is `x(start(line))`.

```dylan
"hello".size                        // => 5
"hello".as-uppercase.reverse        // => "OLLEH"
```

`c[i]` is the same as `element(c, i)`.

## Operators

The operators are listed from the one that binds most closely to the one that binds least:

| Operator | What it does |
|---|---|
| `x.f`, `f(x)`, `c[i]` | slot or call, call, element |
| `-x`, `~x` | the negative; not |
| `^` | power |
| `*`, `/` | multiply, divide |
| `+`, `-` | add, subtract |
| `=`, `~=`, `==`, `~==`, `<`, `>`, `<=`, `>=` | compare |
| `&`, `\|` | and, or |
| `:=` | assign |

Operators in the same row are applied from left to right, except `^` and `:=`, which are applied from right to left. Use parentheses when in doubt. Put a space on each side of an operator, because most of them can be part of a name.

```dylan
2 + 3 * 4                   // => 14
(2 + 3) * 4                 // => 20
10 - 4 - 3                  // => 3
2 ^ 10                      // => 1024
-3 + 5                      // => 2
```

`/` between two integers discards the remainder. If either is a float, the result is a float. `truncate/`, `floor/` and others divide and also return the remainder (see [Numbers](../library/02-numbers.md)). Use them if the program is to run on other Dylans, because not all of them define `/` for integers.

```dylan
7 / 2                       // => 3
7 / 2.0                     // => 3.5
```

### Equal, and the same

`=` is true when two values are equal, which means the same number, the same characters in two strings, or equal elements in two lists. `==` is true when they are the same object. For integers, characters, symbols, `#t` and `#f` the two tests agree. For anything else, use `=` unless you mean the object itself. (On ROSLIN two strings with the same characters are also `==`. Other Dylans do not promise that.)

```dylan
"abc" = "abc"               // => #t
let a = list(1, 2);
let b = list(1, 2);
a = b                       // => #t
a == b                      // => #f
a == a                      // => #t
```

`~=` and `~==` are their opposites. Two values of different kinds are not equal, and comparing them with `=` is not an error. However, it is an error to compare two values that have no order with `<`.

```dylan
3 = "3"                     // => #f
3 < 4                       // => #t
"apple" < "pear"            // => #t
```

### And, or, not

`a & b` is `b` if `a` is true, and otherwise `#f`. `a | b` is `a` if `a` is true, and otherwise `b`. The second operand is evaluated only if it is needed. `~a` is `#t` if `a` is `#f`, and `#f` for anything else.

```dylan
1 < 2 & 2 < 3               // => #t
#f | "a default"            // => "a default"
~0                          // => #f
```

A program can define what `=`, `<`, `+`, `-`, `*`, `/` and `^` mean for its own classes (see [Generic functions](06-generic-functions.md#methods-on-operators)).

## begin

```
begin
  BODY
end
```

A body is a series of expressions separated by `;`. They are evaluated in order, and the value of the body is the value of the last. `begin` provides a body, with its own variables, where a single expression is expected.

```dylan
let area = begin
             let side = 5;
             side * side
           end;
area                        // => 25
```
