# Envelopes

A wave that runs at one level sounds like a test signal. Real sounds start, and then die away. An envelope is a second list of numbers, from 0 to 1, that the wave is multiplied by. It says how loud the sound is at each moment.

## Attack and fall

!Blightward's voices have the simplest useful envelope. It is one line:

From `apps/blightward/src/sfx.c`:

```c
double u = (double)v->t / v->len;
double env = v->t < v->attack ? v->t / v->attack : pow(1 - u, v->curve);
```

`u` goes from 0 at the start of the sound to 1 at its end. During the attack, the level rises in a straight line from 0. After that it falls to 0 at the end, and `curve` sets the shape of the fall.

![Three curves for the fall](../pictures/envelopes.png)

- A curve of 1 falls in a straight line. It sounds as if the sound is held and then stops.
- A curve of 1.6 is the shot's.
- A curve of 2 falls quickly at first and then slowly, as most real sounds do. The explosion uses it.

## Why there is always an attack

The attack is usually 1 or 2 ms, which is too short to hear as a rise. It is there because a wave that starts suddenly makes a click. The loudspeaker would have to jump from rest to the wave's first sample, and a jump contains every frequency at once. A rise over 48 samples is enough to prevent it.

A longer attack changes the character of the sound:

| Attack | Sound |
|---|---|
| 1 ms | A shot, a hit |
| 18 ms | A horn's note in !Daredown |
| 50 ms | Flames as the car goes through a hoop in !Daredown |
| 120 ms | The second roll of thunder in !Lamplighter |

## Exponential decay

A bell loses the same fraction of its loudness in each moment, so it never quite reaches zero. !Puttlewick, !Lamplighter and !Daredown use this kind of fall for everything that is struck or puffed. It needs no `pow` for each sample, only a multiplication:

From `apps/puttlewick/src/sfx.cpp`:

```cpp
q->noise = level_, q->decay = std::exp(-6.9f / (seconds * RATE)),
    q->cut = cut, q->kind = kind, q->slide = slide;
```

Each sample multiplies `noise` by `decay`. The number -6.9 is chosen because `exp(-6.9)` is about 0.001. After `seconds`, the level has therefore been divided by 1,000, a fall of 60 dB. You can read the number in the code as the time until the sound is gone.

## Attack, decay, sustain, release

A note that is held needs more than an attack and a fall, because nobody knows in advance how long it will last. The game pane's sound chip has four settings, as the sound chips of the 1980s did:

- **attack**, the time to rise to full level;
- **decay**, the time to fall from there;
- **sustain**, the level it falls to and keeps while the note is held;
- **release**, the time to die away when the note is let go.

![One note of the game pane's chip](../pictures/adsr.png)

Each setting is a number from 0 to 15. For the times, the chip looks the number up in a table of milliseconds:

From `rosgd/ports/gamepane/chip.c`:

```c
2, 8, 16, 24, 38, 56, 68, 80, 100, 250, 500, 800, 1000, 3000, 5000, 8000
```

An attack takes the time in the table. A decay or a release runs three times slower. The fall is a set of straight lines, each less steep than the one before, and not a smooth curve. The code explains why this matters:

From `rosgd/ports/gamepane/chip.c`:

```c
if (level <= 6)         divisor = 30;
else if (level <= 14)   divisor = 16;
else if (level <= 26)   divisor = 8;
else if (level <= 54)   divisor = 4;
else if (level <= 93)   divisor = 2;
```

The level runs from 0 to 255. When it falls to 93, the fall becomes half as fast, and at 54 a quarter as fast. The bends are visible in the picture after 500 ms, and they are part of the chip's character.
