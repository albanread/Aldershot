# Blocks and control

A block is code in square brackets that is not run where it is written. Instead it becomes an object, a `BlockClosure`, which runs when it is sent `value`. Smalltalk uses blocks to write conditionals, loops, iteration, callbacks and clean-up. This chapter describes blocks, the control messages that take them, and the messages that the compiler turns into jumps.

## Blocks

### Block

```smalltalk
[ statements ]
[ :param1 :param2 | statements ]
[ :param | | temp1 temp2 | statements ]
```

A block has optional parameters, each written `:name`, then `|` if there are any; optional temporaries between bars; and statements. Its value, when it runs, is the value of its last statement, or `nil` if it has none.

```smalltalk
| square add |
square := [ :x | x * x ].
square value: 7.                    "49"
add := [ :a :b | a + b ].
add value: 3 value: 4.              "7"
[ ] value.                          "nil"
[ :x | | y | y := x + 1. y * 2 ] value: 4   "10"
```

A block is sent `value`, `value:`, `value:value:`, `value:value:value:` or `valueWithArguments:` according to how many parameters it has, and `numArgs` answers that number. See [`BlockClosure`](../library/01-kernel.md#blockclosure).

### Closure

A block can use the variables around it: the temporaries and parameters of its method and outer blocks, the instance variables and `self`. It shares them rather than copying them, so an assignment in the block is seen outside, and the block keeps them alive after the method has returned.

```smalltalk
| count next |
count := 0.
next := [ count := count + 1 ].
next value. next value.
count                               "2"
```

A block's own temporaries are new for each evaluation, so blocks made in a loop each keep their own.

### Non-local return

A `^` inside a block returns from the method the block was written in, from however deep in other methods the block is running. The methods in between end, and their `ensure:` blocks run. This is how a search stops early:

```smalltalk
indexOfFirstNegative: aCollection [
    aCollection doWithIndex: [ :x :i | x < 0 ifTrue: [ ^i ] ].
    ^0
]
```

A `^` in a block whose method has already returned has nowhere to return to, and is an error. At the top level of a Do it, a `^` ends the Do it.

## Conditionals

### ifTrue:ifFalse:

```smalltalk
condition ifTrue: [ ... ]
condition ifFalse: [ ... ]
condition ifTrue: [ ... ] ifFalse: [ ... ]
condition ifFalse: [ ... ] ifTrue: [ ... ]
```

These messages are sent to a Boolean. The block for its value runs, and the block's value is the answer. A one-branch form answers `nil` when its block does not run. Sent to anything else, the message is not understood.

```smalltalk
sign := x < 0 ifTrue: [ -1 ] ifFalse: [ x = 0 ifTrue: [ 0 ] ifFalse: [ 1 ] ]
```

### and:

```smalltalk
a and: [ b ]
a or: [ b ]
a & b
a | b
```

`and:` and `or:` evaluate their block only when the receiver does not decide the answer. `&` and `|` take a Boolean that is already evaluated. `not` negates.

### Nil tests

```smalltalk
x isNil
x notNil
x ifNil: [ ... ]
x ifNotNil: [ :value | ... ]
x ifNil: [ ... ] ifNotNil: [ :value | ... ]
x ifNotNil: [ :value | ... ] ifNil: [ ... ]
```

These messages test whether a value is `nil`. The `ifNotNil:` block may take the value as its parameter. `ifNil:` answers the receiver when it is not `nil`, so `name ifNil: [ 'none' ]` answers the name or `'none'`.

## Loops

### whileTrue:

```smalltalk
[ condition ] whileTrue: [ body ]
[ condition ] whileFalse: [ body ]
[ body. condition ] whileTrue
[ body. condition ] whileFalse
```

The first two evaluate the condition block and, while it answers true (or false), the body. The last two evaluate one block, which is its own condition, until it answers false (or true). They answer `nil`.

```smalltalk
| n steps |
n := 27. steps := 0.
[ n = 1 ] whileFalse: [
    n := n even ifTrue: [ n // 2 ] ifFalse: [ 3 * n + 1 ].
    steps := steps + 1 ].
steps                               "111"
```

These forms work only with literal blocks, because the compiler turns them into jumps and `BlockClosure` has no `whileTrue:` method. A block held in a variable must be written inside a literal one, as in `[ cond value ] whileTrue: [ body value ]`.

### repeat

```smalltalk
[ body ] repeat
```

Evaluates the block for ever. A `^` inside it, or an error, ends the loop. It also works only with a literal block.

### to:do:

```smalltalk
start to: stop do: [ :i | body ]
start to: stop by: step do: [ :i | body ]
```

Counts from `start` to `stop`, both included, in steps of 1 or of `step`, which may be negative. `stop` and `step` are evaluated once.

```smalltalk
1 to: 10 by: 3 do: [ :i | Transcript show: i printString; show: ' ' ]    "1 4 7 10"
```

### timesRepeat:

```smalltalk
n timesRepeat: [ body ]
```

Evaluates the block n times.

### Iteration

Collections are iterated with `do:`, `doWithIndex:`, `reverseDo:`, `select:`, `collect:`, `detect:ifNone:`, `inject:into:` and the other messages of [collections](../library/04-collections.md#iterating). An interval turns a counted loop into a collection, as in `(1 to: 10) collect: [ :i | i * i ]`.

## Inlined messages

The compiler does not send the following messages when their block arguments are written as literal blocks of the right shape. It compiles them as tests and jumps, and the blocks' code becomes part of the method. This makes them as fast as the control statements of other languages. With any other argument, such as a block in a variable, the message is sent as usual.

| Message | Inlined when | Sent otherwise to |
|---|---|---|
| `ifTrue:`, `ifFalse:` | the argument is a block with no parameters | `True`, `False` |
| `ifTrue:ifFalse:`, `ifFalse:ifTrue:` | both arguments are blocks with no parameters | `True`, `False` |
| `and:`, `or:` | the argument is a block with no parameters | `True`, `False` |
| `whileTrue:`, `whileFalse:` | the receiver and the argument are blocks with no parameters | nothing: not understood |
| `whileTrue`, `whileFalse` | the receiver is a block with no parameters | nothing: not understood |
| `repeat` | the receiver is a block with no parameters | nothing: not understood |
| `timesRepeat:` | the argument is a block with no parameters | `Integer` |
| `to:do:` | the argument is a block with one parameter, and no block inside it uses that parameter | `Number` |
| `ifNil:` | the argument is a block with no parameters | `Object`, `UndefinedObject` |
| `ifNotNil:` | the argument is a block with no parameters or one | `Object`, `UndefinedObject` |
| `ifNil:ifNotNil:`, `ifNotNil:ifNil:` | the `ifNil:` block has no parameters, the other none or one | `Object`, `UndefinedObject` |

When `to:do:`'s loop variable is used by a block inside the body, such as a block passed to `collect:`, the loop is a real send of `to:do:`, so that each block sees its own value of the variable.

`to:by:do:` is always a real send. `==` is a primitive that a class cannot redefine, and the compiler and the optimiser treat it as an identity test.
