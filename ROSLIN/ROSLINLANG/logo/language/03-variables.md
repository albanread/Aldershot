# Variables

`make` gives a name a value. The name has a `"` before it, because the name itself is meant. `:` before it asks for the value.

```logo
? make "size 10
? print :size
10
? make "size :size + 1
? print :size
11
? print :weight
weight has no value
```

A variable made like this exists until it is erased, and every procedure can see it.

## Inside a procedure

Inputs belong to the procedure, and are discarded when it ends. `local` declares more names of that kind, and `localmake` declares one and gives it a value.

```logo
? to area :r
> localmake "pi 3.14159
> output :pi * :r * :r
> end
area defined
? print area 2
12.56636
? print namep "pi
false
```

While a procedure runs, the procedures that it calls can see its inputs and locals, and change them. Many languages do not work like that. The value of `:x` is decided by the calling procedures, and not by where the procedure was written.

```logo
? to outer :x
> inner
> print :x
> end
outer defined
? to inner
> print :x
> make "x 99
> end
inner defined
? outer 5
5
99
```

## A name that is worked out

Because names are words, a program can construct them.

```logo
? make word "colour 1 "red
? print :colour1
red
? print thing word "colour 1
red
```

## Properties

A name can also have a list of properties, each with a value. This list is unrelated to the variable of that name.

```logo
? pprop "ann "age 34
? pprop "ann "town "Leeds
? print gprop "ann "age
34
? show plist "ann
[town Leeds age 34]
? remprop "ann "age
? show plist "ann
[town Leeds]
```
