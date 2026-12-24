# First steps

## The turtle

The turtle is the small triangle in the middle of the picture. It has a pen, and draws as it moves. `forward` takes a distance and `right` takes an angle in degrees.

```logo
? forward 100
? right 90
? forward 100
```

The other two are `back` and `left`. The short names are `fd`, `bk`, `rt` and `lt`. `clearscreen`, or `cs`, restores everything to its starting state.

A square is the same two steps, four times:

```logo
? clearscreen
? repeat 4 [forward 100 right 90]
```

To return to where it began, the turtle turns through 360 degrees in all. For a shape of *n* sides each turn is 360 / *n*.

```logo
? cs repeat 6 [fd 80 rt 360 / 6]
```

## Teaching it a word

`to` defines a procedure. Its name can then be used like any of Logo's own.

```logo
? to square :side
> repeat 4 [forward :side right 90]
> end
square defined
? cs
? square 50
? square 100
```

`:side` is an input. Its value is whatever was given when `square` was called.

Procedures can be built from other procedures:

```logo
? to flower :size
> repeat 12 [square :size right 30]
> end
flower defined
? cs flower 80
```

## A procedure that calls itself

A tree is a trunk, with two smaller trees on top of it. Logo can say exactly that:

```logo
? to tree :size
> if :size < 8 [stop]
> forward :size
> left 25 tree :size * 0.7
> right 50 tree :size * 0.7
> left 25 back :size
> end
tree defined
? cs back 150 tree 100
```

The first line stops the procedure when the twigs are small. The last line returns the turtle to where it started, which is why the parts fit together. Leave it out, and see what happens.

## Pens

```logo
? cs setpencolor 4 setpensize 5
? flower 60
? penup setxy -200 -200 pendown
? square 40
```

`penup` lifts the pen, so that the turtle moves without drawing. [Pens and colours](../library/02-pens-and-colours.md) describes the rest.

## Not only the turtle

```logo
? print 12 * 12
144
? print sentence [The answer is] 6 * 7
The answer is 42
? to backwards :w
> if emptyp :w [output "]
> output word last :w backwards butlast :w
> end
backwards defined
? print backwards "stressed
desserts
```

From here, the [examples](03-examples.md) show what others have done, and [Words and lists](../language/01-words-and-lists.md) starts the language from the beginning.
