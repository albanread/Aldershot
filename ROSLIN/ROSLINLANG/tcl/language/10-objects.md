# Objects

Tcl has a built-in object system, TclOO. A class defines methods and variables. An object is an instance of a class, and is also a command. Classes are themselves objects, instances of the class `oo::class`. TclOO is always loaded, and `package require TclOO` returns its version.

## A first class

```tcl
oo::class create Counter {
    variable count
    constructor {{start 0}} { set count $start }
    method next {} { incr count }
    method value {} { return $count }
}

set c [Counter new 10]
$c next          ;# 11
$c next          ;# 12
$c value         ;# 12
$c destroy
```

An object is a command whose first argument names a method. Each object has its own namespace, which contains its variables. A method's body runs in that namespace, and the `variable` declaration in the class makes `count` visible in every method.

Methods whose names start with a lower-case letter are exported, so any caller may call them. Other methods are unexported and can be called only from inside the object, with [my](#my).

## Classes and objects

In TclOO every object is an instance of a class, and a class is itself an object. The class `oo::object` is the root of every class's superclasses, and `oo::class` is the class of every class, itself included.

```mermaid
flowchart BT
    I["origin, an object"] -->|"instance of"| P["Point, a class"]
    P -->|"superclass"| OB["oo::object"]
    P -->|"instance of"| CL["oo::class"]
    CL -->|"superclass"| OB
    CL -->|"instance of"| CL
    OB -->|"instance of"| CL
```

When you call a method on an object, TclOO builds a call chain: any filters first, then the methods of the mixins, the object's own methods, the methods of its class and then those of each superclass in turn. The first method in the chain runs, and [next](#next) passes control to the one after it.

### oo::class

```tcl
oo::class create name ?definitionScript?
oo::class new ?definitionScript?
```

`oo::class` is the class of classes. `create` makes a class called `name`, and `new` makes one with a generated name. The definition script is run by [oo::define](#oodefine). The result is the class's fully qualified name.

Every class has these methods:

| Method | Purpose |
|---|---|
| `create name ?arg ...?` | Creates an instance called `name`, passing the arguments to the constructor |
| `new ?arg ...?` | Creates an instance with a generated name, such as `::oo::Obj12` |
| `createWithNamespace name ns ?arg ...?` | Creates an instance whose namespace is `ns`. Unexported. |

```tcl
oo::class create Point {
    variable x y
    constructor {px py} { set x $px; set y $py }
    method coords {} { list $x $y }
}
Point create origin 0 0
origin coords      ;# 0 0
```

See also: [oo::object](#ooobject), [oo::define](#oodefine).

### oo::object

```tcl
oo::object create name
oo::object new
```

This is the root class. Every object is an instance of `oo::object`, directly or through its class. Its methods are inherited by every object:

| Method | Purpose |
|---|---|
| `destroy` | Deletes the object, running its destructors |
| `eval ?arg ...?` | Runs a script inside the object's namespace. Unexported. |
| `unknown name ?arg ...?` | Called when a method does not exist. The default raises `unknown method "name": must be ...`. Unexported. |
| `variable ?name ...?` | Links object variables into the calling method, as [variable](03-variables.md#variable) does. Unexported. |
| `varname name` | Returns the fully qualified name of an object variable, for use with [vwait](12-events.md#vwait), [trace](../library/11-introspection.md#trace) and the like. Unexported. |
| `<cloned> source` | Called on a new object made by [oo::copy](#oocopy). Unexported. |

See also: [oo::class](#ooclass), [oo::abstract](#ooabstract).

### oo::abstract

```tcl
oo::abstract create name ?definitionScript?
```

Creates a class that cannot itself have instances, although its subclasses can. Calling `new` or `create` on it is an error.

See also: [oo::object](#ooobject), [oo::singleton](#oosingleton).

### oo::singleton

```tcl
oo::singleton create name ?definitionScript?
```

Creates a class that has at most one instance. The first `new` creates it, and later calls of `new` return the same object. The class has no `create` or `createWithNamespace` method. The instance's `destroy` method reports an error, and so does an attempt to copy it with [oo::copy](#oocopy). Give the constructor no arguments.

See also: [oo::abstract](#ooabstract), [oo::configurable](#ooconfigurable).

### oo::configurable

```tcl
oo::configurable create name ?definitionScript?
```

Creates a class whose instances have properties, declared with [property](#property), and a `configure` method to read and set them.

```tcl
oo::configurable create Window {
    property title -kind readwrite
    property width
}
set w [Window new]
$w configure -title Notes -width 640
$w configure -title        ;# Notes
$w configure               ;# -title Notes -width 640
```

See also: [oo::singleton](#oosingleton), [oo::copy](#oocopy).

### oo::copy

```tcl
oo::copy sourceObject ?targetObject? ?targetNamespace?
```

Creates a new object that is a copy of `sourceObject`, with the same class, mixins, filters, object methods and variables. The copy's `<cloned>` method runs. It returns the new object's name.

See also: [oo::configurable](#ooconfigurable), [oo::singleton](#oosingleton).

## Defining classes

### oo::define

```tcl
oo::define class definitionScript
oo::define class subcommand ?arg ...?
```

Changes the definition of a class. The script runs with these definition commands available:

| Command | Purpose |
|---|---|
| `constructor argList body` | The constructor, run by `new` and `create` |
| `destructor body` | The destructor, run by `destroy` |
| `method name ?option? argList body` | A method. The option is `-export`, `-unexport` or `-private`. |
| `classmethod name ?argList body?` | A method that can be called on the class itself and is inherited by subclasses |
| `forward name cmdName ?arg ...?` | A method that calls another command with the arguments appended |
| `deletemethod name ?name ...?` | Removes methods |
| `renamemethod from to` | Renames a method |
| `export name ?name ...?` | Makes methods callable from outside |
| `unexport name ?name ...?` | Makes methods callable only through `my` |
| `private script` or `private cmd ...` | Runs definition commands whose methods and variables are private to this class |
| `superclass ?-slotOp? class ...` | The class's superclasses |
| `mixin ?-slotOp? class ...` | Classes mixed in to the class |
| `filter ?-slotOp? method ...` | Methods run around every method call |
| `variable ?-slotOp? name ...` | Variables made visible in every method |
| `property name ?option ...? ...` | Properties, on a configurable class |
| `initialise script` | A script run once in the class's namespace. Also spelt `initialize`. |
| `definitionnamespace ?kind? namespace` | The namespace in which the definitions of subclasses or instances are looked for |
| `self script` or `self cmd ...` | Runs [oo::objdefine](#ooobjdefine) commands on the class object itself |

```tcl
oo::define Point method distance {other} {
    lassign [$other coords] ox oy
    expr {hypot($x - $ox, $y - $oy)}
}
```

See also: [oo::objdefine](#ooobjdefine), [property](#property).

### oo::objdefine

```tcl
oo::objdefine object definitionScript
oo::objdefine object subcommand ?arg ...?
```

Changes one object's own definition. Its commands are `class`, `deletemethod`, `export`, `filter`, `forward`, `method`, `mixin`, `private`, `property`, `renamemethod`, `self`, `unexport` and `variable`. They work as in [oo::define](#oodefine) but affect only that object. `class` changes the object's class.

```tcl
oo::objdefine origin method describe {} { return "the origin" }
```

See also: [oo::define](#oodefine), [property](#property).

### property

```tcl
property name ?-kind readable|writable|readwrite? ?-get script? ?-set script? ?name ...?
```

A definition command for a configurable class. It declares the property `name`, which `configure` reads and writes as `-name`. The value is kept in an object variable of the same name unless `-get` and `-set` supply method bodies that read and write it. `-kind` makes a property read-only (`readable`), write-only (`writable`) or both (`readwrite`, the default). The `-set` body receives the new value as `value`.

See also: [oo::objdefine](#ooobjdefine), [Slots](#slots).

### Slots

`superclass`, `mixin`, `filter` and `variable` are slots, which are lists kept by the class. A slot command takes an operation before its values:

| Operation | Effect |
|---|---|
| `-set` | Replaces the list. This is the default for `superclass` and `mixin`. |
| `-append` | Adds to the end. This is the default for `filter` and `variable`. |
| `-appendifnew` | Adds the values that are not already present |
| `-prepend` | Adds to the start |
| `-remove` | Removes the values |
| `-clear` | Empties the list |

```tcl
oo::define Point superclass -set Shape
oo::define Point variable -append colour
```

See also: [property](#property), [oo::objdefine](#ooobjdefine).

## Inside a method

### my

```tcl
my method ?arg ...?
```

Calls a method of the current object, including an unexported one. It is available inside every method body.

```tcl
oo::class create Account {
    variable balance
    constructor {} { set balance 0 }
    method deposit {n} { my Change $n }
    method Change {n} { incr balance $n }
}
```

See also: [self](#self), [next](#next).

### self

```tcl
self ?subcommand?
```

Inside a method, returns information about the current call:

| Subcommand | Result |
|---|---|
| (none) or `object` | The current object's name |
| `class` | The class that declared the running method |
| `method` | The running method's name |
| `namespace` | The object's namespace |
| `caller` | The class, object and method that called this one |
| `next` | The class or object and method that [next](#next) would call, or an empty list |
| `target` | In a filter, the class and method being filtered |
| `filter` | In a filter, where the filter was declared |
| `call` | The full call chain and the position in it |

See also: [my](#my), [next](#next).

### next

```tcl
next ?arg ...?
```

Calls the next method in the call chain, usually the same method in a superclass, with the given arguments, and returns its result. In a constructor it calls the superclass's constructor.

```tcl
oo::class create Square {
    superclass Point
    constructor {px py side} {
        next $px $py
        my variable s
        set s $side
    }
}
```

See also: [self](#self), [nextto](#nextto).

### nextto

```tcl
nextto class ?arg ...?
```

Calls the implementation of the current method provided by `class`, which must be later in the call chain.

See also: [next](#next), [callback](#callback).

### callback

```tcl
callback method ?arg ...?
```

Returns a command prefix that calls `method` on the current object, with the arguments. It is used to pass a method to [after](12-events.md#after), a binding or a trace. `mymethod` is another name for it.

```tcl
method start {} { after 1000 [callback tick] }
```

See also: [nextto](#nextto), [mymethod](#mymethod).

### mymethod

```tcl
mymethod method ?arg ...?
```

The same as [callback](#callback).

See also: [callback](#callback), [classvariable](#classvariable).

### classvariable

```tcl
classvariable name ?name ...?
```

Inside a method, links each variable of the class's own namespace into the method. All instances share these variables.

See also: [mymethod](#mymethod), [link](#link).

### link

```tcl
link method ?method ...?
link {command method} ?...?
```

Inside a method, creates a command in the object's namespace that calls `method`. With a pair, the command is named `command`. This lets the object's methods be called by name from scripts run in its namespace.

See also: [classvariable](#classvariable), [mymethod](#mymethod).

## Examining objects

`info object` and `info class` describe objects and classes. They are subcommands of [info](../library/11-introspection.md#info).

### info object

```tcl
info object subcommand object ?arg ...?
```

| Subcommand | Result |
|---|---|
| `call object method` | The call chain for the method |
| `class object ?class?` | The object's class, or with `class`, whether the object is an instance of it |
| `creationid object` | A unique number for the object |
| `definition object method` | The argument list and body of an object method |
| `filters object` | The object's filters |
| `forward object method` | The command an object forwarded method calls |
| `isa kind object ?arg?` | Whether it is an `object`, a `class`, a `metaclass`, has a `mixin`, or is of a type (`typeof`) |
| `methods object ?-all? ?-private? ?-scope s?` | The object's methods |
| `methodtype object method` | The kind of method: `method`, `forward` and so on |
| `mixins object` | The object's mixins |
| `namespace object` | The object's namespace |
| `properties object ?-all? ?-readable\|-writable?` | The object's properties |
| `variables object ?-private?` | The variables declared with `variable` on the object |
| `vars object ?pattern?` | The variables in the object's namespace |

See also: [info class](#info-class).

### info class

```tcl
info class subcommand class ?arg ...?
```

| Subcommand | Result |
|---|---|
| `call class method` | The call chain for the method on an instance |
| `constructor class` | The constructor's argument list and body |
| `definition class method` | A method's argument list and body |
| `definitionnamespace class ?kind?` | The definition namespace |
| `destructor class` | The destructor's body |
| `filters class` | The class's filters |
| `forward class method` | The command a forwarded method calls |
| `instances class ?pattern?` | The class's instances |
| `methods class ?-all? ?-private? ?-scope s?` | The class's methods |
| `methodtype class method` | The kind of method |
| `mixins class` | The class's mixins |
| `properties class ?-all? ?-readable\|-writable?` | The class's properties |
| `subclasses class ?pattern?` | The class's subclasses |
| `superclasses class` | The class's superclasses |
| `variables class ?-private?` | The class's declared variables |

```tcl
info class instances Point      ;# ::origin
info object class origin        ;# ::Point
```

See also: [info object](#info-object).

## See also

- [Procedures](06-procedures.md)
- [Namespaces](07-namespaces.md)
