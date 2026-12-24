# The turtle

The middle of the picture is 0, 0. x increases to the right and y increases upwards, and a step is a pixel. A heading of 0 is up and 90 is to the right. The picture is 960 by 720, unless `setscreensize` changes its size.

| Moving | |
|---|---|
| `forward n`, `back n` | `fd`, `bk` |
| `right n`, `left n` | degrees; `rt`, `lt` |
| `setpos [x y]`, `setxy x y` | moves there, drawing a line if the pen is down |
| `setx x`, `sety y` | changes one coordinate |
| `setheading n` | `seth` |
| `home` | returns to the middle, pointing up |
| `arc angle radius` | draws part of a circle round the turtle, which does not move |

| Asking | |
|---|---|
| `pos`, `xcor`, `ycor` | where it is |
| `heading` | which way it points |
| `towards [x y]` | the heading that would point there |
| `shownp`, `pendownp` | `true` or `false` |

```logo
? forward 50 right 90 forward 30
? show pos
[30 50]
? print heading
90
? print towards [0 0]
210.963756532074
? setheading towards [0 0]
? home show pos
[0 0]
```

`hideturtle`, or `ht`, stops the turtle being drawn, and `showturtle`, or `st`, draws it again.

## Edges

`wrap` is the mode at the start, in which a turtle that leaves at one side returns at the other. With `window` the turtle continues out of sight. With `fence`, leaving the picture is an error.

```logo
? fence
? forward 1000
Turtle out of bounds
? window
? forward 1000
? print ycor
1000
? wrap
```

## Clearing

`clearscreen` clears the picture and sends the turtle home. `clean` clears it and leaves the turtle where it is.
