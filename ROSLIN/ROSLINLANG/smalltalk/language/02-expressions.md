# Expressions and statements

Everything in Smalltalk is an object, and everything a program does is done by sending messages to objects. An expression names an object, or sends it a message and answers the result. This chapter describes the kinds of expression, the order in which messages are sent, variables and assignment, statements, and return.

## Objects and messages

A message has a receiver, a selector and arguments. The receiver finds a method for the selector in its class or a superclass, runs it, and answers a result. `3 + 4` sends `+` to 3 with the argument 4, and answers 7. Control structures are messages too: `x > 0 ifTrue: [ ... ]` sends `ifTrue:` to a Boolean with a block as its argument.

When no class in the chain has a method, the virtual machine sends `doesNotUnderstand:` to the receiver, which signals [`MessageNotUnderstood`](../library/07-exceptions.md#messagenotunderstood).

```mermaid
flowchart TD
    A["Send a selector to a receiver"] --> B["Start at the receiver's class, or the superclass for super"]
    B --> C{"Does this class have a method for the selector?"}
    C -- "yes" --> D["Run the method and answer its result"]
    C -- "no" --> E{"Is there a superclass?"}
    E -- "yes" --> F["Go to the superclass"]
    F --> C
    E -- "no" --> G["Send doesNotUnderstand: to the receiver"]
```

## Kinds of message

### Unary message

```smalltalk
receiver selector
```

A unary message has no arguments: `3 factorial`, `'abc' size`, `x printString`.

### Binary message

```smalltalk
receiver operator argument
```

A binary message has one argument and a selector of binary characters: `3 + 4`, `a <= b`, `'a' , 'b'`, `1 -> 2`, `3 @ 4`.

### Keyword message

```smalltalk
receiver keyword1: argument1 keyword2: argument2
```

A keyword message has one argument after each keyword. Its selector is the keywords together: `a at: 1 put: 2` sends `at:put:`. A keyword message can have up to 15 arguments.

## Precedence

Unary messages are sent first, then binary messages, then keyword messages. Messages of one kind are sent from left to right. Parentheses group as usual.

| Expression | Is read as | Value |
|---|---|---|
| `2 + 3 * 4` | `(2 + 3) * 4` | 20 |
| `2 + (3 * 4)` | | 14 |
| `2 raisedTo: 3 + 1` | `2 raisedTo: (3 + 1)` | 16 |
| `#(1 2 3) size + 1` | `(#(1 2 3) size) + 1` | 4 |
| `3 max: 4 max: 5` | one message, `max:max:` | an error |
| `(3 max: 4) max: 5` | | 5 |
| `x := 3 + 4 sqrt` | `x := 3 + (4 sqrt)` | 5.0 |

Binary operators have no precedence among themselves, so `2 + 3 * 4` is 20, not 14. Two keyword messages in a row are one message unless parentheses separate them.

## Cascades

### Cascade

```smalltalk
receiver message1; message2; message3
```

A cascade sends several messages to the same receiver, which is the receiver of the first message in the expression. Its value is the value of the last message.

```smalltalk
Transcript show: 'one'; show: ' two'; cr.
(OrderedCollection new) add: 1; add: 2; yourself
```

The second line answers the collection, because `yourself` is the last message. Without it, the cascade would answer 2, the value of the last `add:`. A cascade needs a message before the first `;`, so `x; foo` produces the error `cascade requires a message send`.

## Variables

A variable names an object. A program can use:

| Variable | Declared | Visible in | Lives |
|---|---|---|---|
| Temporary of a method | `\| a b \|` at the start of the method | the method and its blocks | while the method runs, longer if a block keeps it |
| Temporary of a block | `\| a b \|` at the start of the block | the block and the blocks in it | each evaluation of the block |
| Parameter | in the method pattern or `[ :x \| ... ]` | the method or block | as a temporary; it cannot be assigned |
| Instance variable | `\| a b \|` in the class body | the instance methods of the class and its subclasses | as long as the object |
| Class variable | `<classVars: A B>` in the class body | both sides of the class and its subclasses | as long as the class |
| Global | by assignment at the top level, or as a class | everywhere | for the session |

A temporary starts as `nil`. A method can have at most 255 temporaries, including its parameters and the temporaries of its inlined blocks, and at most 255 variables that blocks capture.

A name is looked up in this order: the temporaries and parameters of the blocks around it, innermost first; those of the method; the instance variables, on the instance side; the class variables of the class and its superclasses; the globals. A name that is not found produces the compile error `undeclared variable 'name'`.

At the top level of a file or a Do it, assigning to an undeclared name that starts with a capital letter creates a new global, as in `Total := 0.` A name that starts with a lower-case letter must be declared, except in a Workspace, which keeps its own variables (see [the Workspace](../guide/02-the-workspace.md#workspace-variables)).

### Assignment

```smalltalk
variable := expression
a := b := 0
```

An assignment stores the value of the expression in the variable, and is itself an expression whose value is that value, so assignments chain. The pseudo-variables cannot be assigned.

## Pseudo-variables

### self

`self` is the receiver of the running method. In a block it is the receiver of the method the block is in. At the top level of a file or a Do it, it is `nil`.

### super

`super` is also the receiver, but a message sent to `super` is looked up starting in the superclass of the class whose method is running. A method uses it to extend the method it overrides.

```smalltalk
Object subclass: Counter [
    | n |
    Counter class >> new [ ^super new setUp ]
    setUp [ n := 0 ]
]
```

`super` must be the receiver of a message, and `^super` alone is an error.

### nil

The one instance of `UndefinedObject`, which stands for no object.

### true

The one instance of `True`.

### false

The one instance of `False`.

## Statements

A statement is an expression or a return. Statements are separated by periods, and a period after the last statement of a block or method is allowed.

```smalltalk
| a b |
a := 3.
b := a * a.
Transcript showCr: b printString
```

### Return

```smalltalk
^expression
```

`^` ends the method and answers the value of the expression. A method that ends without a `^` answers `self`. A `^` inside a block ends the method that the block was written in, not only the block. This is a non-local return (see [blocks and control](03-blocks-and-control.md#non-local-return)). A `^` can only start a statement, so `x foo: ^y` is an error.

## Top-level statements

A file of source, or the text of a Do it, contains class definitions and statements in any order. Each top-level statement is compiled and run separately, with `self` as `nil`, and the value of the last one is the text's value. In a file the engine loads, every top-level statement ends with a period. In a Do it, the last statement needs none.

A text that starts with a temporary declaration, `| a b |`, is compiled as one unit, so its statements share the variables:

```smalltalk
| p |
p := 3 @ 4.
p x + p y
```
