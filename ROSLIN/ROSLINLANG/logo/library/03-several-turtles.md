# Several turtles

There is one turtle at the start, number 0. `hatch` creates another, with a number and a shape, and `tell` selects which of them obey.

```logo
? hatch 1 "turtle
? hatch 2 "turtle
? show turtles
[0 1 2]
? tell [0 1 2]
? show who
[0 1 2]
? forward 50
? ask 1 [right 90 forward 100]
? show (pos 1)
[100 50]
? show (pos 2)
[0 50]
? tell 0
```

After `tell [0 1 2]`, every turtle instruction applies to all three. `ask` runs one list for one turtle, and afterwards restores the previous selection. In round brackets, `pos`, `heading` and the other queries take a turtle's number. Without it they answer for the first turtle that was told.

Each turtle has its own position, heading, pen and shape. `stamp` prints the turtle's shape on the picture. `forget 2` removes turtle 2.

```logo
? forget 2
? show turtles
[0 1]
```

`setturtle n` tells one turtle, creating it first if it does not exist, as Logos for Windows do.
