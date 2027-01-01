# A shot

A shot has to be short, because the player may fire many in a second. It also has to be easy to pick out from everything else. Both of the shots below use the same idea, which is a buzzing wave whose pitch falls quickly.

## !Blightward's shot

A sound in !Blightward is one line of numbers. This is the shot:

From `apps/blightward/src/sfx.c`:

```c
play(s, (struct note){W_SQUARE, 1500, 420, 0.07, 0.15, 0, 0, 1, 1.6, 5000,
    1800, 0.25});
```

The numbers are in the order of this list:

From `apps/blightward/src/sfx.c`:

```c
struct note {
    int wave;
    /* pitch from, to (Hz); f1 0: steady */
    double f0, f1;
    double secs, amp, pan;
    double delay;                       /* seconds before it starts */
    /* default 2 ms and 1 (linear decay) */
    double attack_ms, curve;
    /* low pass from, to (Hz); 0: none */
    double cut0, cut1;
    /* the duty cycle of a square wave; default 0.5 */
    double duty;
};
```

![The shot's samples, and its frequencies](../pictures/shot.png)

| Number | Meaning | What it does to the sound |
|---|---|---|
| `W_SQUARE` | A square wave | Gives the buzz. A sine here would be a chirp |
| `1500, 420` | The pitch falls from 1,500 to 420 Hz | This is the "pew". With both at 1500 it would be a beep |
| `0.07` | It lasts 70 ms | Short enough to fire several times in a second |
| `0.15` | Its level | Quiet, because it is heard so often |
| `0, 0` | In the middle, with no delay | The Skiff is always at the middle of the picture |
| `1` | An attack of 1 ms | Starts sharply, without a click |
| `1.6` | The curve of its fall | See [Envelopes](../guide/03-envelopes.md) |
| `5000, 1800` | A low-pass filter that closes from 5,000 to 1,800 Hz | Takes the harshness off, more and more |
| `0.25` | The square's duty | Makes the tone thin and nasal |

The dark lines in the lower picture are the harmonics. All of them slide together, because they are all multiples of the falling pitch. The gaps between them show the square's duty. A square that is up for a quarter of its cycle has no fourth or eighth harmonic, so every fourth line is missing.

## The game pane's shot

The game pane has a shot ready made, for any program that calls `gamepane_effect(0, 0)`. It is played by an emulated sound chip:

From `rosgd/ports/gamepane/sound.c`:

```c
chip_set_wave(c, v, CHIP_PULSE);
chip_set_pulse_width(c, v, 0x200);
chip_set_adsr(c, v, 0, 3, 0, 2);
chip_set_freq_hz(c, v, 1800.0 + param);
s->fx_timer[v] = 6;             /* frames, then it sweeps down */
```

- The pulse width is out of 4,096, so `0x200`, which is 512, is an eighth of the cycle. This is even thinner than !Blightward's quarter.
- The four numbers of the envelope are attack 0 (2 ms), decay 3 (72 ms for a full fall), sustain 0 and release 2 (48 ms).
- The pitch starts at 1,800 Hz. Six times, a fiftieth of a second apart, it falls by a twelfth, and it ends at about 1,070 Hz.

![The pane's shot, Tidewind's jump, and the pane's explosion](../pictures/chips.png)

The steps in the pitch are visible at the top of the picture. They give the sound its likeness to a games machine of the 1980s, where a program could change the chip only once for each frame of the television picture.

## One effect, several sounds

`param` is added to the starting pitch, in hertz. !Tidewind needs a sound for a jump and one for a spring, and the pane has neither. The game uses the shot at two other pitches:

From `rosgd/ports/tidewind/tidewind.c`:

```c
else if (g->springs > springs)
    _swix(GamePane_Effect, _INR(0, 1), 0, 500);
else if (m->jumping && !jumping)
    _swix(GamePane_Effect, _INR(0, 1), 0, -1200);
```

The spring starts at 2,300 Hz, and the jump at 600 Hz. At 600 Hz the same fall no more suggests a gun than a frog does, and the player hears a hop.

Only the shot uses `param`. The other four effects ignore it.

## See also

- [Sliding pitch and filters](../guide/04-pitch-and-filters.md)
- [The game pane: input and sound](../../programming/gamepane/04-input-and-sound.md)
