# Classes and objects

## define class

```
define class <NAME> (SUPERCLASS, ...)
  slot NAME;
  slot NAME :: TYPE = DEFAULT, init-keyword: KEYWORD:;
  ...
end class <NAME>;
```

Defines a class. The superclasses are listed in the parentheses. Every class has at least one, and all classes descend from `<object>`. A slot is a place in each object that holds a value.

```dylan
define class <account> (<object>)
  constant slot owner :: <string>, required-init-keyword: owner:;
  slot balance :: <integer> = 0, init-keyword: balance:;
end class <account>;

let a = make(<account>, owner: "Ada", balance: 50);
a.owner                     // => "Ada"
a.balance := a.balance + 25;
a.balance                   // => 75
a.balance := "much";        // error: "much" is not an instance of <integer>
```

Methods are not written inside the class. They belong to [generic functions](06-generic-functions.md), and can be added anywhere.

### Slots

| Written | Meaning |
|---|---|
| `slot x` | A slot, read by `obj.x` and changed by `obj.x := v` |
| `slot x :: TYPE` | It accepts only values of the type |
| `slot x = EXPRESSION` | Its initial value, if `make` is not given one. It is evaluated again for each object |
| `init-value: EXPRESSION` | The same as `= EXPRESSION` |
| `init-function: F` | Its initial value is the result of `F()` |
| `init-keyword: K:` | `make` accepts `K: value` for it |
| `required-init-keyword: K:` | The same, and omitting it is an error |
| `setter: #f` | It has no setter, and cannot be changed |
| `setter: NAME` | Its setter has this name instead of `x-setter` |
| `constant slot x` | The same as `setter: #f` |

Reading a slot that has never had a value is an error. `slot-initialized?(obj, x)` reports whether it has one.

```dylan
define class <task> (<object>)
  slot notes = make(<stretchy-vector>);
  slot finished-on;
end class;

let t = make(<task>);
add!(t.notes, "begin");
t.notes                             // => {stretchy vector "begin"}
make(<task>).notes                  // => {stretchy vector }
slot-initialized?(t, finished-on)   // => #f
t.finished-on                       // error: slot finished-on is unbound
```

### Where a slot is kept

A word before `slot` states where its value is kept.

| Word | There is |
|---|---|
| `instance` | one in each object. This is the meaning of `slot` alone |
| `class` | one, shared by the class and all its subclasses |
| `each-subclass` | one for the class, and one for each subclass |
| `virtual` | none. The program defines the getter and, if it wants one, the setter |

```dylan
define class <ticket> (<object>)
  class slot sold :: <integer> = 0;
  slot pounds = 10;
  virtual slot pence;
end class;

define method pence (t :: <ticket>) t.pounds * 100 end;
define method pence-setter (p, t :: <ticket>) t.pounds := truncate/(p, 100); p end;

let one = make(<ticket>);
let two = make(<ticket>);
one.sold := 2;
two.sold                            // => 2
one.pence := 2500;
one.pounds                          // => 25
```

## Making an object

### make

```
make(CLASS, KEYWORD: VALUE, ...)
```

Creates an object of the class. A keyword must be one that the class accepts: the keyword of one of its slots or of a superclass's slot, one in a `keyword` clause, or one named by an `initialize` method for the class. Any other keyword is an error, so that a misspelt keyword is detected.

```dylan
define class <point> (<object>)
  slot x = 0, init-keyword: x:;
  slot y = 0, init-keyword: y:;
end class;

make(<point>, x: 3).x               // => 3
make(<point>, z: 3)                 // error: make: <point> does not take the keyword `z:`
```

### initialize

`make` fills the slots and then calls `initialize` with the object and the keywords it was given. A class that needs further initialisation defines a method for it. Call `next-method()` first, so that the superclasses are initialised.

```dylan
define class <circle> (<object>)
  slot radius, init-keyword: radius:;
end class;

define method initialize (c :: <circle>, #key diameter)
  next-method();
  if (diameter) c.radius := diameter / 2 end;
end method;

make(<circle>, radius: 4).radius    // => 4
make(<circle>, diameter: 10).radius // => 5
```

## Subclasses

A class has all the slots of its superclasses, and the methods written for them work on its objects.

```dylan
define class <animal> (<object>)
  slot name, required-init-keyword: name:;
  slot legs = 4, init-keyword: legs:;
end class;

define class <bird> (<animal>)
  inherited slot legs = 2;
  slot can-fly? = #t, init-keyword: can-fly?:;
end class;

let owl = make(<bird>, name: "Owl");
owl.legs                            // => 2
instance?(owl, <animal>)            // => #t
object-class(owl)                   // => {class <bird>}
```

| Clause | What it does in a subclass |
|---|---|
| `inherited slot x = EXPRESSION` | Gives the slot a different initial value. The slot itself belongs to the superclass |
| `keyword K:, init-value: EXPRESSION` | Gives the keyword a default. If no slot has the keyword, it is passed to `initialize` |
| `required keyword K:` | `make` must be given it |

### Several superclasses

A class may have more than one superclass. This is often used for classes that add one ability and are not intended to be used alone.

```dylan
define class <priced> (<object>)
  slot price = 0, init-keyword: price:;
end class;

define class <book> (<object>)
  slot title, init-keyword: title:;
end class;

define class <shop-book> (<priced>, <book>)
end class;

let b = make(<shop-book>, title: "Dylan", price: 20);
b.title                             // => "Dylan"
b.price                             // => 20
all-superclasses(<shop-book>)       // => #[{class <shop-book>}, {class <priced>}, {class <book>}, {class <object>}]
```

The last line is the class precedence list, which contains the class and every class it inherits from, nearest first. Methods are searched for in this order. A class precedes its superclasses, and they appear in the order in which they are written. If two classes require opposite orders, defining a class that inherits from both is an error.

Two superclasses may not both have a slot of the same name, unless it comes from a class they share.

### Words before class

| Word | Meaning |
|---|---|
| `abstract` | `make` of the class itself is an error. The class exists only to be a superclass |
| `sealed`, `open` | Whether other libraries may add subclasses. This helps the compiler (see [Generic functions](06-generic-functions.md#sealing)) |
| `primary`, `free`, `concrete` | Accepted for programs from other Dylans, and change nothing |

```dylan
define abstract class <shape> (<object>) end class;
make(<shape>)                       // error: make: <shape> is an abstract class
```

## Asking about objects

| Function | Returns |
|---|---|
| `instance?(x, TYPE)` | whether the object is an instance of the class or type |
| `object-class(x)` | its class |
| `subtype?(A, B)` | whether every A is a B |
| `direct-superclasses(C)`, `direct-subclasses(C)` | the classes immediately above and below |
| `all-superclasses(C)` | the class precedence list |
| `slot-initialized?(x, GETTER)` | whether the slot has a value |
