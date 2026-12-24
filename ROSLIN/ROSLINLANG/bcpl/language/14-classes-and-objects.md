# Classes and objects

An object keeps some data together with the routines that work on it. A class describes a kind of object: the fields that each object has, and its methods, which are the routines and functions that belong to it. This chapter describes how to declare classes, how to create and use their objects, and when the objects are freed.

Nothing in BCPL requires classes. A program that does not use them compiles and runs exactly as it would if they did not exist.

```bcpl
CLASS Counter $(
    LET count = 0
    ROUTINE add(n) BE count := count + n
    FUNCTION value() = count
$)

LET START() BE $(
    LET c = NEW Counter()
    c.add(2)
    c.add(3)
    WRITEF("%d*N", c.value())           // 5
$)
```

A longer first example is `Examples.Shapes`. `Examples.Pond` is an animation whose fish and ducks are objects, and `Examples.Timers` is a desktop program whose windows are objects.

## Declaring a class

### CLASS

```bcpl
CLASS Name $( members $)
CLASS Name EXTENDS Base $( members $)
CLASS Name EXTENDS Base MANAGED $( members $)
ABSTRACT CLASS Name $( members $)
```

`CLASS` declares a class. It is a top-level declaration, so write it outside any procedure. Classes may be declared in any order, and may refer to each other. `BE` may be written before the opening bracket, and `{` and `}` may be used instead of `$(` and `$)`.

### DECL

```bcpl
DECL name, name AS Type, ...
```

`DECL` declares fields without first values. Each starts as 0. A field can have a type after `AS`, as described in [the types of fields](#the-types-of-fields).

### Fields with first values

`LET` and `FLET` in a class declare fields with first values. Every new object has the first values, whatever its `CREATE` does.

```bcpl
CLASS Lamp $(
    LET lit, watts = FALSE, 60
    FLET hours = 0.0
$)
```

### ROUTINE and FUNCTION

```bcpl
ROUTINE name(params) BE statement
FUNCTION name(params) = expression
FUNCTION name(params) AS Type = expression
```

`ROUTINE` and `FUNCTION` declare the class's methods. A routine returns nothing and a function returns the value of its expression, which is often a `VALOF`. `LET name(params) BE` and `LET name(params) =` declare the same two kinds of method.

Inside a method, the fields of the object are used by their plain names. A parameter or a local variable hides a field of the same name, and `SELF.name` then reaches the field.

A parameter holds one 64-bit word, so an `FQUAD` or an `FOCT` cannot be passed to a method. Keep it in a field, or pass the object that contains it.

## Creating and using objects

### NEW

```bcpl
NEW Name(arguments)
NEW Name
```

`NEW` creates an object and returns it. The steps are always the same:

1. All the fields are set to 0.
2. The fields with first values receive them, those of the base class first.
3. The class's `CREATE` method is called with the arguments. If the class has none, the nearest `CREATE` among its base classes is called.

If neither the class nor its base classes have a `CREATE`, `NEW` takes no arguments.

An object is a word, so it can be stored in a variable, a vector, a list or another object's field. Assigning it does not copy the object. Both variables then refer to the same one.

### Members

```bcpl
object.field
object.method(arguments)
object.field := value
```

A dot reaches a member of an object. Write the brackets of a method even if it has no arguments. `object OF field` is another way to write `object.field`. `@object.field` is the field's address.

### SELF

`SELF` in a method is the object that the method was called for. Use `SELF.name(...)` to call another method of the same object, and `SELF` alone to pass the object to another routine. It cannot be assigned to.

### CREATE

`CREATE` is the class's constructor. It is a `ROUTINE`, and it may have parameters.

```bcpl
CLASS Point $(
    DECL x, y
    ROUTINE CREATE(ax, ay) BE $( x, y := ax, ay $)
    FUNCTION sum() = x + y
$)

LET START() BE $(
    LET p = NEW Point(3, 4)
    WRITEF("%d,%d %d*N", p.x, p.y, p.sum())     // 3,4 7
$)
```

`CREATE` does not call the base class's `CREATE` by itself, because only the class knows which arguments to pass. Call it with `SUPER.CREATE(...)`.

### RELEASE

`RELEASE` is the class's destructor. It is a `ROUTINE` without parameters, and it is called when the object is freed. Write one when an object has something else to give back, such as a vector, a file or another object. A `RELEASE` in a class that extends another should end with `SUPER.RELEASE()`. That call is also accepted when the base class has no `RELEASE`, and then does nothing.

## Extending a class

### EXTENDS

A class can extend one other class, its base class. It then has all the base class's fields and methods, and adds its own. An object of the new class can be used wherever one of the base class can.

A class may have its own version of a method of its base class. This is called overriding the method. The version that runs depends on the object, and not on the type of the variable that refers to it.

```bcpl
CLASS Animal $(
    DECL name
    ROUTINE CREATE(n) BE name := n
    FUNCTION noise() = "..."
    ROUTINE speak() BE WRITEF("%s says %s*N", name, SELF.noise())
$)

CLASS Dog EXTENDS Animal $(
    FUNCTION noise() = "woof"
$)

CLASS Puppy EXTENDS Dog $(
    ROUTINE CREATE(n) BE SUPER.CREATE(JOIN(LIST("little ", n), ""))
    FUNCTION noise() = JOIN(LIST(SUPER.noise(), SUPER.noise()), "-")
$)

LET START() BE $(
    LET pets = LIST(NEW Animal("Slug"), NEW Dog("Rex"), NEW Puppy("Bit"))
    FOREACH p AS Animal IN pets DO p.speak()
    // Slug says ...
    // Rex says woof
    // little Bit says woof-woof
$)
```

The two versions must have the same number of parameters and the same types, and both must be routines or both functions. A field cannot have the name of a member of the base class, unless that member is private.

### SUPER

`SUPER.name(...)` calls the base class's version of a method. If the base class has none, it is the nearest version above that.

### VIRTUAL

`VIRTUAL` before a method states that classes are expected to override it. It is for the reader, because every method may be overridden unless it is `FINAL` or private.

### FINAL

`FINAL` before a method means that no class may override it.

### ABSTRACT

```bcpl
ABSTRACT CLASS Name $(
    ABSTRACT ROUTINE name(params)
    ABSTRACT FUNCTION name(params) AS Type
$)
```

An `ABSTRACT` method has no body. Each class that extends the class must supply one, or be abstract itself. A class with an abstract method must be an `ABSTRACT CLASS`, and `NEW` cannot create an object of an abstract class. An abstract class can have ordinary fields and methods as well.

```bcpl
ABSTRACT CLASS Shape $(
    ABSTRACT FUNCTION area() AS FLOAT
    ROUTINE show() BE $( FWRITE(SELF.area()); NEWLINE() $)
$)
CLASS Square EXTENDS Shape $(
    DECL side AS FLOAT
    ROUTINE CREATE(s AS FLOAT) BE side := s
    FUNCTION area() = side * side
$)

LET START() BE $(
    LET s = NEW Square(1.5)
    s.show()                            // 2.25
$)
```

`ABSTRACT` has a meaning only in these positions. Elsewhere it can be the name of a variable.

### PUBLIC

### PRIVATE

### PROTECTED

A member is public unless the class says otherwise. A private member can be used only by the methods of its own class. A protected member can also be used by the methods of the classes that extend it.

`PRIVATE:` with a colon applies to all the members that follow, until the next such line. `PRIVATE` in front of a member applies to that member alone. `PUBLIC` and `PROTECTED` work in the same way.

```bcpl
CLASS Account $(
    PRIVATE: DECL pence
    PUBLIC:
    ROUTINE pay(p) BE IF SELF.allowed(p) DO pence := pence + p
    FUNCTION balance() = pence
    PRIVATE FUNCTION allowed(p) = p > 0
$)

LET START() BE $(
    LET a = NEW Account()
    a.pay(250); a.pay(-1000)
    WRITEF("%d*N", a.balance())         // 250
$)
```

A class that extends another may give a private member's name to one of its own members, because it cannot see the private one. The two are separate.

## The class of an object

### AS with a class

The compiler follows the class of each object, from `NEW`, through variables, fields, parameters and the results of functions. When it knows the class it can check the names of members and the number of arguments, and it can make the quickest call.

`AS` with the name of a class tells the compiler what it cannot see for itself. It can follow a parameter, a variable, a field, a function's parameters and the name in a `FOREACH`.

```bcpl
LET longest(a AS Animal, b AS Animal) = ...
FOREACH s AS Shape IN shapes DO ...
DECL next AS Node
```

`AS` is not checked when the program runs. Use [`AS_CLASS`](#as_class) if the object might be of another class.

### Objects of an unknown class

A parameter without `AS` can be an object of any class. The compiler then finds the member by its name when the program runs, so the same routine works for classes that have nothing in common.

```bcpl
CLASS Duck $( FUNCTION noise() = "quack" $)
CLASS Door $( FUNCTION noise() = "creak" $)

LET hear(x) BE WRITEF("%s*N", x.noise())

LET START() BE $(
    hear(NEW Duck())                    // quack
    hear(NEW Door())                    // creak
$)
```

Such a call takes longer than one whose class is known. If no class in the program has a member of that name, it is an error. It is also an error if the members of that name have different types, for example a float in one class and a string in another, because the compiler must know which kind of value to expect.

### ISMEMBER

```bcpl
ISMEMBER(object, Class)
```

`ISMEMBER` returns `TRUE` if the object is of the class or of one that extends it, and `FALSE` if it is not, or if it is nil.

### AS_CLASS

```bcpl
AS_CLASS(object, Class)
```

`AS_CLASS` returns the object, after checking that it is of the class or of one that extends it. If it is not, the program stops. Nil is accepted. The compiler then knows the result's class.

```bcpl
CLASS A $( DECL n $)
CLASS B EXTENDS A $( FUNCTION hello() = "hello from B" $)

LET greet(a AS A) BE
    TEST ISMEMBER(a, B) THEN WRITEF("%s*N", AS_CLASS(a, B).hello())
    ELSE WRITEF("only an %s*N", CLASSNAME(a))

LET START() BE $(
    greet(NEW B())                      // hello from B
    greet(NEW A())                      // only an A
$)
```

### CLASSNAME

`CLASSNAME(object)` returns the name of the object's class, as a string. For nil it returns an empty string.

A program can have its own routine called `ISMEMBER`, `AS_CLASS`, `CLASSNAME` or `DISPOSE`. Its routine is then used instead.

## Nil

A variable that should refer to an object, but contains 0, is called nil. [The null word](02-values-and-types.md#the-null-word), `?`, has the same value. Fields declared by `DECL` start as nil, so it is a convenient end for a chain of objects.

Using a member of nil stops the program with the line and the name of the member:

```
BCPL: the program stopped: line 12: nil has no `next`
```

`AND`, `OR`, `&` and `|` always evaluate both operands. A test such as `p & p.x > 0` therefore stops when `p` is nil. Write one `IF` inside another instead.

## The types of fields

A field keeps the type of its value, so float arithmetic and packs work in classes as they do elsewhere. The compiler finds the type in this order:

1. The type after `AS` in `DECL`, for example `DECL speed AS FLOAT`.
2. The type of the first value, for a field declared by `LET`. A field declared by `FLET` is a float.
3. The type of the values that the program assigns to the field, if they are all of the same type. A parameter of `CREATE` that is assigned to a float field is a float too.

Otherwise the field is a plain word. It is good practice to use `AS FLOAT` for a field that contains a float, because it tells the reader as well.

An integer that is assigned to a `FLOAT` field is converted, and so is a float that is assigned to an `INT` field. `FQUAD` and `FOCT` fields occupy 16 and 32 bytes, and their lanes can be read and assigned in place, as in `b.colour.|2| := 0.5`.

The versions of a method in a class and in the classes that extend it return the same type. If the base class's version returns an integer and another a float, both return floats, and the integer is converted. `AS` after the parameters fixes the type.

## When objects are freed

Objects are freed in one of four ways. There is no garbage collector for them, so that `RELEASE` always runs at a known time.

### DISPOSE

```bcpl
DISPOSE(object)
```

`DISPOSE` calls the object's `RELEASE`, if its class has one, and then frees the object. For nil it does nothing. Do not use the object afterwards.

Disposing of an object twice stops the program with a message. Calling a method of an object that has been freed usually does too, but reading one of its fields does not.

### USING

```bcpl
USING name = NEW Class(arguments) DO statement
```

`USING` disposes of the object when the statement ends, whether it ends normally or by `RETURN`, `RESULTIS`, `BREAK` or `LOOP`. When several are nested, the innermost is freed first.

```bcpl
CLASS Note $(
    DECL what
    ROUTINE CREATE(w) BE $( what := w; WRITEF("open %s*N", what) $)
    ROUTINE RELEASE() BE WRITEF("close %s*N", what)
$)

LET START() BE
    USING a = NEW Note("a") DO
        USING b = NEW Note("b") DO WRITES("working*N")
// open a, open b, working, close b, close a
```

A `GOTO` out of the statement does not dispose of the object. `USING` also accepts a value that is not an object, and then only declares the variable.

### MANAGED

An object of a `MANAGED` class that a `LET` creates with `NEW` is disposed of at the end of the `LET`'s block, as if by `USING`. Classes that extend a managed class are managed too. The object cannot be the result of its block, cannot be passed to `DISPOSE`, and its variable cannot be given another object. The compiler reports each of these. An object of a managed class that is created anywhere else, for example in an argument or for a field, is not disposed of automatically.

```bcpl
CLASS Busy MANAGED $(
    ROUTINE CREATE() BE WRITES("busy ")
    ROUTINE RELEASE() BE WRITES("done*N")
$)

LET START() BE
    FOR i = 1 TO 2 DO $(
        LET b = NEW Busy()
        WRITEF("%d ", i)
    $)
// busy 1 done
// busy 2 done
```

### Other objects

Any other object remains until the program ends. Its memory is then freed, but its `RELEASE` is not called.

There is one exception, which a program cannot detect. If a class has no `RELEASE`, and the compiler can prove that nothing refers to an object after the end of its block, the object's memory is freed there. A loop can therefore create any number of small objects without using more memory.

## Classes in several files

A class in a file that `GET` includes is used as if it were in the program.

A class in a [library module](11-modules-and-get.md#library-modules) has the module's name in front of its own, like the module's routines. A program can create objects of it and extend it.

```bcpl
// lib/zoo.bcl
ABSTRACT CLASS Animal $( ABSTRACT FUNCTION noise() $)

// the program
CLASS Cow EXTENDS zoo_Animal $( FUNCTION noise() = "moo" $)
```

Inside the module the class is called by its plain name, `Animal`. `CLASSNAME` returns `zoo_Animal`.

## Speed

A call of a method whose class is known is as fast as a call of a routine, if the method is `FINAL` or private, or if no class in the program overrides it. LLVM can then insert its code in place of the call. A call of a method that is overridden takes one more load from memory. A call for an object of unknown class takes some 50 to 120 nanoseconds, so use `AS` with a class's name in a loop that must be fast.

An object occupies 8 bytes and 8 more for each field. The memory of freed objects is used again for new ones.

## Errors

The messages are listed in [messages](../appendix/01-messages.md#classes). The errors that stop a running program are these:

| Message | Cause |
|---|---|
| ``line 12: nil has no `name` `` | A member of nil was used |
| ``line 12: `name` of something that is not an object`` | The value was a number, a string or a vector |
| ``line 12: `name` of an object that has been freed`` | The object had been disposed of |
| ``line 12: `Class` has no member named `name` `` | An object of unknown class was not of the kind expected |
| ``line 12: AS_CLASS wants a `B`, and this is an object of class `A` `` | `AS_CLASS` found an object of another class |
| `line 12: DISPOSE of an object that has been freed` | An object was disposed of twice |

## Differences from MacBCPL

MacBCPL on macOS uses the same syntax, but its objects are Cocoa objects. It has no `ABSTRACT`, `ISMEMBER`, `AS_CLASS`, `CLASSNAME` or `DISPOSE`, it ignores a message to nil, and it does not report a name that no class has. Objective-C messages in square brackets are not available on ROSLIN. A program for both should use the parts that they share.

## See also

- [Statements](05-statements.md#using)
- [Values and types](02-values-and-types.md)
- [Modules and GET](11-modules-and-get.md)
- [Messages](../appendix/01-messages.md)
