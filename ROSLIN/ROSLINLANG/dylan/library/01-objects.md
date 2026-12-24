# Objects

These functions work on objects of every kind. They, and everything else in this part, are available to a program without naming a library.

## Making and converting

### make

`make(CLASS, KEYWORD: VALUE, ...)` creates an object. See [Classes and objects](../language/05-classes.md#making-an-object) for the program's own classes. The chapters of this part list the keywords that the library's classes accept.

### as

`as(CLASS, X)` converts X to an object of the class. If X already is one, it is returned unchanged.

| From | To |
|---|---|
| a character | `<integer>`, its code |
| an integer | `<character>`, and `<float>` |
| a string | `<symbol>` |
| a symbol | `<string>` |
| a collection | another kind: `<list>`, `<vector>`, `<string>` (if it contains characters) and others |

```dylan
as(<integer>, 'A')              // => 65
as(<character>, 66)             // => 'B'
as(<float>, 3)                  // => 3.0
as(<symbol>, "red")             // => #"red"
as(<string>, #"red")            // => "red"
as(<list>, "abc")               // => #('a', 'b', 'c')
as(<vector>, #(1, 2))           // => #[1, 2]
```

A float is converted to an integer by `round`, `truncate`, `floor` or `ceiling`, which determine the rounding. A number is converted to a string by [`integer-to-string`](02-numbers.md#numbers-and-strings) or `format-to-string`.

A program can define `as` for its own classes, with a method on `singleton` of the class:

```dylan
define class <money> (<object>) slot pence, init-keyword: pence:; end class;

define method as (class == <string>, m :: <money>) => (s :: <string>)
  format-to-string("%d.%d", truncate/(m.pence, 100), modulo(m.pence, 100))
end method;

as(<string>, make(<money>, pence: 1250))        // => "12.50"
```

## Comparing

`=`, `==`, `~=`, `~==`, `<`, `>`, `<=` and `>=` are described in [Variables and expressions](../language/02-variables-and-expressions.md#operators).

### min, max

`min(A, B, ...)` and `max(A, B, ...)` return the least and the greatest. They work on any values that `<` can compare.

```dylan
max(3, 9, 4)                    // => 9
min("pear", "apple")            // => "apple"
```

## Asking

`instance?`, `object-class`, `subtype?` and the others are described in [Classes and objects](../language/05-classes.md#asking-about-objects).

### object-id

`object-id(X)` returns a number that identifies the object for as long as it exists. `%=` writes this number for an object that has no better printed form, as in `{<point> 3}`.

## Doing nothing

`identity(X)` returns X. `ignore(X, ...)` and `ignorable(X, ...)` declare that a variable is deliberately unused.

## Checking what must be true

### assert

`assert(TEST, MESSAGE, ARGUMENT, ...)` signals an error if the test is false. The message may be omitted. `debug-assert` is the same.

```dylan
assert(1 + 1 = 2);
block () assert(1 > 2, "%d is not more than %d", 1, 2) exception (e :: <error>) "failed" end        // => "failed"
```

## Changing a variable by some amount

`inc!(PLACE)` and `dec!(PLACE)` add and subtract 1, or the amount given after the place. The place may be a variable, a slot or an element.

```dylan
let v = vector(5, 6);
inc!(v[0]);
inc!(v[1], 10);
v                               // => #[6, 16]
```
