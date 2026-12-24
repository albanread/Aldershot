# Arrays and macros

## Arrays

A list has to be traversed to reach a place in the middle of it. An array has a fixed number of places, each of which is reached directly and can be changed.

```logo
? make "a array 5
? setitem 1 :a "first
? setitem 5 :a 99
? show :a
{first [] [] [] 99}
? print item 5 :a
99
? print count :a
5
? show listtoarray [a b c]
{a b c}
? show arraytolist {a b c}
[a b c]
```

Places are numbered from 1. `(array 5 0)` makes an array whose first place is numbered 0.

```logo
? make "z (array 3 0)
? setitem 0 :z "zero
? print item 0 :z
zero
```

`mdarray` makes an array with several dimensions, used with `mditem` and `mdsetitem`.

```logo
? make "board mdarray [3 3]
? mdsetitem [2 3] :board "x
? print mditem [2 3] :board
x
```

## Stacks and queues

`push` and `pop` work on a list held in a variable, and are given the variable's name. `queue` adds an item at the end, and `dequeue` removes one from the front.

```logo
? make "s []
? push "s 1 push "s 2
? print pop "s
2
? show :s
[1]
```

## Macros

A macro's result is a list of instructions, which Logo runs where the macro was called. A macro can therefore provide a new kind of control.

```logo
? .macro unless :test :do
> output ifelse :test [[]] [:do]
> end
unless defined
? unless 1 = 2 [print "different]
different
? unless 1 = 1 [print "different]
```
