# Pens and colours

| The pen | |
|---|---|
| `penup`, `pendown` | `pu`, `pd` |
| `setpencolor c` | `setpc`; the colour of lines, labels and filling |
| `setpensize n` | the width in pixels |
| `penerase`, `penpaint` | the pen erases, or draws again |
| `penreverse` | the pen inverts the colours |
| `setbackground c` | `setbg` |

`pencolor`, `pensize`, `penmode` and `background` return the current settings.

```logo
? setpencolor 4 setpensize 3
? print pencolor
4
? show pensize
[3 3]
? print penmode
paint
```

The British spellings, such as `setpencolour`, are the same procedures.

## Colours

A colour is a number in the palette, or a list of the amounts of red, green and blue, each from 0 to 100.

| | | | |
|---|---|---|---|
| 0 black | 1 blue | 2 green | 3 cyan |
| 4 red | 5 magenta | 6 yellow | 7 white |
| 8 brown | 9 tan | 10 forest | 11 aqua |
| 12 salmon | 13 purple | 14 orange | 15 grey |

```logo
? setpencolor [100 50 0]
? show pencolor
[100 50 0]
? setpalette 20 [60 20 80]
? setpencolor 20
```

The example Colours shows them all.

## Filling

`filled` draws what is in its list, and fills the shape with the first colour. `fill` fills the area that the turtle is in, up to the lines round it.

```logo
? cs filled 14 [repeat 5 [forward 100 right 72]]
? penup setxy -200 0 pendown
? repeat 4 [fd 60 rt 90]
? penup setxy -180 20 pendown setpencolor 2 fill
```

## Writing on the picture

`label` writes text at the turtle, and `setlabelheight` sets its height in pixels.

```logo
? cs setlabelheight 30
? label [Hello, turtle]
```
