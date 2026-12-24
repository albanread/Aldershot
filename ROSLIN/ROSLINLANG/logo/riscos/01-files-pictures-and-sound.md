# Files, pictures and sound

## The *Logo command

`*Logo file` runs a Logo file in a task window, or at the command line. `*Logo` alone gives the `?` prompt, without the turtle's picture. Escape stops a program, and `bye` leaves Logo.

A Logo file has the type Logo, &A72. On another computer its name ends in `.lg`.

In `!GraphTask` and `!GamePane` the turtle draws on their screens. Drop a Logo file there, or choose the place in `!Code`.

## Pictures

| | |
|---|---|
| `savepict "name` | saves the picture as a Draw file, with each line as an object |
| `savesprite "name` | saves its pixels as a sprite |
| `setscreensize [w h]` | sets its size, in pixels |
| `screensize` | `[960 720]` at the start |

A Draw file can be enlarged and printed without loss of quality, and can be placed in a document in `!Write` or `!Publish`.

```logo
? repeat 5 [forward 100 right 144]
? savepict "star
? print filep "star
true
? show screensize
[960 720]
```

## Sound

`tone` takes a pitch in hertz and a duration in milliseconds. `sound` is the same as BBC BASIC's, with four numbers for each note: the channel, the volume (0 to -15), the pitch in quarters of a semitone, and the duration in twentieths of a second.

```logo not
? tone 440 500
? sound [1 -15 53 10  1 -15 69 10  1 -15 81 20]
```

`play` takes a tune in ABC notation, in which many folk tunes are written. Logo continues while the tune plays, and `playingp` shows whether it has ended.

```logo not
? play "|X:1
K:C
CDEF GABc|
```
