# Mixing

A game makes many sounds at the same time. Mixing them is only addition. For each moment, the samples of all the sounds are added, and the total is the sample that is played. The difficulty is in what can go wrong: the total can be too large, the sounds can run out of places to play, and they can click.

## Voices

Each sound that is playing needs somewhere to keep its phase, its filter and its place in its envelope. This record is called a voice. The games have a fixed number of them, so that a busy moment cannot use more and more of the processor's time.

| Game | Voices |
|---|---|
| !Blightward | 16 |
| !Puttlewick | 28 |
| !Daredown | 30 |
| !Lamplighter | 40 |
| The game pane's chips | 3 for music and 3 for effects |

When all of them are in use and another sound is wanted, one must be taken. !Blightward takes the one that is nearest to its end:

From `apps/blightward/src/sfx.c`:

```c
/* a free voice, else the one furthest through */
struct bw_voice *v = NULL;
double most = -1;
for (int i = 0; i < BW_SFX_VOICES; i++) {
    struct bw_voice *c = &s->v[i];
    if (!c->on) { v = c; break; }
    double u = c->delay > 0 ? 0 : (double)c->t / c->len;
    if (u > most) most = u, v = c;
}
```

A sound near its end is already quiet, so its loss is seldom noticed. The game pane's effects chip uses its three voices in turn.

## Keeping the total within bounds

Sixteen voices at a level of 0.38 could add up to 6, but only 1 will fit. Turning everything down to a sixteenth would make a single shot too quiet. The games instead let quiet sounds through almost unchanged and bend the loud ones. In !Blightward this is one line at the end of the mix:

From `apps/blightward/src/sfx.c`:

```c
/* a soft limit, so a crowd of sounds rounds off and never clips */
for (int i = 0; i < 2 * frames; i++) out[i] = (float)tanh(out[i]);
```

![Hard clipping, the games' two soft limits and the sound server's](../pictures/limits.png)

`tanh` gives almost the same number back when the number is small, and never reaches 1 however large it is. Thirty enemies destroyed in the same step of the game, which is far more than can happen in play, give a peak of 0.98.

A soft limit still changes the sound, because bending a wave adds harmonics. For noise and explosions this does no harm. For a pure tone it is audible at high levels, so it is better to choose levels that seldom reach the bend.

!Puttlewick and !Daredown use a fraction that is close to `tanh` and quicker to calculate:

From `apps/puttlewick/src/sfx.cpp`:

```cpp
x = std::clamp((x - level[k]) * gone, -3.f, 3.f);
out[i * 2 + k] = 0.96f * x * (27 + x * x) / (27 + 9 * x * x);
```

## Avoiding clicks

A click is heard when the samples jump. The usual causes, and the games' answers to them, are these:

| Cause | Answer |
|---|---|
| A sound starts at full level | An attack of 1 or 2 ms |
| A sound is cut off | Fade it over 10 ms |
| A level or pitch changes once for each frame | Move towards the new value with every sample |
| A filter's or a wave's memory is cleared while it plays | Keep it, and only change its settings |
| The average of the samples is not zero | Take away a slow average, so that the sound does not thump when it starts and stops |

The second is needed when the player pauses the game or closes its window. !Blightward gives each voice 10 ms to go:

From `apps/blightward/src/sfx.c`:

```c
if (v->delay > 0) v->on = 0;
else if (!v->rel) v->rel = s->rate / 100;      /* 10 ms */
```

A voice that has not started yet is simply forgotten.

## Left and right

To place a sound, send more of it to one speaker than to the other. !Blightward gives each voice a `pan`, from -1 at the left to 1 at the right:

From `apps/blightward/src/sfx.c`:

```c
double gl = cos((v->pan + 1) * tau / 8), gr = sin((v->pan + 1) * tau / 8);
```

`tau` is a full turn, so `tau / 8` is 45 degrees. In the middle, both levels are 0.71. At the edges, one is 1 and the other 0. The squares of the two always add up to 1, which keeps the loudness the same as a sound moves across. If the two levels simply added up to 1, the sound would seem to sink in the middle.

An explosion measured at a pan of -0.75 has an RMS of 0.105 on the left and 0.022 on the right.

## Echo

A short echo puts all the sounds in one place. It is made with a list that remembers the last few thousand samples. !Puttlewick has two lists, one for each side:

From `apps/puttlewick/src/sfx.cpp`:

```cpp
static const int len[2] = {1907, 2683};
float t[2];
for (int k = 0; k < 2; k++) damp[k]
    += (line[k][(at + 3000 - len[k]) % 3000] - damp[k]) * 0.35f,
    t[k] = damp[k];
line[0][at] = wet * 0.16f + t[1] * 0.42f + 1e-20f,
    line[1][at] = wet * 0.16f - t[0] * 0.42f + 1e-20f;
```

- The lengths are 1,907 and 2,683 samples, which are 40 and 56 ms. They are chosen so that the echoes of one do not fall on the echoes of the other.
- What comes out of each list goes into the other one at 0.42 of its level, so the echo crosses from side to side and dies away.
- `damp` is a low-pass filter. Each echo is duller than the one before, as it is from a real wall.
- The very small number `1e-20f` keeps the samples from shrinking to sizes that some processors handle slowly.

![The left side of a putt, with its echoes](../pictures/echo.png)

The left side answers after 40 ms. The next answer comes after 96 ms, because it has crossed to the right and back, which is 40 and 56 ms together.

!Lamplighter is played indoors and has four lists, from 30 to 62 ms long, which sound like a room.
