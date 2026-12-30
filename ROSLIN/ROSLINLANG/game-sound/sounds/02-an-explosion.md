# An explosion

An explosion is noise that dies away and becomes duller as it does. A second sound underneath gives it weight. Putting several simple sounds together like this is called layering, and it is the most useful habit in this book.

## Two layers

When an enemy is destroyed in !Blightward, two voices start together:

From `apps/blightward/src/sfx.c`:

```c
static void kill(struct bw_sfx *s, double pan)
{
    play(s, (struct note){W_NOISE, 9000, 1100, 0.55, 0.38, pan, 0, 1, 2,
        4200, 300});
    play(s, (struct note){W_SQUARE, 330, 52, 0.36, 0.12, pan, 0, 1, 1.5,
        1400, 300});
}
```

![Each layer, both together, and their frequencies](../pictures/explosion.png)

**The first layer is the blast.** It is noise for 0.55 seconds. Three things fall at once:

- its level, with a curve of 2;
- its low-pass cutoff, from 4,200 to 300 Hz, so that it starts as a crack and ends as a rumble;
- the noise's own rate, from 9,000 to 1,100 new values a second, which makes it coarser.

**The second layer is the thump.** It is a square wave that falls from 330 to 52 Hz. It is much quieter than the noise. You do not hear it as a note, but it gives the explosion a body. Played alone it sounds like a toy, and without it the noise sounds like a wave on a beach.

The dark band at the foot of the bottom picture is the thump. The slanting pale stripe is a gap that comes from holding each random value, and it falls with the noise's rate.

## A bigger one

Losing the Skiff matters more, so `crash` uses four voices:

From `apps/blightward/src/sfx.c`:

```c
play(s, (struct note){W_NOISE, 6000, 700, 1.4, 0.55, 0, 0, 1, 1.7, 2600,
    110});
play(s, (struct note){W_TRI, 92, 27, 1.0, 0.45, 0, 0, 1, 1.3});
play(s, (struct note){W_NOISE, 3000, 500, 0.6, 0.25, -0.4, 0.13, 1, 2,
    1800, 200});
play(s, (struct note){W_NOISE, 2400, 400, 0.6, 0.22, 0.4, 0.27, 1, 2,
    1500, 180});
```

Compared with `kill`, it is made bigger in four ways:

- It is longer, at 1.4 seconds.
- It is lower. The thump is a triangle that starts at 92 Hz, where the other one started at 330 Hz.
- It is duller, as if it were larger. Its filter starts at 2,600 Hz and closes to 110 Hz.
- It has two smaller bursts after it. The first is 0.13 seconds late and to the left, and the second is 0.27 seconds late and to the right. They suggest pieces falling.

## The chip's explosion

The game pane's explosion has only one voice, so it cannot have layers:

From `rosgd/ports/gamepane/sound.c`:

```c
chip_set_wave(c, v, CHIP_NOISE);
chip_set_adsr(c, v, 0, 9, 0, 9);
chip_set_freq_hz(c, v, 400.0);
s->fx_timer[v] = 30;
```

The chip makes a new noise value 16 times in each cycle, so 400 Hz is 6,400 values a second. The pitch falls by a twelfth 30 times, and at the end there are only about 470 values a second. This is why the chip's explosion ends in a crackle. It is the lowest panel of the picture in [A shot](01-a-shot.md).

## See also

- [An explosion in six steps](../making/03-six-steps.md), which builds one in Python
